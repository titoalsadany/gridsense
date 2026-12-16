import numpy as np

import pytest

from gridsense.suite.pwcf import day_types, pwcf, slot_extreme_28d


def _periodic(days=40, spd=4):
    return np.concatenate([d * np.arange(1, spd + 1, dtype=float) for d in range(days)])


def test_slot_extreme_periodic_matches_hand_max():
    y = _periodic()
    b = slot_extreme_28d(y, horizon_steps=1, steps_per_day=4, direction="upper", days=28)
    t = 35 * 4 + 3  # last step of day 35, target = slot 0 of day 36
    assert b[t] == 35.0  # max of slot 0 (value d) over days 8..35


def test_slot_extreme_lower_direction_takes_min():
    y = _periodic()
    b = slot_extreme_28d(y, horizon_steps=1, steps_per_day=4, direction="lower", days=28)
    assert b[35 * 4 + 3] == 8.0


def test_slot_extreme_day_type_ignores_other_type():
    spd, n_days = 4, 80
    dt = day_types(n_days * spd, spd)
    y = np.where(dt == 1, 100.0, 1.0)
    b = slot_extreme_28d(y, 1, spd, "upper", days=5, day_type=dt)
    targets = np.arange(len(y)) + 1
    ok = targets < len(y)
    weekday_target = ok & (dt[np.minimum(targets, len(y) - 1)] == 0)
    vals = b[weekday_target]
    vals = vals[~np.isnan(vals)]
    assert vals.size > 0 and np.all(vals == 1.0)
    weekend_target = ok & (dt[np.minimum(targets, len(y) - 1)] == 1)
    vals = b[weekend_target]
    vals = vals[~np.isnan(vals)]
    assert vals.size > 0 and np.all(vals == 100.0)


def test_slot_extreme_horizon_of_one_day_or_more_uses_only_past_days():
    """h = steps_per_day: the target slot's newest occurrence at or before t is the previous day's (k0 = 1)."""
    y = _periodic()                       # day d, slot j has value d * (j + 1), spd = 4
    t = 35 * 4 + 1                        # slot 1 of day 35
    up = slot_extreme_28d(y, horizon_steps=4, steps_per_day=4, direction="upper", days=28)
    low = slot_extreme_28d(y, horizon_steps=4, steps_per_day=4, direction="lower", days=28)
    assert up[t] == 70.0                  # target slot 1 of day 36: max of 2 * d over days 8..35, never day 36
    assert low[t] == 16.0                 # min of 2 * d over days 8..35
    b = slot_extreme_28d(y, horizon_steps=6, steps_per_day=4, direction="upper", days=28)
    assert b[t] == 136.0                  # target slot 3 of day 36; day 35 slot 3 lies after t: days 7..34, 4 * 34


def test_slot_extreme_hourly_one_day_horizon():
    y = _periodic(spd=24)
    t = 35 * 24 + 5
    b = slot_extreme_28d(y, horizon_steps=24, steps_per_day=24, direction="upper", days=28)
    assert b[t] == 210.0                  # target slot 5 of day 36: max of 6 * d over days 8..35


def test_slot_extreme_uses_no_future_values():
    spd, n = 96, 96 * 120                 # 120 days: enough weekend/holiday days for the day-type bound
    rng = np.random.default_rng(0)
    y = rng.normal(size=n)
    dt = day_types(n, spd)
    for h in (1, 4, 96):
        full = slot_extreme_28d(y, h, spd, "upper", days=28, day_type=dt)
        plain = slot_extreme_28d(y, h, spd, "upper", days=28)
        weekend = np.flatnonzero((dt[np.arange(n - h) + h] == 1) & np.isfinite(full[:n - h]))
        assert weekend.size > 0           # weekend targets have a day-type bound, so they are checked too
        picks = np.concatenate([rng.integers(28 * spd, n - h, size=50), rng.choice(weekend, size=20)])
        for t in picks:
            y2 = y.copy()
            y2[t + 1:] = rng.normal(size=n - t - 1)
            for ref, kw in ((full, {"day_type": dt}), (plain, {})):
                got = slot_extreme_28d(y2, h, spd, "upper", days=28, **kw)
                assert got[t] == ref[t] or (np.isnan(got[t]) and np.isnan(ref[t]))


