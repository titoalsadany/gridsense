import numpy as np
import pandas as pd
from gridsense.validation import adapt, window, paired


def test_only_completed_observations_can_correct_bound():
    i = pd.date_range("2020", periods=1000, freq="15min", tz="UTC")
    y = np.ones(len(i))
    y[797:] = 100
    a = adapt(i, y, np.zeros_like(y))
    assert a[800] == 1 and a[-1] == 100
    assert a[670] == 0


def test_history_budget_excludes_future_labels():
    i = pd.date_range("2019", periods=2000, freq="15min", tz="UTC")
    tr = window(i, np.arange(1500), 7, i[1503])
    assert tr[0] == 1503 - 7 * 96 and tr[-1] + 4 < 1503


def test_paired_constant_difference():
    np.testing.assert_allclose(paired(np.ones(35) * 0.25), [0.25, 0.25])
