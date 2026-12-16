"""Early-warning split shared by v0.1 `forecast.event_scores` and benchmarks `scoring.events`."""
import numpy as np
import pytest

from gridsense.forecast import event_scores, warning_split


def _old_event_scores(truth, predicted, threshold, horizon) -> dict:
    """The v0.1 rule written out independently: per-step precision/recall, runs of steps above the threshold."""
    actual, warn = truth > threshold, predicted > threshold
    tp, fp, fn = int((actual & warn).sum()), int((~actual & warn).sum()), int((actual & ~warn).sum())
    runs, start = [], None
    for i, x in enumerate(list(actual) + [False]):
        if x and start is None:
            start = i
        elif not x and start is not None:
            runs.append((start, i))
            start = None
    leads = [(horizon - int(np.flatnonzero(warn[a:b])[0])) * 15 for a, b in runs if warn[a:b].any()]
    return {"threshold": threshold, "steps_above": int(actual.sum()),
            "precision": tp / (tp + fp) if tp + fp else None, "recall": tp / (tp + fn) if tp + fn else None,
            "events": len(runs), "events_warned": sum(1 for a, b in runs if warn[a:b].any()),
            "median_lead_minutes": float(np.median(leads)) if leads else None}


def test_warning_split_early_with_lead_two_steps():
    actual = np.zeros(10, bool)
    actual[5:8] = True
    warn = np.zeros(10, bool)
    warn[6] = True   # issued at 6 - 3 = 3, onset 5: lead 2 steps
    out = warning_split(actual, warn, 3, 15)
    assert (out["events_early"], out["events_late"], out["events_missed"]) == (1, 0, 0)
    assert out["median_lead_min"] == 30.0
    assert out["false_alarms"] == 0 and out["false_alarms_per_30d"] == 0.0


def test_warning_split_flag_issued_at_onset_is_late():
    actual = np.zeros(10, bool)
    actual[2:8] = True
    warn = np.zeros(10, bool)
    warn[5] = True   # issued at 5 - 3 = 2 = onset: not before it
    out = warning_split(actual, warn, 3, 15)
    assert (out["events_early"], out["events_late"], out["events_missed"]) == (0, 1, 0)
    assert out["median_lead_min"] == "n/a (0 early)"


def test_warning_split_missed_and_false_alarm():
    actual = np.zeros(12, bool)
    actual[3:5] = True
    warn = np.zeros(12, bool)
    warn[[2, 8, 9, 11]] = True   # 2 is aimed before onset and touches no event step: a false alarm, not a warning
    out = warning_split(actual, warn, 1, 15)
    assert (out["events_early"], out["events_late"], out["events_missed"]) == (0, 0, 1)
    assert out["false_alarms"] == 3   # runs [2,3), [8,10), [11,12)
    assert out["false_alarms_per_30d"] == pytest.approx(3 * 2880 / 12)


def test_warning_split_uses_given_scored_step_count():
    out = warning_split(np.zeros(4, bool), np.array([1, 0, 0, 0], bool), 1, 60, n_scored=2)
    assert out["false_alarms_per_30d"] == pytest.approx(1 * 720 / 2)


def test_event_scores_keeps_v01_keys_and_adds_split():
    rng = np.random.default_rng(0)
    truth = 80 + 30 * rng.standard_normal(500)
    pred = np.roll(truth, 2) + 5 * rng.standard_normal(500)
    out = event_scores(truth, pred, 100.0, 4)
    old = _old_event_scores(truth, pred, 100.0, 4)
    assert {k: out[k] for k in old} == old
    assert old["events"] > 5 and old["events_warned"] > 0   # the example exercises the old keys
    assert out["events_early"] + out["events_late"] + out["events_missed"] + out["events_onset_unknown"] == out["events"]
    assert out["events_early"] + out["events_late"] <= out["events_warned"]
    assert set(out) - set(old) == {"events_early", "events_late", "events_missed", "events_onset_unknown", "median_lead_min",
                                   "false_alarms", "false_alarms_per_30d"}


def test_event_scores_split_sums_on_random_series():
    rng = np.random.default_rng(1)
    for h in (1, 4, 8):
        truth, pred = rng.random(300), rng.random(300)
        out = event_scores(truth, pred, 0.7, h)
        assert out["events_early"] + out["events_late"] + out["events_missed"] + out["events_onset_unknown"] == out["events"]
        assert out["events_early"] + out["events_late"] <= out["events_warned"]