def test_slot_extreme_nan_before_28_days():
    y = _periodic(days=40)
    b = slot_extreme_28d(y, 1, 4, "upper", days=28)
    # target slot 0 of day D needs occurrences on days D-28..D-1, so D >= 28
    assert np.isnan(b[27 * 4 + 2])  # target slot 3 of day 27: only 27 earlier days
    assert not np.isnan(b[27 * 4 + 3])  # target slot 0 of day 28: days 0..27
    assert np.isnan(b[:27 * 4 + 3]).all()


def test_day_types_weekend_and_holiday():
    spd = 2
    dt = day_types(10 * spd, spd)
    # 1 Jan 2016 Friday holiday; Sat 2, Sun 3 weekend; Mon 4..Fri 8 weekdays
    assert list(dt[::spd]) == [1, 1, 1, 0, 0, 0, 0, 0, 1, 1]


# --- the published PWCF rule (thesis 2025, §4.2.1, Eqs. 4.1-4.17; spec §7.1) ---

def _direct(y, h, spd, direction, days):
    """The rule written out step by step for one t at a time (slow; the reference for the vectorised pwcf)."""
    y = np.asarray(y, dtype=float)
    out = np.full(len(y), np.nan)
    for t in range(days * spd - 1, len(y) - h):
        idx = np.arange(t - days * spd + 1, t + 1)
        per_slot = [y[idx[idx % spd == j]] for j in range(spd)]
        v_base = np.array([v.mean() for v in per_slot])
        v_ext = np.array([v.max() if direction == "upper" else v.min() for v in per_slot])
        v_bar = np.array([sum(v_base[(j + o) % spd] for o in range(-2, 3)) / 5 for j in range(spd)])
        border = v_bar[(t + h) % spd] + v_ext.mean() - v_base.mean()
        lt = y[t - 5:t + 1].mean() - np.mean([v_bar[i % spd] for i in range(t - 5, t + 1)])
        st = y[t - 1:t + 1].mean() - np.mean([v_bar[i % spd] for i in range(t - 1, t + 1)])
        terms = [border, border + (lt + st) / 2, border + lt, y[t], y[t - 1]]
        out[t] = max(terms) if direction == "upper" else min(terms)
    return out


Y_HAND = np.array([4, 5, 2, 1, 4, 6, 4, 7, 3, 6, 7, 9], dtype=float)   # steps_per_day 4, days 2


def test_pwcf_hand_computed_y_t_wins():
    """t = 7, target s = 8 (slot 0). Window y[0..7]: slot 0 {4, 4}, slot 1 {5, 6}, slot 2 {2, 4}, slot 3 {1, 7}.

    v_base = [4, 5.5, 3, 4] (mean 4.125); v_max = [4, 6, 4, 7] (mean 5.25); v_min = [4, 5, 2, 1] (mean 3).
    shift_u = 5.25 - 4.125 = 1.125; shift_l = 3 - 4.125 = -1.125.
    v_bar[j] = (v_base[j-2] + ... + v_base[j+2]) / 5, wrapping (with 4 slots, slot j+2 = j-2 counts twice):
    v_bar = [(16.5 + 3) / 5, (16.5 + 4) / 5, (16.5 + 4) / 5, (16.5 + 5.5) / 5] = [3.9, 4.1, 4.1, 4.4].
    u_border = 3.9 + 1.125 = 5.025; l_border = 3.9 - 1.125 = 2.775.
    lt_adj = mean(y[2..7] = 2, 1, 4, 6, 4, 7) - mean(v_bar at slots 2, 3, 0, 1, 2, 3) = 4 - 25 / 6 = -1 / 6.
    st_adj = mean(y[6..7] = 4, 7) - mean(v_bar at slots 2, 3) = 5.5 - 4.25 = 1.25.
    upper = max(5.025, 5.025 + 0.541667, 5.025 - 0.166667, y[7] = 7, y[6] = 4) = 7 (y[t] wins).
    lower = min(2.775, 2.775 + 0.541667, 2.775 - 0.166667, 7, 4) = 2.608333 (l_border + lt_adj wins).
    """
    assert pwcf(Y_HAND, 1, 4, "upper", days=2)[7] == pytest.approx(7.0, abs=1e-12)
    assert pwcf(Y_HAND, 1, 4, "lower", days=2)[7] == pytest.approx(2.775 - 1 / 6, abs=1e-12)


