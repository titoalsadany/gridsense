"""Cross-domain transfer from the WPuQ-only checkpoints. All rows use target interval starts."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import torch

from . import datasets, recipe
from .suite import neural as nn, transfer, scoring
from .suite.models import conformal_offset
from .suite.deployment import alarms

FIT = 28*96
H = 4
GRIDS = ("rural3","urban6")
CASES = ("","_2024","_2034")
CFG = dict(hidden=64, batch=128, epochs=5, updates=24, lr=.0005, val_samples=256, patience=4)


def local():
    path = recipe.data_root()/"models"/"flexibility"
    path.mkdir(parents=True,exist_ok=True)
    return path


def checks(y, point, upper, threshold, stress):
    """Statistical peaks and AC violations have separate denominators."""
    a = y>threshold
    warn = upper>threshold
    return dict(mae_kw=float(np.abs(point-y).mean()), q98_loss=scoring.pinball(y,upper,.98,"upper"),
                coverage=scoring.success_rate(y,upper,"upper"), warning_steps=int(warn.sum()),
                high_steps=int(a.sum()), high_warned=int((a & warn).sum()),
                violations=int(stress.sum()), warned_violations=int((stress & warn).sum()),
                events=alarms(y,upper,threshold,H))


def baseline(y, times):
    return {"persistence":y[times-H],"weekly":y[times-7*96]}


def evaluate(name, device, folder):
    ds=datasets.load(name+"-ev00-s0",build_missing=False)
    y=ds.signals["trafo_p_kw"].to_numpy().ravel().astype(float)
    if not np.isfinite(y).all() or len(y)!=35136:
        raise ValueError("Unexpected SimBench series")
    calendar=transfer.calendar(pd.RangeIndex(len(y)),True)
    series=nn.Series(y,calendar,FIT,device)
    # Forecast the first post-fit target only once its origin is outside the fit.
    times=np.arange(672+H,len(y))
    cal=times<FIT
    test=times>=FIT+H
    idx=times[test]
    limit=float(np.quantile(y[:FIT],.95))
    frame=pd.DataFrame(dict(target_step=idx,origin_step=idx-H,issue_minute=(idx-H+1)*15,truth_kw=y[idx]))
    for key,signal,mode in [("min_pu","vm_pu","min"),("max_pu","vm_pu","max"),
                            ("line_pct","line_loading_pct","max"),("trafo_pct","trafo_loading_pct","max")]:
        frame[key]=getattr(ds.signals[signal],mode)(axis=1).to_numpy()[idx]
    stress=((frame.min_pu<.90)|(frame.max_pu>1.10)|(frame.line_pct>100)|(frame.trafo_pct>100)).to_numpy()
    models,logs={},[]
    def add(key,p,q):
        frame[key+"_point"]=p
        frame[key+"_upper"]=q
        models[key]=checks(y[idx],p,q,limit,stress)
    for k,p in baseline(y,times).items():
        add(k,p[test],p[test]+conformal_offset(y[times[cal]]-p[cal],.98))
    cold,adapted=[],[]
    for seed in range(3):
        file=recipe.data_root()/"models"/"transfer"/"transfer_sim2real"/f"scratch_main_all_{seed}.pt"
        state=torch.load(file,map_location=device,weights_only=True)
        net=nn.Forecaster().to(device)
        net.load_state_dict(state)
        frozen=nn.predict(net,series,times-H)[:,1,:].astype(float)
        updated,log=nn.fit([(series,FIT,FIT)],CFG,seed,device,state,fixed=True)
        pred=nn.predict(updated,series,idx-H)[:,1,:].astype(float)
        torch.save(updated.state_dict(),folder/f"{name}_{seed}.pt")
        cold.append(frozen)
        adapted.append(pred)
        logs.append(dict(seed=seed,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                         frozen_mae=float(np.abs(frozen[test,0]-y[idx]).mean()),
                         adapted_mae=float(np.abs(pred[:,0]-y[idx]).mean()),curve=log["curve"]))
    raw=np.mean(cold,axis=0)
    tuned=np.mean(adapted,axis=0)
    offset=conformal_offset(y[times[cal]]-raw[cal,2],.98)
    add("frozen",raw[test,0],raw[test,2])
    add("recalibrated",raw[test,0],raw[test,2]+offset)
    add("adapted",tuned[:,0],tuned[:,2])
    frame.to_parquet(folder/f"{name}_forecast.parquet",index=False)
    return dict(network=name,scale_kw=series.unit,threshold_kw=limit,offset_kw=offset,
                n=len(frame),models=models,seeds=logs)


def run():
    from threadpoolctl import threadpool_limits
    torch.set_num_threads(2)
    torch.backends.cudnn.deterministic=True
    torch.backends.cudnn.benchmark=False
    device="cuda" if torch.cuda.is_available() else "cpu"
    folder=local()
    rows=[]
    with threadpool_limits(limits=2):
        for g in GRIDS:
            for case in CASES:
                name=g+case
                row=evaluate(name,device,folder)
                rows.append(row)
                print(name,{k:round(v["mae_kw"],2) for k,v in row["models"].items()},flush=True)
    out=Path("results/flexibility")
    out.mkdir(exist_ok=True,parents=True)
    (out/"forecasts.json").write_text(json.dumps(dict(config=CFG,device=device,rows=rows),
                                                 indent=2,allow_nan=False),encoding="utf8")


if __name__=="__main__":
    run()
