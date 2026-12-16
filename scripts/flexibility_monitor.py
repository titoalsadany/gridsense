"""Replay the detection detector without tuning on the scenario test data."""
import json
from pathlib import Path
import numpy as np
from gridsense import datasets, wpuq, detection, monitoring as m, bridge
from gridsense.suite import wpuq_source as wp


def candidates(name):
    grid=bridge.load(name,"simbench")
    d=datasets.load(name+"-ev00-s0",build_missing=False)
    loads=d.elements["loads"]
    if grid.net.load.profile.tolist()!=loads.profile.tolist():
        raise ValueError("Meter order changed")
    pv=set(d.elements["pv"].meter_load)
    values=d.signals["meter_p_kw"].to_numpy()
    keys={}
    for i,r in enumerate(loads.itertuples()):
        if str(r.profile).startswith("H0"):
            k=(grid.net.bus.at[r.bus,"source_name"],r.profile)
            if k in keys:
                keys[k]=None
            else:
                keys[k]=(values[:,i].copy(),i not in pv)
    return {k:v for k,v in keys.items() if v is not None}


def benchmark(inputs,forest,cal):
    arrays=[]
    for y,unknown in inputs:
        x=y.reshape(-1,96)
        med,scale=m.history(x)
        arrays.append((x[28:],med[28:],scale[28:],x[27:-1,-7:],
                       (x-med)[27:-1,-7:],np.full(len(x)-28,unknown)))
    x,med,scale,prior,delta,unknown=[np.concatenate(a) for a in zip(*arrays)]
    def detect(y):
        return m.detect(m.features(y,med,scale,prior),m.rules(y,prior,unknown),forest,cal,
                        m.sustained(y,med,delta))["monitor"]
    kinds=np.resize(m.KINDS,len(x))
    np.random.default_rng(61).shuffle(kinds)
    alt,spans=m.inject(x,kinds,62)
    changed=~np.isclose(alt,x,equal_nan=True).all(1)
    original,altered=detect(x),detect(alt)
    return dict(meter_days=len(x),days_flagged=int(original.any(1).sum()),
                control_rate=float(original.any(1).mean()),
                scores={k:m.evaluate(original,altered,spans,changed if k=="all" else changed & (kinds==k))
                        for k in ("all",*m.KINDS)})


def run():
    meters,_=wpuq.load()
    forest,cal=detection.build(meters,wp.split_window("main"),fitted_only=True)
    del meters
    if cal[1]!=json.loads(Path("results/detection/metrics.json").read_text())["limits"]:
        raise ValueError("detection calibration mismatch")
    result={}
    for g in ("rural3","urban6"):
        pool={g+k:candidates(g+k) for k in ("","_2024","_2034")}
        common=sorted(set.intersection(*(set(v) for v in pool.values())))
        if len(common)<12:
            raise ValueError("Insufficient matched profiles")
        chosen=[common[i] for i in np.random.default_rng(60).choice(len(common),12,replace=False)]
        for name,values in pool.items():
            r=benchmark([values[k] for k in chosen],forest,cal)
            result[name]=dict(matched=len(common),sample=len(chosen),**r)
            print(name,r["control_rate"],r["scores"]["all"]["recall"],flush=True)
    Path("results/flexibility/monitoring.json").write_text(json.dumps(result,indent=2,allow_nan=False))


if __name__=="__main__":
    run()
