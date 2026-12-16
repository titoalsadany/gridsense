"""Independently count detection alarms from private traces without invoking the detector."""
import json
from pathlib import Path
import numpy as np
from gridsense import recipe,wpuq
from gridsense.suite import wpuq_source as wp
from gridsense.suite.deployment import train_cohort


def verify():
    stats=json.loads(Path("results/detection/metrics.json").read_text())
    folder=recipe.data_root()/"monitoring"/"detection"/stats["run"]
    records=json.loads((folder/"days.json").read_text())
    rows,queue=records["rows"],records["queue"]
    assert len(queue)==len(set(queue))==stats["review_sample"]
    meters,_=wpuq.load()
    wide=wp.wide_p(meters,wp.grid(meters))
    split=wp.split_window("main")
    ids,_=train_cohort(wide,split.steps("train",15))
    test=wide.iloc[split.steps("test",15)][ids]
    absent=test.isna().to_numpy().T.reshape(-1,96)
    assert absent.sum()==stats["missing_intervals"]
    assert np.array_equal(absent.sum(1),[r["missing"] for r in rows])
    assert len(rows)==stats["meter_days"] and len(ids)==stats["homes"]
    assert sum("monitor" in rows[i]["reason"] for i in queue)==50
    assert all(rows[i]["missing"]<96 for i in queue)
    with np.load(folder/"audit.npz",allow_pickle=False) as z:
        assert np.array_equal(absent,z["measured_missing"])
        ix=z["ids"]
        assert len(ix)==stats["eligible"]==len(set(ix)) and not absent[ix].any()
        assert (~z["changed"]).sum()==stats["unchanged"]
        for method,total in stats["measured_days"].items():
            alerts=z["measured_"+method]
            assert alerts.any(1).sum()==total
            for day,record in zip(alerts,rows):
                assert record["reason"].get(method,-1)==(day.argmax() if day.any() else -1)
        for method,table in stats["injected"].items():
            observed=z["measured_"+method][ix]
            changed=z["injected_"+method]
            controls=[]
            delays=[]
            for clean,alt,(a,b) in zip(observed,changed,z["spans"]):
                assert 0<=a<b<=96 and np.array_equal(clean[:a],alt[:a])
                pos=np.flatnonzero(alt[a:b])
                delays.append(int(15*(pos[0]+1)) if len(pos) else 0)
                controls.append(bool(clean[a:b].any()))
            for pattern,r in table.items():
                mask=z["changed"] & ((z["kinds"]==pattern) if pattern!="all" else True)
                dt=np.array(delays)[mask]
                c=np.array(controls)[mask]
                tp,fp=int((dt>0).sum()),int(c.sum())
                assert (len(dt),tp,fp,len(dt)-tp)==(r["n"],r["tp"],r["fp"],r["fn"])
                assert ((dt>0)&~c).sum()==r["new_hits"]
                assert (float(np.median(dt[dt>0])) if tp else None)==r["delay_min"]
                assert (tp/(tp+fp) if tp+fp else None)==r["precision"]
                assert (tp/len(dt) if len(dt) else None)==r["recall"]
                assert (2*tp/(len(dt)+tp+fp) if len(dt) else None)==r["f1"]
    print("Verified",len(rows),"meter-days,",len(ix),"pairs,",sum(map(len,stats["injected"].values())),"score rows")
    print("Replay",folder/"index.html")


if __name__=="__main__":
    verify()
