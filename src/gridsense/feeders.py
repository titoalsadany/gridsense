"""FeederBW new-meter comparison. Run python -m gridsense.feeders."""

from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_pinball_loss
from .hybrid import recipe, features, partition, Q, H, loss

DAYS = (7, 14, 30, 45, 90, 180, 365)
DATES = ("2024-07-01", "2025-01-01")


def prepare(s, start, d):
    # No observation before installation enters even a lag or a calibration residual.
    i = pd.date_range(start - pd.Timedelta(days=d), periods=(d + 14) * 96, freq="15min")
    a = s.reindex(i)
    x, b = features(a.values, i)
    y = a.shift(-H).to_numpy()
    cut = start - pd.Timedelta(days=min(7, d // 4))
    valid = np.isfinite(y) & np.isfinite(x[:, [0, 1, 2, 3, 5, 6]]).all(1)
    if d >= 45:
        valid &= np.isfinite(b)
    tr, va, te = partition(i, valid, cut, start)
    return i, x, b, y, tr, va, te


def benchmark(s, start, site):
    cases = {d: prepare(s, start, d) for d in DAYS}
    common = set(range(14 * 96 - H))
    for d, (*_, te) in cases.items():
        common.intersection_update(te - d * 96)
    offsets = np.array(sorted(common), dtype=int)
    if len(common) < 1000:
        return []
    results = []
    for d, (i, x, b, y, tr, va, _) in cases.items():
        if len(tr) < 250 or len(va) < 80:
            return []
        te = offsets + d * 96
        obs = y[te]
        for name in ["tree", "hybrid", "PWCF"] if d >= 45 else ["tree"]:
            offset = b if name != "tree" else np.zeros(len(y))
            design = np.column_stack([x, b]) if name == "hybrid" else x
            pred = offset.copy()
            if name != "PWCF":
                model = HistGradientBoostingRegressor(
                    loss="quantile",
                    quantile=Q,
                    max_iter=80,
                    max_leaf_nodes=15,
                    early_stopping=False,
                    random_state=0,
                )
                model.fit(design[tr], (y - offset)[tr])
                ids = np.r_[va, te]
                pred[ids] += model.predict(design[ids])
            bias = np.quantile(y[va] - pred[va], Q, method="higher")
            v = pred[te] + bias
            score = loss(obs, v).mean()
            np.testing.assert_allclose(score, mean_pinball_loss(obs, v, alpha=Q))
            results.append(
                dict(
                    site=site,
                    start=str(start.date()),
                    days=d,
                    model=name,
                    train=len(tr),
                    cal=len(va),
                    test=len(te),
                    loss_kw=score,
                    coverage=(obs <= v).mean(),
                    scale_kw=np.abs(obs).mean(),
                    bias_kw=bias,
                )
            )
    return results


def run():
    path = recipe.data_root() / "hybrid"
    out = Path("results/feeders")
    out.mkdir(exist_ok=True, parents=True)
    records = []
    audit = []
    for n in range(2, 22):
        file = path / f"feeder_{n:03}.parquet"
        df = pd.read_parquet(
            file, columns=["feeder", "timestamp_UTC", "active_power_kW"]
        )
        assert df.feeder.eq(n).all()
        df.index = pd.to_datetime(df.timestamp_UTC, utc=True)
        assert df.index.is_unique and (df.index == df.index.floor("min")).all()
        g = df.active_power_kW.astype(float).resample("15min")
        s = g.mean().where(g.count() == 15)
        for date in DATES:
            rows = benchmark(s, pd.Timestamp(date, tz="UTC"), n)
            records.extend(rows)
            audit.append(
                dict(
                    site=n,
                    date=date,
                    rows=len(rows),
                    sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                )
            )
            print(n, date, len(rows), flush=True)
    a = pd.DataFrame(records)
    pd.DataFrame(audit).to_csv(out / "audit.csv", index=False)
    a.to_csv(out / "scores.csv", index=False)
    summarize(a).to_csv(out / "summary.csv", index=False)


def summarize(a):
    assert a.groupby(["site", "start"]).test.nunique().eq(1).all()
    a = a.assign(normalized=100 * a.loss_kw / a.scale_kw)
    ref = (
        a[(a.days == 365) & (a.model == "tree")].set_index(["site", "start"]).normalized
    )
    rows = []
    for (days, name), g in a.groupby(["days", "model"]):
        z = g.set_index(["site", "start"]).normalized
        assert z.index.equals(ref.index)
        diff = (z - ref).groupby(level=0).mean().values
        lo, hi = np.quantile(
            np.random.default_rng(42).choice(diff, (5000, len(diff))).mean(1),
            [0.025, 0.975],
        )
        rows.append(
            dict(
                days=days,
                model=name,
                sites=len(diff),
                loss=z.mean(),
                coverage=g.coverage.mean(),
                vs365pct=100 * (z.mean() / ref.mean() - 1),
                delta_low=lo,
                delta_high=hi,
            )
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    run()
