"""hybrid retrospective quantile benchmark. python -m gridsense.hybrid"""

from pathlib import Path
import hashlib, json
import numpy as np
import pandas as pd
import torch
from torch import nn
from sklearn.ensemble import HistGradientBoostingRegressor
from . import recipe, wpuq
from .suite.pwcf import pwcf

Q = 0.98
H = 4
SEEDS = (0, 1, 2)


def features(y, index):
    y = np.asarray(y, float)
    if (
        len(index) != len(y)
        or not (np.diff(index.asi8) == pd.Timedelta("15min").value).all()
    ):
        # datetime resolution may vary across pandas versions
        if (
            len(index) != len(y)
            or not ((index[1:] - index[:-1]) == pd.Timedelta("15min")).all()
        ):
            raise ValueError("Quarter-hour grid required")
    s = pd.Series(y)
    base = pwcf(y, H, 96, "upper", min_days=14)
    slot = 2 * np.pi * (index.hour * 4 + index.minute // 15 + H) / 96
    a = np.column_stack(
        [
            y,
            s.shift(1),
            s.shift(4),
            s.shift(92),
            s.shift(668),
            s.rolling(8).mean(),
            s.rolling(8).std(),
            np.sin(slot),
            np.cos(slot),
            (index + pd.Timedelta(hours=1)).weekday >= 5,
        ]
    )
    return a, base


def partition(index, good, fit, cal):
    t = index + pd.Timedelta(hours=1)
    return [
        np.flatnonzero(good & mask)
        for mask in (t < fit, (index >= fit) & (t < cal), index >= cal)
    ]


def loss(y, p):
    e = y - p
    return np.maximum(e * Q, e * (Q - 1))


def train(x, y, seed):
    torch.manual_seed(seed)
    net = nn.Sequential(
        nn.Linear(x.shape[1], 32),
        nn.SiLU(),
        nn.Linear(32, 16),
        nn.SiLU(),
        nn.Linear(16, 1),
    )
    opt = torch.optim.AdamW(net.parameters(), lr=0.004)
    a, b = map(lambda z: torch.tensor(z, dtype=torch.float32), (x, y))
    for _ in range(12):
        for j in torch.randperm(len(a)).split(512):
            e = b[j] - net(a[j]).flatten()
            opt.zero_grad()
            torch.maximum(Q * e, (Q - 1) * e).mean().backward()
            opt.step()
    return net.eval()


def run_site(name, s, fit, cal, folder, frozen=None):
    idx = s.index
    x, b = features(s.values, idx)
    y = s.shift(-H).values
    good = np.isfinite(np.column_stack([x, b, y])).all(1)
    tr, va, te = partition(idx, good, fit, cal)
    if min(map(len, (tr, va, te))) < 500:
        raise ValueError((name, list(map(len, (tr, va, te)))))
    unit = max(np.abs(x[tr, 0]).mean(), 1e-6)
    x[:, :7] /= unit
    z = np.column_stack([x, b / unit])
    pred = {"PWCF": b, "last": s.values, "weekly": x[:, 4] * unit}
    nets = {}
    for key, design, offset in [("direct", x, np.zeros(len(y))), ("hybrid", z, b)]:
        nets[key] = [train(design[tr], (y - offset)[tr] / unit, seed) for seed in SEEDS]
        with torch.no_grad():
            a = torch.tensor(design, dtype=torch.float32)
            outputs = np.array([net(a).flatten().numpy() for net in nets[key]])
            pred[key] = offset + unit * outputs.mean(0)
            if frozen:
                pred["transfer_" + key] = offset + unit * np.mean(
                    [net(a).flatten().numpy() for net in frozen[key]], axis=0
                )
    pred["average"] = (pred["direct"] + b) / 2
    tree = HistGradientBoostingRegressor(
        loss="quantile",
        quantile=Q,
        max_iter=80,
        max_leaf_nodes=15,
        early_stopping=False,
        random_state=0,
    )
    pred["tree"] = tree.fit(x[tr], y[tr]).predict(x)
    limit = float(np.quantile(y[va], 0.99))
    out = pd.DataFrame(dict(origin=idx[te], target=idx[te + H], truth=y[te]))
    results = {}
    for k, p in pred.items():
        shift = float(np.quantile(y[va] - p[va], Q, method="higher"))
        v = p[te] + shift
        if not np.isfinite(v).all():
            raise ValueError(k)
        out[k] = v
        high = y[te] > limit
        warn = v > limit
        results[k] = dict(
            loss=float(loss(y[te], v).mean()),
            raw=float(loss(y[te], p[te]).mean()),
            bias=shift,
            coverage=float((y[te] <= v).mean()),
            warned=int((high & warn).sum()),
            false_slots=int((~high & warn).sum()),
        )
    out["pwcf_raw"] = b[te]
    out["neural_delta"] = pred["hybrid"][te] - b[te]
    out.to_parquet(folder / (name + ".parquet"))
    torch.save(
        {k: [net.state_dict() for net in group] for k, group in nets.items()},
        folder / (name + ".pt"),
    )
    return dict(
        counts=list(map(len, (tr, va, te))),
        unit=float(unit),
        limit=limit,
        high=int(high.sum()),
        possible=int((idx[:-H] >= cal).sum()),
        models=results,
    ), nets


def opsd(df):
    cols = [c for c in df if "residential" in c and c.endswith("_grid_import")]
    flags = df.interpolated.fillna("")
    a = df[cols].copy()
    for c in cols:
        a.loc[flags.str.contains(c, regex=False), c] = np.nan
    d = a.diff() * 4
    return d.where(d >= 0)


def main():
    torch.set_num_threads(2)
    root = recipe.data_root()
    folder = root / "hybrid"
    report = Path("results/hybrid")
    report.mkdir(exist_ok=True, parents=True)
    stats = {}

    def add(n, s, fit, cal, **kw):
        print(n, flush=True)
        stats[n], nets = run_site(
            n,
            s,
            pd.to_datetime(fit, utc=True),
            pd.to_datetime(cal, utc=True),
            folder,
            **kw,
        )
        (report / "forecast.json").write_text(
            json.dumps(stats, indent=2, allow_nan=False)
        )
        return nets

    m = pd.read_parquet(
        root / "wpuq" / wpuq.METERS,
        columns=["time", "p_kw"],
        filters=[("id", "==", "TRANSFORMER")],
    )
    s = m.set_index("time").p_kw.reindex(
        pd.date_range(
            "2018-05-01", "2021-01-01", freq="15min", inclusive="left", tz="UTC"
        )
    )
    nets = add("WPuQ", s, "2020-01-01", "2020-04-01")
    src = folder / "stream.csv"
    if hashlib.md5(src.read_bytes()).hexdigest() != "6a7fce6170230bcc73b69ba745509dad":
        raise ValueError("STREAM checksum")
    df = pd.read_csv(src, index_col="timestamp")
    df.index = pd.to_datetime(df.index, utc=True)
    df = df.reindex(
        pd.date_range(
            "2025-01-01", "2026-01-01", inclusive="left", freq="15min", tz="UTC"
        )
    )
    for c in df:
        add(c, df[c], "2025-07-01", "2025-10-01", frozen=nets)
    df = pd.read_csv(
        folder / "opsd.csv",
        index_col="utc_timestamp",
        usecols=lambda c: c in ("utc_timestamp", "interpolated")
        or ("residential" in c and c.endswith("_grid_import")),
    )
    df.index = pd.to_datetime(df.index, utc=True)
    for c, s in opsd(df).items():
        s = s.loc[s.first_valid_index() : s.last_valid_index()]
        add(
            c,
            s,
            s.index[int(len(s) * 0.60)].isoformat(),
            s.index[int(len(s) * 0.8)].isoformat(),
        )
    from . import bridge, future_grid

    for g in ["rural1", "rural2", "semiurb4", "semiurb5"]:
        data = bridge._from_simbench(g, "1-LV-" + g + "--0-sw")
        a, check = future_grid.solve(data.net, data.load_p, data.load_q, data.sgen_p)
        a.index = pd.date_range("2016-01-01", periods=len(a), tz="UTC", freq="15min")
        add(g, a.p, "2016-07-01", "2016-10-01", frozen=nets)
        (report / (g + ".json")).write_text(
            json.dumps(
                dict(
                    validation=check,
                    annual=future_grid.summary(a.reset_index(drop=True)),
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
