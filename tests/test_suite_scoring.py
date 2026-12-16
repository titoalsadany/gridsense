import numpy as np
import pytest

from gridsense.suite.scoring import crps_from_quantiles, events, mean_margin, pinball, success_rate, verdict

TRUTH = np.arange(1.0, 11.0)
BOUND = np.array([2, 2, 2, 5, 5, 5, 8, 8, 8, 11], dtype=float)


def test_success_and_margin_hand_example():
    assert success_rate(TRUTH, BOUND, "upper") == pytest.approx(0.7)
    assert mean_margin(TRUTH, BOUND, "upper") == pytest.approx(0.4)
    # mirrored: negate both, the bound is now a lower bound
    assert success_rate(-TRUTH, -BOUND, "lower") == pytest.approx(0.7)
    assert mean_margin(-TRUTH, -BOUND, "lower") == pytest.approx(0.4)


def test_success_ties_count_as_covered():
    assert success_rate(np.array([1.0]), np.array([1.0]), "upper") == 1.0
    assert success_rate(np.array([1.0]), np.array([1.0]), "lower") == 1.0


def test_pinball_hand_value():
    truth = np.array([0.0, 4.0])
    bound = np.array([1.0, 1.0])
    # upper, level 0.9: step 0 over-forecast (t-b=-1) -> 0.1; step 1 under (t-b=3) -> 0.9*3=2.7
    assert pinball(truth, bound, 0.9, "upper") == pytest.approx((0.1 + 2.7) / 2)
    # lower, level 0.9 -> quantile 0.1: step 0 (t-b=-1) -> 0.9; step 1 (3) -> 0.3
    assert pinball(truth, bound, 0.9, "lower") == pytest.approx((0.9 + 0.3) / 2)


def test_crps_is_twice_mean_pinball():
    truth = np.array([0.0, 4.0])
    q = {0.25: np.array([1.0, 1.0]), 0.75: np.array([2.0, 2.0])}
    expected = 2 * (pinball(truth, q[0.25], 0.25, "upper") + pinball(truth, q[0.75], 0.75, "upper")) / 2
    assert crps_from_quantiles(truth, q) == pytest.approx(expected)


def test_events_zero_events_is_na():
    out = events(np.zeros(6), np.ones(6) * 2, 1.0, "upper", 1, 15)
    assert out == {"events": 0, "events_warned": 0, "recall": "n/a (0 events)", "precision": 0.0,
                   "events_early": 0, "events_late": 0, "events_missed": 0, "events_onset_unknown": 0, "median_lead_min": "n/a (0 early)",
                   "false_alarms": 1, "false_alarms_per_30d": 1 * 2880 / 6}
    assert events(np.zeros(3), np.zeros(3), 1.0, "upper", 1, 15)["precision"] == "n/a (0 warnings)"


def test_events_step_level_like_v01():
    truth = np.array([0, 2, 2, 0, 0, 2, 0, 0, 0, 0], dtype=float)  # events [1,3) and [5,6)
    bound = np.array([0, 0, 2, 0, 0, 0, 0, 2, 2, 0], dtype=float)  # warning steps 2, 7, 8
    out = events(truth, bound, 1.0, "upper", 1, 15)
    assert out["events"] == 2 and out["events_warned"] == 1
    assert out["recall"] == pytest.approx(1 / 3)
    assert out["precision"] == pytest.approx(1 / 3)


def test_events_recall_is_per_step_not_per_event():
    out = events(np.array([2, 2, 2, 0.0]), np.array([2, 0, 0, 0.0]), 1.0, "upper", 1, 15)
    assert out["recall"] == pytest.approx(1 / 3)
    assert out["events"] == 1 and out["events_warned"] == 1


def test_events_lower_direction():
    truth = np.array([1.0, 0.8, 0.8, 1.0])
    bound = np.array([1.0, 0.85, 1.0, 1.0])
    out = events(truth, bound, 0.90, "lower", 1, 15)
    assert out["events"] == 1 and out["events_warned"] == 1
    assert out["recall"] == pytest.approx(0.5) and out["precision"] == 1.0


def test_events_rejects_bad_direction():
    with pytest.raises(ValueError):
        events(np.zeros(2), np.zeros(2), 1.0, "up", 1, 15)


