"""Join separate STREAM asset and measurement tables. Conditional unit sensitivity."""

import hashlib
from pathlib import Path
import pandas as pd
import numpy as np
from gridsense import recipe


def ratios(p, q, r):
    if (
        not p.index.equals(q.index)
        or not p.columns.equals(q.columns)
        or not p.index.is_unique
    ):
        raise ValueError("P and Q are not aligned")
    if not r.index.is_unique or not p.columns.isin(r.index).all() or not (r > 0).all():
        raise ValueError("Invalid equipment mapping")
    if not np.isfinite(p).all().all() or not np.isfinite(q).all().all():
        raise ValueError("Incomplete measurements")
    return np.hypot(p, q).div(r.reindex(p.columns) * 1000, axis=1) * 100


def main():
    root = recipe.data_root() / "hybrid"
    for k, h in [
        ("ratings", "1742e40ca58121aa637eead4d75e474d"),
        ("reactive", "7b8a9a608b0489c6227ced8cceb08a59"),
        ("stream", "6a7fce6170230bcc73b69ba745509dad"),
    ]:
        if hashlib.md5((root / (k + ".csv")).read_bytes()).hexdigest() != h:
            raise ValueError(k)
    p, q = [
        pd.read_csv(root / (k + ".csv"), index_col="timestamp")
        for k in ("stream", "reactive")
    ]
    r = pd.read_csv(root / "ratings.csv", index_col="anon_id").sn_mva
    a = ratios(p, q, r)
    print("No measurement columns for", sorted(set(r.index) - set(p.columns)))
    rows = []
    for site in a:
        s = pd.Series(a[site].values, index=pd.to_datetime(a.index, utc=True))
        t = pd.read_parquet(root / (site + ".parquet"))
        target = s.loc[t.target].values
        assert np.isfinite(target).all()
        high = target > 100
        cutoff = r[site] * 1000
        # Imported active power alone cannot capture reverse flow or reactive demand.
        warned = t.hybrid.to_numpy() > cutoff
        rows.append(
            dict(
                site=site,
                rating_mva=r[site],
                observations=len(s),
                conditional_peak_pct=s.max(),
                above_rating=int((s > 100).sum()),
                test_above=int(high.sum()),
                test_warned=int((high & warned).sum()),
                test_unmatched=int((~high & warned).sum()),
            )
        )
    df = pd.DataFrame(rows)
    df.to_csv("results/hybrid/rating_sensitivity.csv", index=False)
    print(df.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
