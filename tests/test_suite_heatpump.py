"""Heat-pump comparison (spec 2026-12-14-district-wpuq-forecasting.md, Finding 2): paired over homes."""
import pytest

from gridsense.suite import heatpump


def _rows(skill_total, skill_household, level=0.98, model="gbm_conformal"):
    """Bound rows of both home targets with per-series pinball; persistence pinball 1 so skill = 1 - pinball."""
    rows = []
    for target, skills in (("home_total", skill_total), ("home_household", skill_household)):
        per = []
        for k, s in enumerate(skills):
            for part in ("all", "winter", "rest"):
                per.append({"series": f"SFH{k + 3}", "part": part, "n_steps": 10, "pinball": 1.0 - s,
                            "persistence_pinball": 1.0, "skill": s, "margin": 2.0 + s, "train_mean": 2.0,
                            "relative_margin": (2.0 + s) / 2.0})
        rows.append({"target": target, "horizon_min": 15, "interval_min": 15, "window": "main", "model": model,
                     "level": level, "per_series": per})
    return rows


def test_paired_wilcoxon_has_the_known_sign():
    total = [0.1 * k for k in range(10)]
    household = [s + 0.2 + 0.01 * k for k, s in enumerate(total)]   # household always more skilful
    out = heatpump.compare(_rows(total, household))
    (r,) = [c for c in out if c["metric"] == "skill" and c["part"] == "all"]
    assert r["n_homes"] == 10
    assert r["median_difference"] < 0                                 # total minus household
    assert r["p_value"] == pytest.approx(2 / 2 ** 10)                 # exact two-sided p, all 10 signs negative
    assert {c["model"] for c in out} == {"gbm_conformal"}


def test_homes_without_a_value_are_not_counted():
    rows = _rows([0.1, 0.2, 0.3], [0.4, 0.5, 0.6])
    for r in rows:
        if r["target"] == "home_total":
            for e in r["per_series"]:
                if e["series"] == "SFH3" and e["part"] == "winter":
                    e.update(n_steps=0, pinball=None, skill=None, margin=None)
    out = {(c["metric"], c["part"]): c for c in heatpump.compare(rows)}
    assert out["skill", "winter"]["n_homes"] == 2 and out["skill", "all"]["n_homes"] == 3


def test_margin_is_compared_at_matched_only_and_equal_pairs_give_no_p():
    rows = _rows([0.1, 0.2], [0.1, 0.2], level="matched")
    out = heatpump.compare(rows)
    margin = [c for c in out if c["metric"] in ("margin", "relative_margin")]
    assert margin and all(c["level"] == "matched" for c in margin)
    assert {c["metric"] for c in margin} == {"margin", "relative_margin"}
    assert all(c["p_value"] == heatpump.NA_ZERO for c in out)
    assert not [c for c in heatpump.compare(_rows([0.1], [0.2])) if c["metric"] == "margin"]


def test_n_effective_counts_the_non_zero_differences():
    """scipy's wilcoxon drops zero differences: the comparison reports how many pairs it used next to n_homes."""
    out = {(c["metric"], c["part"]): c for c in heatpump.compare(_rows([0.1, 0.2, 0.3], [0.1, 0.5, 0.6]))}
    assert out["skill", "all"]["n_homes"] == 3 and out["skill", "all"]["n_effective"] == 2
    assert out["skill", "all"]["n_steps"] == 30                       # steps of the compared homes, summed