def test_events_split_early_late_missed_and_false_alarms():
    # h = 3 steps of 60 min; element s of the bound was issued at s - 3
    truth = np.zeros(20)
    truth[[4, 5, 6]] = 2   # event [4,7): first flag at 5 -> issued at 2, lead 2 steps = 120 min (early)
    truth[[10, 11, 12, 13]] = 2   # event [10,14): first flag at 13 -> issued at 10 = onset (late)
    truth[16] = 2   # event [16,17): never flagged (missed)
    bound = np.zeros(20)
    bound[[5, 6, 13, 18, 19]] = 2   # run [18,20) touches no event: one false alarm
    out = events(truth, bound, 1.0, "upper", 3, 60)
    assert out["events"] == 3 and out["events_warned"] == 2
    assert (out["events_early"], out["events_late"], out["events_missed"]) == (1, 1, 1)
    assert out["median_lead_min"] == 120.0
    assert out["false_alarms"] == 1
    assert out["false_alarms_per_30d"] == pytest.approx(1 * 720 / 20)   # 20 steps of 60 min, 720 h per 30 d


def test_events_nan_separated_series_do_not_join():
    nan = np.nan
    # series A ends in an event and a flag, series B starts with both; NaN between them
    truth = np.array([0, 0, 2, nan, 2, 0, 0, 0])
    bound = np.array([0, 2, 0, nan, 0, 0, 2, 2])
    out = events(truth, bound, 1.0, "upper", 1, 15)
    assert out["events"] == 2   # [2,3) and [4,5), not one run across the NaN
    # A: flag at 1 is aimed before onset 2 -> a false alarm (near-miss), event [2,3) missed; B: [4,5) follows the
    # NaN, so its onset is unseen (onset unknown, not missed)
    assert (out["events_early"], out["events_late"], out["events_missed"]) == (0, 0, 1)
    assert out["events_onset_unknown"] == 1
    assert out["false_alarms"] == 2   # runs [1,2) and [6,8)
    assert out["false_alarms_per_30d"] == pytest.approx(2 * 2880 / 7)   # 7 non-NaN steps of 15 min
    flags = np.array([0, 0, 2, nan, 2, 0, 0, 0])
    assert events(np.zeros(8), flags, 1.0, "upper", 1, 15)["false_alarms"] == 2   # [2,3) and [4,5) stay apart


def test_events_lower_direction_split():
    truth = np.array([1.0, 1.0, 0.8, 0.8, 1.0])
    bound = np.array([1.0, 1.0, 1.0, 0.85, 1.0])   # flag at 3, issued at 3 - 2 = 1 < onset 2
    out = events(truth, bound, 0.90, "lower", 2, 15)
    assert (out["events_early"], out["events_late"], out["events_missed"]) == (1, 0, 0)
    assert out["median_lead_min"] == 15.0 and out["false_alarms"] == 0


def _row(model, success, margin, level="matched", window="w", wins=0):
    return dict(model=model, target="t", horizon_min=15, interval_min=15, window=window, level=level,
                success=success, margin=margin, feeder_wins=wins)


def test_verdict_candidate_wins():
    out = verdict([_row("pwcf", 0.95, 2.0, level=0.98), _row("gbm", 0.96, 1.5)])
    v = out["t|15|15|w"]
    assert v["winners"] == ["gbm"]
    assert v["statement"] == "gbm beats pwcf"
    assert v["reference_success"] == 0.95 and v["reference_margin"] == 2.0
    assert set(v) == {"reference_success", "reference_margin", "winners", "statement"}


def test_verdict_wider_but_safer_does_not_win():
    out = verdict([_row("pwcf", 0.98, 2.0), _row("gbm", 0.99, 3.0)])
    v = out["t|15|15|w"]
    assert v["winners"] == []
    assert v["statement"] == "no model beats pwcf"


def test_verdict_tie_in_success_needs_smaller_margin():
    out = verdict([_row("pwcf", 0.98, 2.0), _row("a", 0.98, 1.0), _row("b", 0.98, 2.0)])
    assert out["t|15|15|w"]["winners"] == ["a"]
    assert out["t|15|15|w"]["statement"] == "a beats pwcf"