def test_pwcf_hand_computed_border_wins():
    """t = 10, target s = 11 (slot 3). Window y[3..10]: slot 3 {1, 7}, slot 0 {4, 3}, slot 1 {6, 6}, slot 2 {4, 7}.

    v_base = [3.5, 6, 5.5, 4] (sum 19, mean 4.75); v_max = [4, 6, 7, 7] (mean 6); v_min = [3, 6, 4, 1] (mean 3.5).
    shift_u = 6 - 4.75 = 1.25; shift_l = 3.5 - 4.75 = -1.25.
    v_bar = [(19 + 5.5) / 5, (19 + 4) / 5, (19 + 3.5) / 5, (19 + 6) / 5] = [4.9, 4.6, 4.5, 5.0].
    u_border = 5.0 + 1.25 = 6.25; l_border = 5.0 - 1.25 = 3.75.
    lt_adj = mean(y[5..10] = 6, 4, 7, 3, 6, 7) - mean(v_bar at slots 1, 2, 3, 0, 1, 2) = 5.5 - 28.1 / 6 = 4.9 / 6.
    st_adj = mean(y[9..10] = 6, 7) - mean(v_bar at slots 1, 2) = 6.5 - 4.55 = 1.95.
    (lt_adj + st_adj) / 2 = (0.816667 + 1.95) / 2 = 1.383333.
    upper = max(6.25, 6.25 + 1.383333, 6.25 + 0.816667, y[10] = 7, y[9] = 6) = 7.633333 (the mean-adjusted border).
    lower = min(3.75, 3.75 + 1.383333, 3.75 + 0.816667, 7, 6) = 3.75 (l_border).
    """
    assert pwcf(Y_HAND, 1, 4, "upper", days=2)[10] == pytest.approx(6.25 + (4.9 / 6 + 1.95) / 2, abs=1e-12)
    assert pwcf(Y_HAND, 1, 4, "lower", days=2)[10] == pytest.approx(3.75, abs=1e-12)


@pytest.mark.parametrize("spd, days, h", [(4, 2, 1), (4, 3, 2), (4, 3, 5), (24, 3, 1), (24, 3, 24), (24, 2, 7)])
@pytest.mark.parametrize("direction", ["upper", "lower"])
def test_pwcf_matches_the_rule_written_step_by_step(spd, days, h, direction):
    y = np.random.default_rng(spd * 100 + days * 10 + h).normal(size=spd * (days + 4) + 3)
    np.testing.assert_allclose(pwcf(y, h, spd, direction, days), _direct(y, h, spd, direction, days),
                               rtol=0, atol=1e-12)


def test_pwcf_constant_series_is_the_constant():
    c = 0.987
    y = np.full(96 * 31, c)
    for direction in ("upper", "lower"):
        for h in (1, 4, 96):
            b = pwcf(y, h, 96, direction)
            ok = np.isfinite(b)
            assert ok.sum() == len(y) - h - (28 * 96 - 1)
            np.testing.assert_allclose(b[ok], c, rtol=0, atol=1e-12)


def test_pwcf_uses_no_future_values():
    spd, n = 96, 96 * 40
    rng = np.random.default_rng(0)
    y = rng.normal(size=n)
    for h in (1, 4, 96):
        ref = pwcf(y, h, spd, "upper", days=28)
        for t in np.concatenate([[28 * spd - 1, n - h - 1], rng.integers(28 * spd, n - h, size=20)]):
            y2 = y.copy()
            y2[t + 1:] = rng.normal(size=n - t - 1) * 10
            got = pwcf(y2, h, spd, "upper", days=28)
            assert np.isfinite(ref[t]) and got[t] == ref[t]


def test_pwcf_nan_before_first_window_beyond_series_and_on_missing_values():
    y = np.random.default_rng(1).normal(size=4 * 6)   # spd 4, days 2: first full window ends at t = 7
    b = pwcf(y, 3, 4, "upper", days=2)
    assert np.isnan(b[:7]).all() and np.isfinite(b[7:len(y) - 3]).all()
    assert np.isnan(b[len(y) - 3:]).all()             # target s = t + 3 lies beyond the series
    y[12] = np.nan
    b = pwcf(y, 1, 4, "upper", days=2)
    assert np.isnan(b[12:20]).all()                   # every window y[t-7 .. t] containing step 12
    assert np.isfinite(b[[7, 11, 20, 21, 22]]).all()


@pytest.mark.parametrize("kw, match", [({"direction": "up"}, "direction"), ({"horizon_steps": 0}, "horizon_steps")])
def test_pwcf_rejects_bad_arguments(kw, match):
    args = dict(y=np.zeros(200), horizon_steps=1, steps_per_day=4, direction="upper", days=2) | kw
    with pytest.raises(ValueError, match=match):
        pwcf(**args)
