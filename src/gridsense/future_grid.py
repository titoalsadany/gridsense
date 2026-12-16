"""Annual balanced AC replay with explicit equipment checks and nested adoption sets."""
import copy
import json
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
import pandapower as pp
from threadpoolctl import threadpool_limits

from . import bridge, datasets, powerflow, recipe

YEAR=366*96


def summary(df):
    return dict(steps=len(df), max_import_kw=float(df.p.max()), min_import_kw=float(df.p.min()),
                peak_kva=float(np.hypot(df.p,df.q).max()), trafo_pct=float(df.trafo.max()),
                line_pct=float(df.line.max()), min_pu=float(df.low.min()), max_pu=float(df.high.max()),
                transformer_over=int((df.trafo>100).sum()), line_over=int((df.line>100).sum()),
                undervoltage=int((df.low<.90).sum()),overvoltage=int((df.high>1.10).sum()),
                breach_steps=int(breaches(df).sum()),loss_kwh=float(df.loss.sum()/4))


def breaches(df):
    return (df.trafo>100)|(df.line>100)|(df.low<.90)|(df.high>1.10)


def solve(net,p,q,pv):
    if not (p.shape==q.shape and p.shape[1]==pv.shape[1] and len(net.trafo)==1):
        raise ValueError("Invalid AC inputs")
    solver=powerflow.FastPowerFlow(copy.deepcopy(net))
    blocks=[]
    for i in range(0,p.shape[1],2048):
        s=slice(i,i+2048)
        r=solver.run(p[:,s],q[:,s],pv[:,s])
        if not r.converged.all():
            raise RuntimeError(f"AC solution failed near step {i}")
        loss=r.trafo_p_mw[0]-p[:,s].sum(0)+pv[:,s].sum(0)
        blocks.append(pd.DataFrame(dict(p=r.trafo_p_mw[0]*1000,q=r.trafo_q_mvar[0]*1000,
            trafo=r.trafo_loading[0],line=r.line_loading.max(0),low=r.vm_pu.min(0),
            high=r.vm_pu.max(0),loss=loss*1000,
            worst_line=r.line_loading.argmax(0),low_bus=r.vm_pu.argmin(0),high_bus=r.vm_pu.argmax(0))))
    df=pd.concat(blocks,ignore_index=True)
    if not np.isfinite(df.to_numpy()).all() or df.loss.min() < -.001:
        raise ValueError("Invalid solution or negative losses")
    steps=sorted({int(df.trafo.idxmax()),int(df.line.idxmax()),int(df.low.idxmin()),
                  int(df.high.idxmax()),int(df.p.idxmin())})
    check=powerflow.validate(solver,p,q,pv,steps)
    if (check["pandapower_failed"] or check["fast_not_converged"] or
        check["max_abs_diff_vm_pu"]>=datasets.VM_TOL_PU or
        max(check["max_abs_diff_line_loading_pct"],check["max_abs_diff_trafo_loading_pct"])>=datasets.LOADING_TOL_PCT):
        raise RuntimeError(f"Validation failed {check}")
    return df,{k:float(v) if k.startswith("max") else int(v) for k,v in check.items()}


def additions(old,new):
    """Match by original bus and profile, counting repeats. Existing rating changes stay fixed."""
    def keys(net):
        return [(net.bus.at[row.bus,"source_name"],str(row.profile)) for row in net.load.itertuples()]
    previous=Counter(keys(old.net))
    mapping=dict(zip(old.net.bus.source_name,old.net.bus.index))
    if len(mapping)!=len(old.net.bus):
        raise ValueError("Ambiguous bus names")
    extras=[]
    for i,key in enumerate(keys(new.net)):
        bus,profile=key
        if not profile.startswith(("HLS","APLS","Air","Soil")):
            continue
        if previous[key]:
            previous[key]-=1
        else:
            extras.append((i,mapping[bus],profile))
    if any(n and k[1].startswith(("HLS","APLS","Air","Soil")) for k,n in previous.items()):
        raise ValueError("A device disappeared. Check the scenario mapping.")
    return extras


def subsets(extras):
    for seed in range(3):
        rng=np.random.default_rng(seed)
        groups=[rng.permutation([j for j,(_,_,v) in enumerate(extras) if v.startswith(prefix)])
                for prefix in (("Air","Soil"),("HLS","APLS"))]
        for pct in range(0,101,10):
            keep=[int(k) for order in groups for k in order[:(len(order)*pct+50)//100]]
            yield seed,pct,tuple(sorted(keep))
    for k in (0,1):
        yield -1,("heat_only","charging_only")[k],tuple(j for j,(_,_,v) in enumerate(extras)
                                  if v.startswith(("Air","Soil"))==(k==0))


def ladder(old,new,folder):
    extra=additions(old,new)
    net=copy.deepcopy(old.net)
    for i,bus,profile in extra:
        pp.create_load(net,bus,p_mw=0.,q_mvar=0.,profile=profile)
    ids=[x[0] for x in extra]
    rows,cache=[],{}
    for seed,pct,subset in subsets(extra):
        if subset not in cache:
            on=np.isin(np.arange(len(ids)),subset)[:,None]
            p=np.vstack([old.load_p,new.load_p[ids]*on])
            q=np.vstack([old.load_q,new.load_q[ids]*on])
            df,check=solve(net,p,q,old.sgen_p)
            code=f"{old.network_id}_add_{len(cache)}"
            df.to_parquet(folder/(code+".parquet"),index=False)
            cache[subset]=dict(trace=code,ac=summary(df),validation=check)
            print(code,len(subset),round(df.trafo.max(),2),flush=True)
        rows.append(dict(seed=seed,percent=pct,devices=list(subset),
                    hp=sum(extra[k][2].startswith(("Air","Soil")) for k in subset),
                    charging=sum(extra[k][2].startswith(("HLS","APLS")) for k in subset),**cache[subset]))
    return dict(extras=[dict(bus=int(bus),profile=profile,rated_kw=float(new.net.load.p_mw.iloc[i])*1000)
                       for i,bus,profile in extra],rows=rows)


def run():
    folder=recipe.data_root()/"models"/"flexibility"
    folder.mkdir(exist_ok=True,parents=True)
    out=Path("results/flexibility")
    out.mkdir(exist_ok=True,parents=True)
    result={}
    with threadpool_limits(limits=2):
        for g in ("rural3","urban6"):
            old=bridge.load(g+"_2024","simbench")
            new=bridge.load(g+"_2034","simbench")
            result[g]=ladder(old,new,folder)
            (folder/(g+"_ladder.json")).write_text(json.dumps(result[g],allow_nan=False))
    (out/"adoption.json").write_text(json.dumps(result,indent=2,allow_nan=False))


if __name__=="__main__":
    run()