def test_verdict_several_winners_beat():
    out = verdict([_row("pwcf", 0.98, 2.0), _row("b", 0.99, 1.0), _row("a", 0.98, 1.5)])
    assert out["t|15|15|w"]["statement"] == "a, b beat pwcf"


def test_verdict_ignores_fixed_level_rows():
    out = verdict([_row("pwcf", 0.98, 2.0), _row("gbm", 0.99, 1.0, level=0.95)])
    assert out["t|15|15|w"]["winners"] == []


def test_verdict_two_pwcf_rows_raises():
    with pytest.raises(ValueError, match=r"t\|15\|15\|w"):
        verdict([_row("pwcf", 0.9, 1.0), _row("pwcf", 0.8, 1.0)])


def test_verdict_group_without_pwcf_is_kept():
    out = verdict([_row("gbm", 0.99, 1.0)])
    assert out["t|15|15|w"]["statement"] == "no PWCF reference"
    assert out["t|15|15|w"]["reference_success"] is None and out["t|15|15|w"]["reference_margin"] is None
    assert out["t|15|15|w"]["winners"] == []


def test_events_cut_by_a_gap_or_series_start_have_unknown_onset():
    # h = 2. Event [0,3) starts the series and event [6,9) follows a NaN step: their true onset is unseen, so a
    # flag aimed inside them must not count as early (it would claim a lead the data cannot show).
    truth = np.zeros(12)
    truth[[0, 1, 2, 6, 7, 8]] = 2
    truth[5] = np.nan
    bound = np.zeros(12)
    bound[[1, 7]] = 2   # issued at -1 and 5: both look "before onset" if the cut start were the onset
    out = events(truth, bound, 1.0, "upper", 2, 15)
    assert out["events"] == 2
    assert out["events_onset_unknown"] == 2
    assert (out["events_early"], out["events_late"], out["events_missed"]) == (0, 0, 0)
    assert out["median_lead_min"] == "n/a (0 early)"


def test_peak_events_false_alarms_per_week():
    """A false alarm is a run of forecast-above-limit steps touching no step whose truth is above the limit (the
    initial run definition), counted per 7 days of scored steps; the limit is stored with the scores."""
    from gridsense.suite.scoring import peak_events
    n = 7 * 96                                   # one week of 15-min steps, all scored
    truth = np.zeros(n)
    fc = np.zeros(n)
    truth[100:104] = 5.0                         # one event
    fc[98:102] = 5.0                             # a warning run touching the event: not a false alarm
    fc[200:203] = 5.0                            # two runs touching no event step: two false alarms
    fc[300] = 5.0
    ev = peak_events(truth, fc, 1.0, 1, 15)
    assert ev["limit_kw"] == 1.0
    assert ev["events"] == 1 and ev["false_alarms"] == 2
    assert ev["false_alarms_per_week"] == pytest.approx(2.0)
    truth[400:] = np.nan                         # half the week unscored: the rate is per scored week
    ev = peak_events(truth, fc, 1.0, 1, 15)
    assert ev["false_alarms_per_week"] == pytest.approx(2.0 * n / 400)


def test_peak_events_split_one_early_one_late_one_missed():
    """Brief C item 2: the transformer peak rows carry early / late / missed / onset unknown as numbers (the
    `warning_split` keys), never None. Upper limit 1, horizon 2 steps of 15 min; the flag at s was issued at s - 2."""
    truth = np.zeros(30)
    bound = np.zeros(30)
    truth[5:7] = 2      # event A [5, 7): flagged at 6, issued at 4 < 5 -> early, lead 15 min
    bound[6] = 2
    truth[12:16] = 2    # event B [12, 16): flagged at 15, issued at 13 >= 12 -> late
    bound[15] = 2
    truth[22:24] = 2    # event C [22, 24): never flagged -> missed
    from gridsense.suite.scoring import peak_events
    out = peak_events(truth, bound, 1.0, 2, 15)
    assert out["events"] == 3
    assert (out["events_early"], out["events_late"], out["events_missed"], out["events_onset_unknown"]) == (1, 1, 1, 0)
    assert out["median_lead_min"] == 15.0 and out["false_alarms"] == 0
    assert out["false_alarms_per_week"] == 0.0 and out["limit_kw"] == 1.0
