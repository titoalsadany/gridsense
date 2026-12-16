"""Offline EV charging replay. Only base-schedule HLS energy may move within a night."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from . import bridge,monitoring,recipe
from .future_grid import solve,summary,breaches,YEAR

FIT=28*96
FIRST=FIT+4
NIGHT=52  # 18:00 to 07:00
STARTS=np.arange(FIT+72,YEAR-NIGHT+1,96)


def postpone(request, cap, trigger):
    """Rows are independent charger nights. Columns are 15-minute slots.

    Requests are released no earlier than the original plan. Deferred energy is
    repaid on unflagged slots. A deadline override uses remaining nameplate capacity.
    """
    if (request.ndim!=2 or request.shape!=trigger.shape or np.shape(cap)!=(len(request),)
        or not np.isfinite(request).all() or not np.isfinite(cap).all()
        or np.any(request<0) or np.any(request>cap[:,None]+1e-10)):
        raise ValueError("Invalid request or charger limit")
    result=request.copy()
    # Full submitted schedule is known at arrival. No future load forecast is read.
    balance=np.zeros(len(cap))
    remaining=request.sum(1)
    for t,r in enumerate(request.T):
        left=request.shape[1]-t-1
        remaining-=r
        available=balance+r
        floor=np.maximum(0,available+remaining-left*cap)
        normal=np.minimum(cap,r+balance/min(left+1,8))
        result[:,t]=np.minimum(available,np.maximum(floor,np.where(trigger[:,t],0,normal)))
        balance=available-result[:,t]
    if np.max(np.abs(balance),initial=0)>1e-8:
        raise RuntimeError("Missed charging deadline")
    return result


def move(p,ids,cap,trigger):
    slots=STARTS[:,None]+np.arange(NIGHT)
    nights=p[ids][:,slots].reshape(-1,NIGHT)
    # Retain negative SimBench residuals at the original time. Never schedule them as charging.
    fixed=np.minimum(nights,0.)
    planned=postpone(nights-fixed,np.repeat(cap,len(slots)),np.tile(trigger[slots],(len(ids),1)))+fixed
    out=p.copy()
    out[np.ix_(ids,slots.ravel())]=planned.reshape(len(ids),-1)
    error=np.abs((planned-nights).sum(1))*250
    stats=dict(negative_slots=int((fixed<0).sum()),fixed_negative_kwh=float(fixed.sum()*250),
               shift_kwh=float(np.maximum(nights-planned,0).sum()*250),
               max_energy_error_kwh=float(error.max(initial=0)),active_nights=int((nights.sum(1)>0).sum()),
               changed_nights=int((np.abs(nights-planned).max(1)>1e-10).sum()))
    return out,stats


def bad_context(y):
    """A missing interval or a flat transformer reading invalidates the seven-day LSTM input."""
    x=y.reshape(-1,96)
    before=np.vstack([np.full(7,np.nan),x[:-1,-7:]])
    flags=monitoring.rules(x,before,np.zeros(len(x),bool))
    bad=(flags["missing"]|flags["flat"]|flags["zero_run"]).ravel()
    return pd.Series(bad).rolling(672,min_periods=1).max().to_numpy(bool)


def actions(df,forecast,stress):
    # All policies see a shadow replay of the unmodified schedule, not counterfactual future values.
    y=df.p.to_numpy()
    limit=float(np.quantile(y[:FIT],.95))
    t=np.arange(YEAR)
    clock=(t%96>=72)&(t%96<88)
    held=np.zeros(len(t),bool)
    held[FIRST:]=y[FIT:-4]>limit
    policies=dict(evening=clock,persistence=held)
    if not stress:
        network=np.zeros(len(t),bool)
        if not np.array_equal(forecast.target_step.to_numpy(),t[FIRST:]):
            raise ValueError("Forecast timing mismatch")
        if not np.allclose(forecast.truth_kw,y[FIRST:],rtol=0,atol=.00051):
            raise ValueError("Unexpected AC replay mismatch")
        network[FIRST:]=forecast.adapted_point.to_numpy()>limit
        policies["adapted"]=network
        upper=np.zeros(len(t),bool)
        upper[FIRST:]=forecast.adapted_upper.to_numpy()>limit
        policies["upper"]=upper
        missing=y.copy()
        missing[(t//96%28==0)&(t%96>=64)&(t%96<80)&(t>=FIT)]=np.nan
        blocked=bad_context(missing)
        guard=upper.copy()
        guard[FIRST:] &= ~blocked[FIT:-4]
        policies["telemetry_gaps"]=guard
    return limit,policies


def simulate(grid,folder,stress=False):
    net=grid.net
    name=grid.network_id
    key=name+("_double" if stress else "")
    prof=net.load.profile.astype(str)
    ids=np.flatnonzero(prof.str.startswith("HLS"))
    if np.any(np.abs(grid.load_q[ids])>1e-10):
        raise ValueError("Expected unity power factor on controllable charging")
    cap=net.load.p_mw.to_numpy()[ids]
    p,q=grid.load_p.copy(),grid.load_q.copy()
    if stress:
        mask=~prof.str.startswith(("HLS","APLS")).to_numpy()
        p[mask]*=2
        q[mask]*=2
    pv=grid.sgen_p
    df,check=solve(net,p,q,pv)
    df["ev_kw"]=p[ids].sum(0)*1000
    df.to_parquet(folder/f"{key}_original.parquet",index=False)
    forecast=None if stress else pd.read_parquet(folder/f"{name}_forecast.parquet")
    limit,policies=actions(df,forecast,stress)
    result=dict(name=key,synthetic_stress=stress,hls=len(ids),hls_kwh=float(p[ids].sum()*250),
                heat_pumps=int(prof.str.startswith(("Air","Soil")).sum()),pv_kw=float(net.sgen.p_mw.sum()*1000),
                rating_kva=float(net.trafo.sn_mva.sum()*1000),threshold_kw=limit,annual=summary(df),
                validation=check,baseline=summary(df.iloc[FIRST:]),policies={})
    if not len(ids):
        return result
    for policy,trigger in policies.items():
        adjusted,detail=move(p,ids,cap,trigger)
        after,verify=solve(net,adjusted,q,pv)
        after["ev_kw"]=adjusted[ids].sum(0)*1000
        after["trigger"]=trigger
        after.to_parquet(folder/f"{key}_{policy}.parquet",index=False)
        old,new=df.iloc[FIRST:],after.iloc[FIRST:]
        diff=old.p-new.p
        result["policies"][policy]=dict(**detail,validation=verify,ac=summary(new),
             rebound_kw=float(max(0,-diff.min())),largest_drop_kw=float(max(0,diff.max())),
             peak_change_kw=float(new.p.max()-old.p.max()),
             new_breach_steps=int((~breaches(old)&breaches(new)).sum()),
             cleared_steps=int((breaches(old)&~breaches(new)).sum()),
             hours_over_95th=float((new.p>limit).sum()/4),old_hours_over_95th=float((old.p>limit).sum()/4))
    return result


def run():
    folder=recipe.data_root()/"models"/"flexibility"
    out=Path("results/flexibility")
    results=[]
    with threadpool_limits(limits=2):
        for g in ("rural3","urban6"):
            for year in ("","_2024","_2034"):
                grid=bridge.load(g+year,"simbench")
                for stress in ([False,True] if year=="_2034" else [False]):
                    row=simulate(grid,folder,stress)
                    print(row["name"],row["annual"]["trafo_pct"],
                          {k:round(v["peak_change_kw"],3) for k,v in row["policies"].items()},flush=True)
                    results.append(row)
                    (folder/"flex_progress.json").write_text(json.dumps(results,allow_nan=False))
    (out/"flexibility.json").write_text(json.dumps(results,indent=2,allow_nan=False))


if __name__=="__main__":
    run()
