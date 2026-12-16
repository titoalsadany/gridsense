"""detection offline replay, paired evaluation, and local review."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import monitoring as m, recipe, wpuq
from .suite import wpuq_source as wp
from .suite.deployment import train_cohort

SEED = 51
BUDGET = .02


def build(meters, split, *, fitted_only=False):
    index = wp.grid(meters)
    wide = wp.wide_p(meters,index)
    train,val,test = [split.steps(k,15) for k in ("train","val","test")]
    homes,_ = train_cohort(wide,train)
    hist = meters[meters.time.between(index[train.start],index[train.stop-1])]
    known = hist.groupby("id", observed=True).pv_home.any()
    # Household-only channel preserves the meaning of repeated readings and net export.
    rng = np.random.default_rng(SEED)
    sample, arrays = [], []
    for home in homes:
        x = wide[home].iloc[train.start:test.stop].to_numpy(dtype=float).reshape(-1,m.DAY)
        med,scale = m.history(x)
        before = np.vstack([np.full(7,np.nan), x[:-1,-7:]])
        cutoff = (val.start-train.start)//m.DAY
        f = m.features(x[:cutoff],med[:cutoff],scale[:cutoff],before[:cutoff])
        usable = f[np.isfinite(f).all(2)]
        if len(usable):
            sample.append(usable[rng.choice(len(usable),min(len(usable),2000),replace=False)])
        arrays.append((x[cutoff:],med[cutoff:],scale[cutoff:],before[cutoff:]))
    if not sample:
        raise ValueError("No complete household history")
    forest = m.train_forest(np.concatenate(sample),SEED)
    x,med,scale,before = [np.concatenate(a) for a in zip(*arrays)]
    days = (test.stop-val.start)//m.DAY
    is_val = np.tile(np.arange(days)<(test.start-val.start)//m.DAY,len(homes))
    features = m.features(x,med,scale,before)
    previous = np.vstack([np.full(7,np.nan),(x-med)[:-1,-7:]])
    previous[::days] = np.nan  # first validation day per home has no stored prior validation residuals
    persistent = m.sustained(x,med,previous)
    base = m.scores(features[is_val],forest)
    calibration = (*m.calibrate(dict(base,sustained=persistent[is_val]),BUDGET),m.calibrate(base,BUDGET))
    if fitted_only:
        return forest, calibration
    previous = previous[~is_val]
    unknown = np.repeat([not known.get(h,False) for h in homes],days)[~is_val]
    x,med,scale,before = [a[~is_val] for a in (x,med,scale,before)]
    flags = m.rules(x,before,unknown)
    clean = m.detect(features[~is_val],flags,forest,calibration,persistent[~is_val])
    # Freeze all choices before evaluating counterfactual test days.
    eligible = np.flatnonzero(np.isfinite(features[~is_val]).all((1,2)))
    if len(eligible)<len(m.KINDS):
        raise ValueError("Too few complete test days")
    rng.shuffle(eligible)
    kinds = np.resize(m.KINDS,len(eligible))
    alt,spans = m.inject(x[eligible],kinds,SEED+1)
    changed = ~np.isclose(alt,x[eligible],equal_nan=True).all(1)
    af = m.features(alt,med[eligible],scale[eligible],before[eligible])
    altered = m.detect(af,m.rules(alt,before[eligible],unknown[eligible]),forest,calibration,
                       m.sustained(alt,med[eligible],previous[eligible]))
    scores = {}
    for method,alarms in altered.items():
        scores[method] = {k:m.evaluate(clean[method][eligible],alarms,spans,
                              changed if k=="all" else changed & (kinds==k)) for k in ("all",*m.KINDS)}
    days = (test.stop-test.start)//m.DAY
    dates = index[test][::m.DAY].strftime("%Y-%m-%d").tolist()
    digest = hashlib.sha256(wide[homes].iloc[train.start:test.stop].to_numpy().tobytes()).hexdigest()
    stats = dict(seed=SEED, split=split.name, data_hash=digest, homes=len(homes),
                 meter_days=len(x), missing_intervals=int(np.isnan(x).sum()), eligible=len(eligible),
                 unchanged=int((~changed).sum()), train_samples=sum(map(len,sample)),budget=BUDGET,
                 limits=calibration[1], injected=scores,
                 measured_days={k:int(a.any(1).sum()) for k,a in {**clean,**flags}.items()},
                 complete_rates={k:float(a[eligible].any(1).mean()*100) for k,a in clean.items()})
    rows = []
    for i,day in enumerate(x):
        reason = {k:int(np.argmax(a[i])) for k,a in {**flags,**clean}.items() if a[i].any()}
        rows.append(dict(home=homes[i//days],date=dates[i%days],reason=reason,
                         missing=int(np.isnan(day).sum()),known_pv=bool(not unknown[i])))
    frame = pd.DataFrame(rows)
    frame["alert"] = clean["monitor"].any(1)
    frame["first"] = [r.get("monitor",-1) for r in frame.reason]
    # Randomly interleave flagged and unflagged observed days without displaying detector labels.
    queue = []
    for value in (True,False):
        candidates = np.flatnonzero((frame.alert==value) & (frame.missing<96))
        queue.extend(rng.choice(candidates,min(50,len(candidates)),replace=False).tolist())
    rng.shuffle(queue)
    # Count missing episodes across midnight on the full meter grid.
    absent = np.isnan(x.reshape(len(homes),-1))
    stats["gap_episodes"] = int((absent & ~np.c_[np.zeros(len(homes),bool),absent[:,:-1]]).sum())
    stats["full_gap_days"] = int((frame.missing==96).sum())
    stats["review_sample"] = len(queue)
    return stats,rows,x,med,queue,clean,flags,eligible,kinds,spans,changed,altered


def write_run(out):
    meters,_ = wpuq.load()
    stats,rows,x,med,queue,clean,flags,ids,kinds,spans,changed,altered = build(meters,wp.split_window("main"))
    folder = recipe.data_root()/"monitoring"/"detection"
    folder.mkdir(parents=True,exist_ok=True)
    # Version local records by input and scoring output to prevent labels from migrating.
    key = hashlib.sha256(json.dumps([stats,rows,queue],sort_keys=True).encode()).hexdigest()[:16]
    stats["run"]=key
    private = folder/key
    private.mkdir(exist_ok=True)
    payload = dict(run=key,rows=rows,queue=queue,
                   actual=compact(x),expected=compact(med))
    template = Path(__file__).with_name("monitor.html").read_text(encoding="utf8")
    (private/"index.html").write_text(template.replace("/*DATA*/",json.dumps(payload,separators=(",",":"),
                                             allow_nan=False).replace("<","\\u003c")),encoding="utf8")
    (private/"days.json").write_text(json.dumps(dict(rows=rows,queue=queue)),encoding="utf8")
    np.savez_compressed(private/"audit.npz", ids=ids,kinds=kinds,spans=spans,changed=changed,
                        **{"measured_"+k:a for k,a in {**clean,**flags}.items()},
                        **{"injected_"+k:a for k,a in altered.items()})
    root = Path(out)/"detection"
    root.mkdir(exist_ok=True,parents=True)
    (root/"metrics.json").write_text(json.dumps(stats,indent=2,allow_nan=False),encoding="utf8")
    (root/"README.md").write_text(report(stats),encoding="utf8")
    print("Local replay:",private/"index.html")
    print("Study:", root/"README.md")
    return stats


def compact(data):
    return [[None if not np.isfinite(v) else round(float(v),3) for v in day] for day in data]


def report(s):
    lines = ["# GridSense · Household monitoring", "",
        f"WPuQ main split · {s['homes']} training-selected households · {s['meter_days']:,} test meter-days. "
        f"{s['missing_intervals']:,} readings absent. Household P only, excluding the separate heat pump.",
        f"Missing readings form {s['gap_episodes']} contiguous episodes within the test window. "
        f"{s['full_gap_days']} days have no readings.", "", "## Measured replay", "",
        "These counts describe review workload. Field accuracy requires human adjudication. "
        "Rates use complete days with sufficient context. Counts use all days and include missing telemetry.",
        "", "| Method | Days flagged | Per 100 complete days |","|---|---:|---:|"]
    for k,n in s["measured_days"].items():
        rate = s["complete_rates"].get(k)
        label = "—" if rate is None else f"{rate:.2f}"
        lines.append(f"| {k} | {n} | {label} |")
    lines += ["", "## Paired injection experiment", "",
        f"{s['eligible']:,} fully scoreable test days. {s['unchanged']} unchanged injections excluded. "
        "Each event has a control at the identical time on the original day. "
        "Precision and F1 use this 1:1 design. New hits exclude windows also flagged on the original trace. "
        "Median delay includes the first 15-minute measurement. All methods use the same event windows.", "",
        "| Detector | Pattern | Events | Hits | New hits | Control alerts | Precision | Recall | F1 | Delay min |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for method,table in s["injected"].items():
        for k,r in table.items():
            vals = [r[t] for t in ("n","tp","new_hits","fp","precision","recall","f1","delay_min")]
            lines.append(f"| {method} | {k} | "+" | ".join("—" if v is None else
                         str(v) if isinstance(v,int) else f"{v:.3f}" for v in vals)+" |")
    lines += ["", "Monitor v1 uses the three statistical baselines and rules. The exploratory monitor "
              "adds sustained excess after seeing v1 results. Its thresholds use validation only. "
              "Matched controls are original observations and can contain real irregularities. "
              "A detector can flag an event without diagnosing the correct cause."]
    return "\n".join(lines)+"\n"

def review(source, out, reviewer):
    """Import an offline review export. Preserve prior decisions in an append-only ledger."""
    import datetime
    import re
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", reviewer):
        raise ValueError("Provide a short reviewer ID")
    key = json.loads((Path(out)/"detection"/"metrics.json").read_text())["run"]
    if not re.fullmatch("[0-9a-f]{16}",key):
        raise ValueError("Invalid run")
    folder = recipe.data_root()/"monitoring"/"detection"/key
    data = json.loads((folder/"days.json").read_text())
    with Path(source).open(encoding="utf-8-sig",newline="") as f:
        batch = parse(csv.DictReader(f),key,len(data["rows"]))
    history = folder/"labels.csv"
    latest = {}
    if history.exists():
        with history.open(encoding="utf8",newline="") as f:
            for r in csv.DictReader(f):
                if r["reviewer"]==reviewer:
                    latest[int(r["index"])] = r["decision"]
    with history.open("a",encoding="utf8",newline="") as f:
        writer = csv.writer(f)
        if not f.tell():
            writer.writerow(["run","index","decision","reviewer","utc"])
        for i,label in batch.items():
            if latest.get(i)!=label:
                writer.writerow([key,i,label,reviewer,datetime.datetime.now(datetime.timezone.utc).isoformat()])
                latest[i]=label
    counts = {}
    for mode in ("flagged","control"):
        group = [i for i in data["queue"] if ("monitor" in data["rows"][i]["reason"])==(mode=="flagged")]
        labels = [latest.get(i) for i in group]
        n = labels.count("confirmed")+labels.count("normal")
        counts[mode]=dict(sample=len(group),adjudicated=n,uncertain=labels.count("uncertain"),
                          confirmed=labels.count("confirmed"), confirmed_fraction=labels.count("confirmed")/n if n else None)
    (folder/f"review_{reviewer}.json").write_text(json.dumps(counts,indent=2))
    print(counts)
    return counts


def parse(records,key,n):
    batch={}
    for r in records:
        if set(r)!={"run","index","decision"} or r["run"]!=key:
            raise ValueError("Review file or study mismatch")
        if not (r["index"] or "").isdigit() or not 0<=int(r["index"])<n:
            raise ValueError("Unknown record")
        i = int(r["index"])
        if i in batch or r["decision"] not in ("confirmed","normal","uncertain","reset"):
            raise ValueError("Duplicate or invalid decision")
        batch[i]=r["decision"]
    return batch
