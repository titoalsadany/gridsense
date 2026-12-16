"""SimBench to WPuQ. The pilot never fits or evaluates on WPuQ test labels."""
import hashlib
import json
from pathlib import Path
import time
import tomllib
import numpy as np
import pandas as pd
import torch

from gridsense import datasets, wpuq
from . import neural as nn, wpuq_source as wp
from .deployment import train_cohort, alarms
from .models import fit_gbm, conformal_offset, offset_for_success
from .pwcf import pwcf
from .scoring import pinball, success_rate, mean_margin


def calendar(index, simulated=False):
    if simulated:
        slot = np.arange(len(index)) % 96 / 96
        day = (np.arange(len(index))//96 + 4) % 7
        a, b, off = np.sin(2*np.pi*slot), np.cos(2*np.pi*slot), day >= 5
    else:
        a, b, day, off = wp.calendar(index).T
    return np.column_stack([a, b, np.sin(2*np.pi*day/7), np.cos(2*np.pi*day/7), off])


def source(device, residential=False):
    pool, seen = [], set()
    for grid in ("rural3", "urban6"):
        ds = datasets.load(grid+"-ev00-s0", build_missing=False)
        data = ds.signals["trafo_p_kw"]
        if residential:
            homes = ds.elements["loads"]["profile"].str.startswith("H0")
            data = ds.signals["meter_p_kw"].iloc[:, homes.to_numpy(bool)]
        end = len(data)-28*96
        for y in data.to_numpy().T:
            x = y[:end]
            if np.ptp(x) == 0:
                continue
            key = np.round(x/np.max(np.abs(x)), 5).tobytes()
            if key not in seen:
                seen.add(key)
                pool.append((nn.Series(y, calendar(data.index, True), end, device), end, len(y)))
    if not pool:
        raise ValueError("No source profiles")
    return pool


def target(wide, split, months, device, pilot=False, homes=False):
    # No history before budget enters the tensors, selection, scale or features.
    w = wp.split_window(split)
    start, _ = w.parts["train"]
    val = w.parts["validation"][0]
    test, last = w.parts["test"]
    if months == "28d":
        start = val-pd.Timedelta(days=28)
    elif months != "all":
        start = val-pd.DateOffset(months=months)
    selection_end = val+pd.DateOffset(months=1)
    frame = wide.loc[start:selection_end-pd.Timedelta(minutes=15) if pilot else last]
    end, stop, cut = frame.index.searchsorted([val, selection_end, test]).tolist()
    ids = train_cohort(frame, slice(end))[0] if homes else []
    values = wp.by_target(wp.target_frame(frame, ids))
    cal = calendar(frame.index)
    pool = []
    for y in values["home_total" if homes else "transformer"].to_numpy().T:
        if len(nn.origins(y, 0, end)[0]):
            pool.append((nn.Series(y, cal, end, device), end, stop))
    if not pool:
        raise ValueError("No eligible series")
    return pool, frame.index, cut


def run(path, pilot=True):
    cfg = tomllib.loads(Path(path).read_text(encoding="utf-8-sig"))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.set_num_threads(2)
    name = "transfer_pilot" if pilot else "transfer_sim2real"
    folder = datasets.data_root()/"models"/"transfer"/name
    folder.mkdir(exist_ok=True, parents=True)
    metrics = dict(config=cfg, device=torch.cuda.get_device_name() if device=="cuda" else device,
                   torch=str(torch.__version__), cuda=torch.version.cuda, fits={}, rows=[])
    meters, _ = wpuq.load()
    wide = wp.wide_p(meters, wp.grid(meters))
    del meters
    metrics["data_hash"] = hashlib.sha256(wide.to_numpy().tobytes()).hexdigest()
    src = source(device)

    def train(label, pool, seed, initial=None, fixed=False):
        model, log = nn.fit(pool, cfg, seed, device, initial, fixed)
        metrics["fits"][label] = dict(log, series=len(pool))
        torch.save(model.state_dict(), folder/(label+".pt"))
        print(label, log["epoch"], log["seconds"], flush=True)
        return model

    cache = {}
    for seed in cfg["seeds"][:1] if pilot else cfg["seeds"]:
        pre = train(f"source_{seed}", src, seed)
        for split, budget in ([("main", 1)] if pilot else
                              [("main", b) for b in (1, 3, 6, "all", "28d")]+[("precovid", "all")]):
            pool, index, cut = target(wide, split, budget, device, pilot)
            key = f"{split}_{budget}_{seed}"
            scratch = train("scratch_"+key, pool, seed, fixed=budget=="28d")
            tuned = train("tuned_"+key, pool, seed, pre.state_dict(), fixed=budget=="28d")
            if not pilot:
                compare(metrics, folder, key, pool[0], index, cut, pre, scratch, tuned, cache)
                (folder/"progress.json").write_text(json.dumps(metrics, allow_nan=False))
    out = Path("results")/name
    out.mkdir(exist_ok=True, parents=True)
    (out/"metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False))
    return metrics

def compare(metrics, folder, key, spec, index, cut, pre, scratch, tuned, cache):
    """Same usable issue times per horizon. Calibration labels finish before test."""
    from sklearn.linear_model import Ridge
    s, end, stop = spec
    strict = "_28d_" in key
    y = s.y
    start = end if strict else stop
    t, mask = s.rows(start, len(y))
    nets = {k: nn.predict(m,s,t) for k,m in
            (("scratch",scratch),("tuned",tuned),("frozen",pre))}
    limit = float(np.nanquantile(y[:end] if strict else y[end:cut], .99))
    cal = calendar(index)
    for j, h in enumerate(nn.H.tolist()):
        lag = np.array([0,1,2,3,4,8,92,96,668,672])
        def design(o):
            return np.column_stack([y[o[:,None]-lag],cal[o+h]])
        train = np.arange(672, end-h)
        train = train[np.isfinite(design(train)).all(1) & np.isfinite(y[train+h])]
        valid = mask[:,j].isfinite().cpu().numpy() & (t>=672)
        o = t[valid]
        X = design(o)
        ref = pwcf(y,h,96,"upper",min_days=14)[o]
        keep = np.isfinite(X).all(1) & np.isfinite(ref)
        o, X, ref = o[keep], X[keep], ref[keep]
        v = (o+h < cut)
        test = (o >= cut)
        if strict:
            # 28 days of fit directly followed by a rolling test, no additional development period.
            test = o >= end
        a, b = design(train), y[train+h]
        ck = (key.rsplit("_",1)[0],h)
        if ck not in cache:
            cache[ck] = dict(persistence=y[o], seasonal=y[o+h-672], pwcf=ref,
                    linear=Ridge().fit(a,b).predict(X),
                    gbm=fit_gbm(a,b).predict(X), gbm98=fit_gbm(a,b,"quantile",.98).predict(X))
        pred = cache[ck].copy()
        for name, p in nets.items():
            for i, tag in enumerate(("50","95","98")):
                pred[name+tag] = p[valid,j,i][keep].astype(float)
        truth = y[o+h]
        if not strict:
            matched = success_rate(truth[v], ref[v], "upper")
            for name in ("gbm","scratch98","tuned98","frozen98"):
                r = truth[v]-pred[name][v]
                pred[name+"_cal"] = pred[name]+conformal_offset(r,.98)
                pred[name+"_matched"] = pred[name]+offset_for_success(r,matched)
        first = end if strict else cut
        frame = pd.DataFrame(dict(origin=index[o[test]], issue=index[o[test]]+pd.Timedelta(minutes=15),
                                  target=index[o[test]+h], truth=truth[test],
                                  **{k:x[test] for k,x in pred.items()}))
        frame.to_parquet(folder/f"{key}_{h}.parquet",index=False)
        row = dict(run=key, horizon=h*15, available=len(frame), eligible=len(y)-first-h,
                   train_n=len(train), limit=limit, models={})
        for name, x in pred.items():
            level = .95 if name.endswith("95") else .98
            yt, yp = truth[test], x[test]
            full = np.full(len(y)-first, np.nan)
            full[o[test]+h-first] = yp
            row["models"][name] = dict(mae=float(np.abs(yt-yp).mean()),
                level=level,pinball=pinball(yt,yp,level,"upper"), coverage=success_rate(yt,yp,"upper"),
                margin=mean_margin(yt,yp,"upper"), events=alarms(y[first:], full, limit, h))
        metrics["rows"].append(row)

if __name__ == "__main__":
    import argparse
    from threadpoolctl import threadpool_limits
    cli = argparse.ArgumentParser()
    cli.add_argument("--full", action="store_true")
    cli.add_argument("--config", default="configs/forecast/transfer_sim2real.toml")
    args = cli.parse_args()
    with threadpool_limits(limits=2):
        run(args.config, not args.full)
