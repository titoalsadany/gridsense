"""Independently recompute published outputs from saved time series and source schedules."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from gridsense import recipe,bridge,flexibility as f

OUT=Path("results/flexibility")


def read(name):
    return json.loads((OUT/(name+".json")).read_text())


def bad(x):
    return (x.trafo>100)|(x.line>100)|(x.low<.9)|(x.high>1.1)


def check_stats(x,r):
    assert len(x)==r["steps"] and np.isfinite(x.to_numpy(dtype=float)).all()
    assert int(bad(x).sum())==r["breach_steps"]
    for k,value in dict(trafo_pct=x.trafo.max(),line_pct=x.line.max(),max_import_kw=x.p.max(),
                        min_import_kw=x.p.min(),peak_kva=np.sqrt(x.p**2+x.q**2).max(),
                        min_pu=x.low.min(),max_pu=x.high.max(),loss_kwh=x.loss.sum()*.25).items():
        assert abs(r[k]-value)<1e-7,(k,value,r[k])


def verify():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    root=recipe.data_root()/"models"/"flexibility"
    def trace(name):
        return pd.read_parquet(root/(name+".parquet"))
    forecasts=read("forecasts")["rows"]
    flex=read("flexibility")
    adoption=read("adoption")
    monitors=read("monitoring")
    assert len(forecasts)==6 and len(flex)==8 and len(adoption)==2 and len(monitors)==6
    validated={}
    for result in forecasts:
        name=result["network"]
        x=trace(name+"_forecast")
        ac=trace(name+"_original").iloc[2692:].reset_index(drop=True)
        assert len(x)==result["n"]==32444
        assert np.array_equal(x.target_step,np.arange(2692,35136))
        assert (x.target_step*15-x.issue_minute==45).all()
        assert (x.origin_step+4==x.target_step).all()
        for col,ref,tol in [("truth_kw","p",.000501),("trafo_pct","trafo",.000501),
                           ("line_pct","line",.000501),("min_pu","low",.0000051),("max_pu","high",.0000051)]:
            assert np.max(np.abs(x[col]-ac[ref]))<tol,(name,col)
        for k,r in result["models"].items():
            e=x.truth_kw-x[k+"_upper"]
            assert np.isclose(np.abs(x.truth_kw-x[k+"_point"]).mean(),r["mae_kw"])
            assert np.isclose(np.where(e>0,.98*e,-.02*e).mean(),r["q98_loss"])
            assert np.isclose((e<=0).mean(),r["coverage"])
            warn=x[k+"_upper"]>result["threshold_kw"]
            assert warn.sum()==r["warning_steps"]
            assert bad(ac).sum()==r["violations"] and (bad(ac)&warn).sum()==r["warned_violations"]
        r=monitors[name]
        assert r["meter_days"]==12*338
        assert r["scores"]["all"]["n"]==sum(v["n"] for k,v in r["scores"].items() if k!="all")
    for g,data in adoption.items():
        rows=data["rows"]
        assert len(rows)==35
        for seed in range(3):
            sets=[set(r["devices"]) for r in rows if r["seed"]==seed]
            assert len(sets)==11 and not sets[0] and len(sets[-1])==len(data["extras"])
            assert all(a<=b for a,b in zip(sets,sets[1:]))
        for row in rows:
            key=row["trace"]
            if key not in validated:
                df=trace(key)
                check_stats(df,row["ac"])
                validated[key]=row["validation"]
                if not row["devices"]:
                    assert np.allclose(df.p,trace(g+"_2024_original").p)
    max_error=0.
    for case in flex:
        key=case["name"]
        x=trace(key+"_original")
        check_stats(x,case["annual"])
        check_stats(x.iloc[2692:],case["baseline"])
        validated[key]=case["validation"]
        if not case["hls"]:
            assert not case["policies"]
            continue
        if not case["synthetic_stress"]:
            grid=bridge.load(key,"simbench")
            ids=np.flatnonzero(grid.net.load.profile.str.startswith("HLS"))
            cap=grid.net.load.p_mw.to_numpy()[ids]
            assert len(ids)==case["hls"]
            assert set(case["policies"])=={"evening","persistence","adapted","upper","telemetry_gaps"}
            assert np.allclose(x.ev_kw,grid.load_p[ids].sum(0)*1000)
        else:
            assert grid.network_id==key.removesuffix("_double")
        for policy,detail in case["policies"].items():
            tag=key+"_"+policy
            y=trace(tag)
            validated[tag]=detail["validation"]
            check_stats(y.iloc[2692:],detail["ac"])
            diff=bad(y).astype(int)-bad(x).astype(int)
            assert int((diff.iloc[2692:]>0).sum())==detail["new_breach_steps"]
            assert int((diff.iloc[2692:]<0).sum())==detail["cleared_steps"]
            assert np.allclose(y.p-x.p,y.ev_kw-x.ev_kw+y.loss-x.loss,atol=1e-7)
            # Recreate individual devices, then audit capacities, release times and deadlines separately.
            adjusted,_=f.move(grid.load_p,ids,cap,y.trigger.to_numpy())
            assert np.allclose(adjusted[ids].sum(0)*1000,y.ev_kw)
            slots=np.arange(28*96+72,35136-51,96)[:,None]+np.arange(52)
            original=grid.load_p[ids]
            actual=adjusted[ids]
            assert (actual<=cap[:,None]+1e-10).all() and (actual>=np.minimum(0,original)-1e-10).all()
            delta=actual-original
            assert np.isclose(np.maximum(delta,0).sum()*250,detail["shift_kwh"])
            error=delta[:,slots].cumsum(2)*250
            assert error.max()<1e-7
            max_error=max(max_error,float(np.abs(error[:,:,-1]).max()))
            delta[:,slots]=0
            assert not delta.any()
    assert max_error<1e-7
    assert all(v["pandapower_failed"]==v["fast_not_converged"]==0 for v in validated.values())
    counts=dict(verified_forecasts=sum(v["n"] for v in forecasts),unique_annual_runs=len(validated),
                checked_snapshots=sum(v["steps_checked"] for v in validated.values()),max_error_kwh=max_error)
    for k in ("vm_pu","line_loading_pct","trafo_loading_pct"):
        counts["max_diff_"+k]=max(v["max_abs_diff_"+k] for v in validated.values())
        assert counts["max_diff_"+k]<(1e-6 if k=="vm_pu" else .001)
    (OUT/"verification.json").write_text(json.dumps(counts,indent=2,allow_nan=False))
    print(counts)


if __name__=="__main__":
    verify()
