import numpy as np
import pandas as pd
from gridsense.suite.deployment import alarms, train_cohort


def test_clock_and_continuous_alarm():
    a = alarms([0,2,0,2,0], [2]*5, 1, 1)
    assert a["missed"] == 1 and a["minutes_outside"] == 45
    assert a["timing"]["0"]["early"] == 0
    assert a["timing"]["0"]["late"] == 1
    b = alarms([0,2,0], [0,2,0], 1, 2)
    assert b["timing"]["5"]["median_advance_min"] == 10
    assert b["timing"]["15"]["early"] == 0
    assert alarms([np.nan,2], [0,2], 1, 1)["unknown"] == 1


def test_selection_invariant():
    x = pd.DataFrame(1., index=pd.date_range("2019", periods=100, freq="15min"),
                     columns=["TRANSFORMER", "SFH1", "SFH1_HP"])
    assert train_cohort(x, slice(50))[0] == ["SFH1"]
    x.iloc[50:,1:] = np.nan
    assert train_cohort(x, slice(50))[0] == ["SFH1"]
    assert train_cohort(x, slice(50,100))[0] == []
