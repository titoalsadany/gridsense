"""Audit stored forecasts, matched comparisons and EV plug windows."""

import json, hashlib
import pandas as pd
import numpy as np
from pathlib import Path
from gridsense import recipe


def rolling(truth, forecast, idx):
    # At origin t, the latest observed target belongs to origin t-4 slots.
    err = pd.Series((truth - forecast).to_numpy(), index=idx)
    offset = err.rolling("28D", min_periods=7 * 96).quantile(
        0.98, interpolation="higher"
    )
    return (
        forecast.to_numpy()
        + offset.reindex(idx - pd.Timedelta(hours=1), method="ffill")
        .fillna(0)
        .to_numpy()
    )


def audit():
    root = recipe.data_root()
    src = root / "hybrid"
    path = Path("results/hybrid")
    results = json.loads((path / "forecast.json").read_text())
    rows = []
    daily = {}
    for site, meta in results.items():
        t = pd.read_parquet(src / (site + ".parquet"))
        assert t.origin.is_unique and t.origin.is_monotonic_increasing
        assert (t.target - t.origin == pd.Timedelta(hours=1)).all()
        assert len(t) == meta["counts"][2]
        np.testing.assert_allclose(
            t.pwcf_raw + t.neural_delta + meta["models"]["hybrid"]["bias"], t.hybrid
        )
        names = list(meta["models"])
        if site.startswith("TR") or site == "WPuQ":
            ab = pd.read_parquet(src / (site + "_controls.parquet"))
            assert len(ab) == len(t)
            for k in ab:
                t[k] = ab[k]
                names.append(k)
        if site == "WPuQ":
            old = pd.read_parquet(
                root / "models/transfer/transfer_sim2real/main_all_0_4.parquet"
            )
            assert np.array_equal(old.origin, t.origin)
            np.testing.assert_allclose(old.truth, t.truth)
            np.testing.assert_allclose(old.pwcf, t.pwcf_raw)
            for key in ["scratch98_cal", "tuned98_cal", "gbm_cal"]:
                t[key] = old[key]
                names.append(key)
        for k in ("PWCF", "direct", "hybrid", "tree", "last"):
            t[k + "_online"] = rolling(t.truth, t[k], pd.DatetimeIndex(t.origin))
            names.append(k + "_online")
        for key in names + ["pwcf_raw"]:
            diff = t.truth - t[key]
            err = np.where(diff > 0, 0.98 * diff, -0.02 * diff)
            assert np.isfinite(err).all()
            if key in meta["models"]:
                assert abs(meta["models"][key]["loss"] - err.mean()) < 1e-8
            high = t.truth > meta["limit"]
            alarm = t[key] > meta["limit"]
            rows.append(
                dict(
                    site=site,
                    model=key,
                    n=len(t),
                    possible=meta["possible"],
                    loss=err.mean(),
                    scaled=100 * err.mean() / meta["unit"],
                    coverage=(diff <= 0).mean(),
                    high=int(high.sum()),
                    hits=int((high & alarm).sum()),
                    false_slots=int((~high & alarm).sum()),
                )
            )
            if site.startswith("TR"):
                daily[site, key] = (
                    pd.Series(err / meta["unit"] * 100, index=t.target)
                    .resample("D")
                    .agg(["sum", "count"])
                )
    report = pd.DataFrame(rows)
    report.to_csv(path / "scores.csv", index=False)
    subset = report[report.site.str.startswith("TR")]
    scores = subset.groupby("model").agg(
        dict(scaled="mean", coverage="mean", high="sum", hits="sum", false_slots="sum")
    )
    scores.to_csv(path / "stream.csv")
    print(scores.round(4).to_string())
    print(
        report[report.site == "WPuQ"][
            ["model", "loss", "coverage", "hits", "false_slots"]
        ]
        .round(4)
        .to_string(index=False)
    )
    # Resample the same consecutive weeks at every station, retaining shared weather.
    stations = subset.site.unique()

    def array(k, col):
        return np.stack([daily[s, k][col].to_numpy() for s in stations])

    n = array("hybrid", "count")
    rng = np.random.default_rng(9)
    length = n.shape[1]
    ids = (
        rng.integers(length, size=(2000, (length + 6) // 7, 1)) + np.arange(7)
    ) % length
    ids = ids.reshape(2000, -1)[:, :length]
    counts = n[:, ids].sum(2)
    contrasts = {}
    for k in scores.index.drop("hybrid"):
        delta = array("hybrid", "sum") - array(k, "sum")
        means = delta.sum(1) / n.sum(1)
        boots = (delta[:, ids].sum(2) / counts).mean(0)
        contrasts[k] = dict(
            wins=int((means < 0).sum()),
            difference=float(means.mean()),
            interval=np.quantile(boots, [0.025, 0.975]).tolist(),
            gain_pct=float(-100 * means.mean() / scores.loc[k, "scaled"]),
        )
    (path / "contrasts.json").write_text(json.dumps(contrasts, indent=2))
    csv = src / "sessions.csv"
    assert (
        hashlib.md5(csv.read_bytes()).hexdigest() == "8bb7463d760cc846271b1ed9bdf808fd"
    )
    df = pd.read_csv(
        csv, sep=";", decimal=",", parse_dates=["plugin_time", "plugout_time"]
    )
    missing = int(df.plugout_time.isna().sum())
    df = df.dropna(subset=["plugout_time"]).copy()
    start = df.plugin_time
    end = df.plugout_time
    assert (end > start).all()
    # Candidate 18:00 is first local 18:00 on or after plug-in.
    evening = start.dt.normalize() + pd.Timedelta(hours=18)
    evening += pd.to_timedelta((start > evening).astype(int), unit="D")
    full = end >= evening + pd.Timedelta(hours=13)
    ev = dict(
        no_departure=missing,
        sessions=len(df),
        locations=df.location.nunique(),
        users=df.user_id.nunique(),
        full_window=int(full.sum()),
        median_hours=float(df.connection_time.median()),
        median_kwh=float(df.energy_session.median()),
    )
    print(ev)
    (path / "sessions.json").write_text(json.dumps(ev, indent=2))
    print(
        report[report.model == "hybrid"][["site", "n", "possible"]].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    audit()
