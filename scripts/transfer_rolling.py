"""Exploratory rolling origins. Fit for 28 days, score immediately for the next 28 days."""
import json
from pathlib import Path
import tomllib
import numpy as np
import pandas as pd
import torch

from gridsense import datasets, wpuq
from gridsense.suite import transfer as tr, neural as nn, wpuq_source as wp
from gridsense.suite.scoring import pinball


def run():
    cfg = tomllib.loads(Path("configs/forecast/transfer_sim2real.toml").read_text())
    folder = datasets.data_root()/"models"/"transfer"/"transfer_sim2real"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.set_num_threads(2)
    torch.backends.cudnn.deterministic = True
    meters,_ = wpuq.load()
    wide = wp.wide_p(meters,wp.grid(meters))
    del meters
    results = []
    end = 28*96
    for month in (4,7,10):
        begin = pd.Timestamp(year=2020,month=month,day=1,tz="UTC")
        y = wide[wp.TRANSFORMER].loc[begin-pd.Timedelta(days=28):begin+pd.Timedelta(days=28,minutes=-15)]
        s = nn.Series(y.to_numpy(),tr.calendar(y.index),end,device)
        t,_ = nn.origins(s.y,end,len(y),horizons=np.array([4]))
        for seed in cfg["seeds"]:
            src = torch.load(folder/f"source_{seed}.pt",map_location=device,weights_only=True)
            row = dict(month=month,seed=seed,steps=len(t))
            for name,initial in (("scratch",None),("tuned",src)):
                model,_ = nn.fit([(s,end,end)],cfg,seed,device,initial,fixed=True)
                pred = nn.predict(model,s,t)[:,1,2]
                row[name] = pinball(s.y[t+4],pred,.98,"upper")
            results.append(row)
            print(row,flush=True)
    Path("results/transfer_sim2real/rolling.json").write_text(json.dumps(results,indent=2,allow_nan=False))


if __name__ == "__main__":
    run()
