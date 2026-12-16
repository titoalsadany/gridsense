"""Descriptive sensitivity to households and injection duration. No refitting."""
import json
from pathlib import Path
import numpy as np
from gridsense.recipe import data_root


def run():
    out=Path("results/detection")
    s=json.loads((out/"metrics.json").read_text())
    folder=data_root()/"monitoring"/"detection"/s["run"]
    rows=json.loads((folder/"days.json").read_text())["rows"]
    with np.load(folder/"audit.npz",allow_pickle=False) as archive:
        z=dict(archive)
    homes=np.array([rows[i]["home"] for i in z["ids"]])
    a,b=z["spans"].T
    t=np.arange(96)
    active=(t>=a[:,None]) & (t<b[:,None])
    v1=(z["injected_monitor_v1"] & active).any(1)
    v2=(z["injected_monitor"] & active).any(1)
    values=[]
    for name in ("all","step","drift","spike","clock_shift"):
        chosen=z["changed"] & ((z["kinds"]==name) if name!="all" else True)
        diff=(v2.astype(float)-v1)
        scores=[float(diff[chosen & (homes!=h)].mean()) for h in np.unique(homes)]
        values.append(dict(pattern=name,events=int(chosen.sum()),delta=float(diff[chosen].mean()),
                           min_remove_one=min(scores),max_remove_one=max(scores)))
    durations=[]
    for name in ("step","drift","clock_shift"):
        for n in (8,16,24,32):
            idx=z["changed"] & (z["kinds"]==name) & (b-a==n)
            durations.append(dict(pattern=name,hours=n//4,n=int(idx.sum()),recall=float(v2[idx].mean())))
    (out/"sensitivity.json").write_text(json.dumps(dict(household=values,duration=durations),indent=2,allow_nan=False))
    print(values[0])
    for row in durations:
        print(row)


if __name__=="__main__":
    run()
