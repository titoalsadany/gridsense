"""Secondary experiments. Keep the primary transformer experiment unchanged."""
from pathlib import Path
import json
import tomllib
import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import QuantileRegressor
from gridsense import datasets, wpuq
from gridsense.suite import transfer as tr, neural as nn, wpuq_source as wp
from gridsense.suite.scoring import pinball


def homes(wide, cfg, device, folder):
    """Score four rotating quarter-hour origins per day to cover all 96 slots in 24 days."""
    source = tr.source(device, True)
    logs, rows = {}, []
    for seed in cfg["seeds"]:
        pre, logs[f"residential_{seed}"] = nn.fit(source,cfg,seed,device)
        torch.save(pre.state_dict(),folder/f"residential_{seed}.pt")
        for budget in (1,"all"):
            key = f"{budget}_{seed}"
            pool, index, cut = tr.target(wide,"main",budget,device,homes=True)
            end = pool[0][1]
            history = wide.loc[index]
            ids = tr.train_cohort(history,slice(end))[0]
            series = wp.by_target(wp.target_frame(history,ids))["home_total"]
            models = {}
            for name, init in (("scratch",None),("tuned",pre.state_dict())):
                models[name], logs[name+key] = nn.fit(pool,cfg,seed,device,init)
                torch.save(models[name].state_dict(), folder/f"homes_{name}_{key}.pt")
            cal = tr.calendar(index)
            scores = []
            for y in series.to_numpy().T:
                t, _ = nn.origins(y, cut, len(y), horizons=np.array([4]))
                t = t[(t-cut)%24 == ((t-cut)//96)%24]
                if not len(t) or np.nanstd(y[:end])==0:
                    continue
                s = nn.Series(y,cal,end,device)
                scores.append(dict(steps=len(t),persistence=pinball(y[t+4],y[t],.98,"upper"),
                              **{k:pinball(y[t+4],nn.predict(net,s,t)[:,1,2],.98,"upper")
                                 for k,net in models.items()}))
            data = pd.DataFrame(scores)
            row = dict(budget=budget,seed=seed,eligible=len(ids),fitted=len(pool),scored=len(scores),
                       steps=int(data.steps.sum()), paired_median=float((data.tuned-data.scratch).median()),
                       **{k:float(data[k].mean()) for k in ("scratch","tuned","persistence")})
            print(row,flush=True)
            rows.append(row)
    return dict(residential_sources=len(source),fits=logs,rows=rows)


def weather_check(weather,folder,wide,device):
    """Adjust fine-tuned q98 on Feb-Mar with and without observed origin temperature."""
    rows = []
    weather = weather.set_index("time").temp_c
    for seed in range(3):
        path = folder/f"main_1_{seed}_4.parquet"
        frame = pd.read_parquet(path)
        # Reconstruct calibration predictions from the identical checkpoint and frozen scale.
        checkpoint = folder/f"tuned_main_1_{seed}.pt"
        net = nn.Forecaster()
        net.load_state_dict(torch.load(checkpoint,map_location="cpu",weights_only=True))
        net.to(device)
        pool, index, cut = tr.target(wide,"main",1,device)
        s,_,stop = pool[0]
        t,_ = nn.origins(s.y,stop,cut,horizons=np.array([4]))
        fc = nn.predict(net,s,t)[:,1,2]
        temp = weather.reindex(index[t]).to_numpy()
        ok = np.isfinite(temp)
        resid = (s.y[t+4]-fc)[ok]
        reg = QuantileRegressor(quantile=.98,alpha=.001,solver="highs").fit(temp[ok,None],resid)
        test = weather.reindex(frame.origin).to_numpy()
        mask = np.isfinite(test)
        y = frame.truth.to_numpy()[mask]
        f = frame.tuned98.to_numpy()[mask]
        rows.append(dict(seed=seed,n=len(y), calibration=len(resid),
                         constant=pinball(y,f+np.quantile(resid,.98),.98,"upper"),
                         temperature=pinball(y,f+reg.predict(test[mask,None]),.98,"upper")))
    return rows


if __name__=="__main__":
    cfg = tomllib.loads(Path("configs/forecast/transfer_sim2real.toml").read_text())
    cfg["val_samples"]=32
    torch.set_num_threads(2)
    torch.backends.cudnn.deterministic=True
    device = "cuda" if torch.cuda.is_available() else "cpu"
    folder = datasets.data_root()/"models"/"transfer"/"transfer_sim2real"
    meters,weather = wpuq.load()
    wide = wp.wide_p(meters,wp.grid(meters))
    del meters
    result = homes(wide,cfg,device,folder)
    out = Path("results/transfer_sim2real")
    out.mkdir(exist_ok=True,parents=True)
    (out/"homes.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    if (folder/"main_1_2_4.parquet").exists():
        (out/"weather.json").write_text(json.dumps(weather_check(weather,folder,wide,device),indent=2,allow_nan=False))
