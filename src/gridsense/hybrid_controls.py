"""Follow-up controls after seeing the initial hybrid results."""

import numpy as np
import pandas as pd
import torch
import json
from pathlib import Path
from . import hybrid as p, recipe, wpuq


def controls(name, s, f, c, folder):
    x, b = p.features(s.values, s.index)
    y = s.shift(-4).values
    good = np.isfinite(np.column_stack([x, b, y])).all(1)
    tr, va, te = p.partition(
        s.index, good, pd.to_datetime(f, utc=True), pd.to_datetime(c, utc=True)
    )
    unit = np.abs(x[tr, 0]).mean()
    x[:, :7] /= unit
    z = np.column_stack([x, b / unit])
    ref = pd.read_parquet(folder / (name + ".parquet"))
    assert np.array_equal(ref.origin, s.index[te])
    out = {}
    for key, design, base in [
        ("input_only", z, np.zeros(len(y))),
        ("offset_only", x, b),
    ]:
        models = [p.train(design[tr], (y - base)[tr] / unit, j) for j in p.SEEDS]
        with torch.no_grad():
            a = torch.tensor(design, dtype=torch.float32)
            v = base + unit * np.mean([m(a).flatten().numpy() for m in models], axis=0)
        out[key] = v[te] + np.quantile(y[va] - v[va], 0.98, method="higher")
    pd.DataFrame(out).to_parquet(folder / (name + "_controls.parquet"))


def main():
    torch.set_num_threads(2)
    root = recipe.data_root()
    folder = root / "hybrid"
    s = (
        pd.read_parquet(
            root / "wpuq" / wpuq.METERS,
            columns=["time", "p_kw"],
            filters=[("id", "==", "TRANSFORMER")],
        )
        .set_index("time")
        .p_kw
    )
    controls(
        "WPuQ",
        s.reindex(
            pd.date_range(
                "2018-05-01", "2021-01-01", freq="15min", inclusive="left", tz="UTC"
            )
        ),
        "2020-01-01",
        "2020-04-01",
        folder,
    )
    df = pd.read_csv(folder / "stream.csv", index_col="timestamp")
    df.index = pd.to_datetime(df.index, utc=True)
    df = df.reindex(
        pd.date_range(
            "2025-01-01", "2026-01-01", inclusive="left", freq="15min", tz="UTC"
        )
    )
    for c in df:
        print(c, flush=True)
        controls(c, df[c], "2025-07-01", "2025-10-01", folder)


if __name__ == "__main__":
    main()
