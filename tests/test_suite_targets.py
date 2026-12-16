import numpy as np
import pandas as pd

from gridsense.datasets import Dataset
from gridsense.suite.targets import LIMITS, TARGETS, WINDOWS, targets_from_dataset


def _fake() -> Dataset:
    index = pd.date_range("2016-01-01", periods=8, freq="15min")
    vm = pd.DataFrame({"10": 1.2, "11": [1.00, 1.01, 1.02, 1.03, 1.04, 1.05, 1.06, 1.07],
                       "12": [1.05, 1.0, 1.0, 1.0, 0.9, 1.0, 1.0, 1.0],
                       "13": [0.98, 0.97, 0.99, 0.96, 0.95, 0.94, 0.93, 0.92]}, index=index)
    buses = pd.DataFrame({"id": ["10", "11", "12", "13"], "feeder": [-1, 0, 0, 1]})
    signals = {
        "vm_pu": vm,
        "feeder_min_vm_pu": pd.DataFrame({"0": vm[["11", "12"]].min(axis=1), "1": vm["13"]}),
        "feeder_max_line_loading_pct": pd.DataFrame({"0": np.arange(8) * 10.0, "1": np.arange(8) * 5.0},
                                                    index=index),
        "trafo_loading_pct": pd.DataFrame({"0": np.arange(8) * 1.0}, index=index),
    }
    return Dataset(signals, {"buses": buses}, {})


def test_v_upper_is_feeder_max_bus_voltage():
    t = targets_from_dataset(_fake(), 15)
    assert t["v_upper"]["0"].tolist() == [1.05, 1.01, 1.02, 1.03, 1.04, 1.05, 1.06, 1.07]
    assert t["v_upper"]["1"].tolist() == [0.98, 0.97, 0.99, 0.96, 0.95, 0.94, 0.93, 0.92]


def test_v_upper_excludes_busbar():
    t = targets_from_dataset(_fake(), 15)
    assert list(t["v_upper"].columns) == ["0", "1"]
    assert (t["v_upper"] < 1.2).all().all()


def test_hourly_takes_worst_value():
    t = targets_from_dataset(_fake(), 60)
    assert t["v_upper"]["0"].tolist() == [1.05, 1.07]
    assert t["v_lower"]["0"].tolist() == [1.0, 0.9]
    assert t["line_loading"]["1"].tolist() == [15.0, 35.0]
    assert list(t["trafo_loading"].columns) == ["trafo"]
    assert t["trafo_loading"]["trafo"].tolist() == [3.0, 7.0]


def test_target_directions_and_limits():
    assert TARGETS == {"v_upper": "upper", "v_lower": "lower", "line_loading": "upper",
                       "trafo_loading": "upper"}
    assert LIMITS == {"v_upper": 1.10, "v_lower": 0.90, "line_loading": 100.0, "trafo_loading": 100.0}


def test_window_steps():
    assert WINDOWS["winter"].steps("test", 15) == slice(304 * 96, 366 * 96)
    assert WINDOWS["summer"].steps("val", 60) == slice(151 * 24, 182 * 24)
    assert WINDOWS["summer"].train == (0, 150) and WINDOWS["winter"].val == (273, 303)
