"""German LV replay. Run python -m gridsense.validation from the repository."""

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_pinball_loss
from .hybrid import features, partition, Q, H, loss, recipe, wpuq


def adapt(i, y, p):
    errors = pd.Series(y - p, index=i + pd.Timedelta(hours=1))
    correction = errors.rolling("28D", min_periods=672).quantile(
        Q, interpolation="higher"
    )
    return p + correction.reindex(i).fillna(0).to_numpy()


def window(i, tr, days, cut):
    return tr[(i[tr] >= cut - pd.Timedelta(days=days)) & (i[tr + H] < cut)]


def paired(d):
    starts = np.random.default_rng(91).integers(len(d), size=(2000, (len(d) + 6) // 7))
    j = (starts[:, :, None] + np.arange(7)).reshape(2000, -1)[:, : len(d)] % len(d)
    return np.quantile(d[j].mean(1), [0.025, 0.975])


def run():
    root = recipe.data_root()
    out = Path("results/validation")
    out.mkdir(exist_ok=True, parents=True)
    i = pd.date_range(
        "2018-05-01", "2021-01-01", freq="15min", inclusive="left", tz="UTC"
    )
    m = (
        pd.read_parquet(
            root / "wpuq" / wpuq.METERS, filters=[("id", "==", "TRANSFORMER")]
        )
        .set_index("time")
        .reindex(i)
    )
    rows = []
    import hashlib

    file = root / "hybrid/bw.parquet"
    if (
        hashlib.sha256(file.read_bytes()).hexdigest()
        != "18fce2a654edb5196724da29ca53372898510b44a22c54d3ee676f4f2337cf20"
    ):
        raise ValueError("FeederBW checksum")
    bw = pd.read_parquet(
        file, columns=["timestamp_UTC", "active_power_kW", "apparent_power_kVA"]
    )
    bw.index = pd.to_datetime(bw.pop("timestamp_UTC"), utc=True)
    assert bw.index.is_unique
    bins = bw.resample("15min")
    bw = bins.mean().where(bins.count() == 15)
    for target, s in [
        ("kW", m.p_kw),
        ("kVA", np.hypot(m.p_kw, m.q_kvar)),
        ("BW_kW", bw.active_power_kW),
        ("BW_kVA", bw.apparent_power_kVA),
    ]:
        external = target.startswith("BW")
        i = s.index
        x, b = features(s.values, i)
        y = s.shift(-H).values
        good = np.isfinite(np.column_stack([x, b, y])).all(1)
        for tag in ["BW001"] if external else ["archive", "Q1", "Q2", "Q3", "Q4"]:
            archive = tag == "archive"
            start = (
                i[len(i) * 3 // 4]
                if external
                else pd.Timestamp(
                    "2020-04-01"
                    if archive
                    else "2020-" + str(1 + 3 * (int(tag[-1]) - 1)).zfill(2) + "-01",
                    tz="UTC",
                )
            )
            cut = start - pd.Timedelta(days=91 if archive else 28)
            tr, va, te = partition(i, good, cut, start)
            if not archive and not external:
                te = te[i[te + H] < start + pd.DateOffset(months=3)]
            idx = i[te]
            truth = y[te]
            limit = np.quantile(y[va], 0.99)
            high = truth > limit
            for days in [0, 7, 14, 30, 90, 180] if archive else [0]:
                train = window(i, tr, days, cut) if days else tr
                unit = np.abs(x[train, 0]).mean()
                z = x.copy()
                z[:, :7] /= unit
                pred = {"PWCF": b, "last": s.values, "weekly": x[:, 4]}
                for key in ("tree", "tree_pwcf"):
                    hybrid = key == "tree_pwcf"
                    offset = b if hybrid else np.zeros(len(b))
                    design = np.column_stack([z, b / unit]) if hybrid else z
                    model = HistGradientBoostingRegressor(
                        loss="quantile",
                        quantile=Q,
                        max_iter=80,
                        max_leaf_nodes=15,
                        early_stopping=False,
                        random_state=0,
                    )
                    model.fit(design[train], (y - offset)[train])
                    pred[key] = offset + model.predict(design)
                fixed = {
                    k: v[te] + np.quantile(y[va] - v[va], Q, method="higher")
                    for k, v in pred.items()
                }
                if archive and not days and target == "kW":
                    for file, keys in [
                        ("hybrid/WPuQ.parquet", ["direct", "hybrid"]),
                        (
                            "models/transfer/transfer_sim2real/main_all_0_4.parquet",
                            ["tuned98_cal"],
                        ),
                    ]:
                        old = pd.read_parquet(root / file)
                        assert np.array_equal(old.origin, idx)
                        np.testing.assert_allclose(old.truth, truth)
                        if "tree" in old:
                            np.testing.assert_allclose(fixed["tree"], old.tree)
                        fixed.update({k: old[k].values for k in keys})
                for policy in ["fixed", "rolling"]:
                    forecasts = {
                        k: adapt(idx, truth, v) if policy == "rolling" else v
                        for k, v in fixed.items()
                    }
                    ref = loss(truth, forecasts["tree"])
                    for k, v in forecasts.items():
                        score = loss(truth, v)
                        np.testing.assert_allclose(
                            score.mean(), mean_pinball_loss(truth, v, alpha=Q)
                        )
                        daily = (
                            pd.Series(score - ref, index=idx)
                            .resample("D")
                            .mean()
                            .dropna()
                        )
                        lo, hi = paired(daily.values)
                        warn = v > limit
                        rows.append(
                            dict(
                                target=target,
                                period=tag,
                                fit_days=days or "all",
                                train=len(train),
                                cal=len(va),
                                test=len(te),
                                policy=policy,
                                model=k,
                                loss=score.mean(),
                                coverage=(truth <= v).mean(),
                                limit=limit,
                                high=high.sum(),
                                hits=(high & warn).sum(),
                                false_slots=(~high & warn).sum(),
                                daily_delta=daily.mean(),
                                low=lo,
                                upper=hi,
                            )
                        )
            print(target, tag, len(te), flush=True)
    pd.DataFrame(rows).to_csv(out / "scores.csv", index=False)


if __name__ == "__main__":
    run()
