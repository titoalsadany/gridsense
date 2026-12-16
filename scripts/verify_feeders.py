"""Independent score-table audit and paired feeder comparisons."""

from pathlib import Path
import numpy as np
import pandas as pd

out = Path("results/feeders")
scores = pd.read_csv(out / "scores.csv")
audit = pd.read_csv(out / "audit.csv")
assert set(audit.site) == set(range(2, 22)) and audit.sha256.nunique() == 20
assert audit.rows.sum() == len(scores)
assert scores.coverage.between(0, 1).all() and scores.loss_kw.ge(0).all()
assert scores.groupby(["site", "start"]).size().eq(15).all()
assert scores.groupby(["site", "start"]).scale_kw.nunique().eq(1).all()
assert scores.groupby(["site", "start"]).test.nunique().eq(1).all()
scores["scaled"] = 100 * scores.loss_kw / scores.scale_kw
table = scores.pivot(
    index=["site", "start"], columns=["days", "model"], values="scaled"
)
summary = pd.read_csv(out / "summary.csv")
for r in summary.itertuples():
    np.testing.assert_allclose(r.loss, table[r.days, r.model].mean())
    np.testing.assert_allclose(
        r.vs365pct, 100 * (r.loss / table[365, "tree"].mean() - 1)
    )
rows = []
for d in [45, 90, 180, 365]:
    for season in ["both", *sorted(scores.start.unique())]:
        t = (
            table
            if season == "both"
            else table.loc[table.index.get_level_values(1) == season]
        )
        diff = (t[d, "hybrid"] - t[d, "tree"]).groupby(level=0).mean().values
        low, high = np.quantile(
            np.random.default_rng(42).choice(diff, (5000, len(diff))).mean(1),
            [0.025, 0.975],
        )
        rows.append(
            dict(
                days=d,
                season=season,
                sites=len(diff),
                hybrid_wins=int((diff < 0).sum()),
                difference=diff.mean(),
                low=low,
                high=high,
            )
        )
pd.DataFrame(rows).to_csv(out / "paired.csv", index=False)
print(len(scores), len(table), table[365, "tree"].count())
