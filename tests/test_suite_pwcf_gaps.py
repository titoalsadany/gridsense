"""pwcf gap rule (spec 2026-12-14-district Models): a NaN value in the 28-day window is skipped; a slot with fewer than
`min_days` valid days gives no forecast (NaN, never filled). Without `min_days` the rule is her exact one."""
import numpy as np

from gridsense.suite.pwcf import pwcf, slot_extreme_28d


def _direct_gaps(y, h, spd, direction, days, min_days):
    """The rule step by step with NaN skipped per slot (slow reference)."""
    out = np.full(len(y), np.nan)
    for t in range(days * spd - 1, len(y) - h):
        idx = np.arange(t - days * spd + 1, t + 1)
        per_slot = [y[idx[idx % spd == j]] for j in range(spd)]
        per_slot = [v[~np.isnan(v)] for v in per_slot]
        if min(len(v) for v in per_slot) < min_days or np.isnan(y[t - 5:t + 1]).any():
            continue
        v_base = np.array([v.mean() for v in per_slot])
        v_ext = np.array([v.max() if direction == "upper" else v.min() for v in per_slot])
        v_bar = np.array([sum(v_base[(j + o) % spd] for o in range(-2, 3)) / 5 for j in range(spd)])
        border = v_bar[(t + h) % spd] + v_ext.mean() - v_base.mean()
        lt = y[t - 5:t + 1].mean() - np.mean([v_bar[i % spd] for i in range(t - 5, t + 1)])
        st = y[t - 1:t + 1].mean() - np.mean([v_bar[i % spd] for i in range(t - 1, t + 1)])
        terms = [border, border + (lt + st) / 2, border + lt, y[t], y[t - 1]]
        out[t] = max(terms) if direction == "upper" else min(terms)
    return out


def test_pwcf_skips_nan_days_and_needs_min_valid_days():
    spd, days = 4, 28
    y = np.random.default_rng(3).normal(size=spd * 40)
    y[spd * 5:spd * 19] = np.nan                    # 14 NaN days: days 5..18
    for direction in ("upper", "lower"):
        got = pwcf(y, 1, spd, direction, days, min_days=14)
        ref = _direct_gaps(y, 1, spd, direction, days, 14)
        np.testing.assert_allclose(got, ref, rtol=0, atol=1e-12)
        assert np.isfinite(got[spd * 28 - 1])          # window days 0..27: 14 valid days, enough
    y2 = y.copy()
    y2[spd * 19:spd * 20] = np.nan                     # 15 NaN days: only 13 valid of 28
    assert np.isnan(pwcf(y2, 1, spd, "upper", days, min_days=14)[spd * 28 - 1 + spd])   # window days 1..28
    assert np.isnan(pwcf(y, 1, spd, "upper", days)[spd * 28 - 1])                     # strict rule: NaN


def test_pwcf_gap_rule_leaves_gap_free_data_unchanged():
    y = np.random.default_rng(4).normal(size=96 * 35)
    for h in (1, 4, 96):
        for direction in ("upper", "lower"):
            a = pwcf(y, h, 96, direction, 28)
            b = pwcf(y, h, 96, direction, 28, min_days=14)
            assert np.array_equal(a, b, equal_nan=True)


def test_slot_extreme_skips_nan_days_and_needs_min_valid_days():
    spd, days = 4, 28
    y = np.arange(spd * 40, dtype=float)
    y[spd * 30:spd * 31] = np.nan
    got = slot_extreme_28d(y, 1, spd, "upper", days, min_days=14)
    t = spd * 33                                    # target t + 1, slot 1 of day 33; window days 6..33 skip day 30
    assert got[t] == y[t + 1 - spd]                 # newest occurrence (day 32) is the max of the window
    assert np.isnan(slot_extreme_28d(y, 1, spd, "upper", days)[t])
    y[: spd * 20] = np.nan                          # days 0..19 and 30 missing
    b = slot_extreme_28d(y, 1, spd, "upper", days, min_days=14)
    assert np.isnan(b[spd * 34])                    # target day 34: window days 6..33 hold 13 valid days
    assert np.isfinite(b[spd * 35])                 # target day 35: window days 7..34 hold 14 valid days
