"""Small synthetic datasets and configs for the forecast runner tests (no GRIDFORM data needed)."""
from __future__ import annotations

import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from gridsense.datasets import Dataset

DAYS = 70
SPIKE_DAY = 60          # every value from this day on is absurd: a window ending before it must never read it
MODELS = ["persistence", "seasonal_week", "pwcf", "slot_extreme_28d", "slot_extreme_28d_daytype", "gbm_quantile",
          "gbm_conformal", "pwcf_conformal", "slot_extreme_28d_conformal", "slot_extreme_28d_daytype_conformal"]
SHORT = "[override_windows.short]\ntrain = [0, 41]\nval = [42, 48]\ntest = [49, 59]\n"


def fake_dataset(dataset_id: str, test_shift: float = 0.0) -> Dataset:
    """Feeders 0..F-1 (F = 2 if the id contains "two", else 3), 3 buses each plus the busbar, one transformer.

    `test_shift` is added to every value on days 49-59 (the short window's test days).
    """
    rng = np.random.default_rng(zlib.crc32(dataset_id.encode()))
    n_feeders = 2 if "two" in dataset_id else 3
    n = DAYS * 96
    index = pd.date_range("2016-01-01", periods=n, freq="15min")
    tod = np.arange(n) % 96 / 96
    daily = np.sin(2 * np.pi * (tod - 0.3))
    test = (np.arange(n) >= 49 * 96) & (np.arange(n) < 59 * 96 + 96)
    spike = np.arange(n) >= SPIKE_DAY * 96

    def signal(base, amp, noise):
        x = base + amp * daily + rng.normal(0.0, noise, n) + test_shift * test
        x[spike] = 1000.0
        return x

    bus_ids, bus_feeder, vm = ["0"], [-1], {"0": np.ones(n)}
    for f in range(n_feeders):
        for b in range(3):
            bid = str(1 + 3 * f + b)
            bus_ids.append(bid)
            bus_feeder.append(f)
            vm[bid] = signal(1.0, 0.01 * (f + b + 1), 0.002)
    signals = {
        "vm_pu": pd.DataFrame(vm, index=index),
        "feeder_max_line_loading_pct": pd.DataFrame(
            {str(f): signal(50.0, 10.0 * (f + 1), 2.0) for f in range(n_feeders)}, index=index),
        "trafo_loading_pct": pd.DataFrame({"0": signal(60.0, 20.0, 3.0)}, index=index),
    }
    elements = {
        "buses": pd.DataFrame({"id": bus_ids, "feeder": bus_feeder}),
        "loads": pd.DataFrame({"id": [str(i) for i in range(2 * n_feeders)],
                               "feeder": np.repeat(np.arange(n_feeders), 2),
                               "p_rated_kw": np.full(2 * n_feeders, 5.0)}),
    }
    card = {"id": dataset_id, "status": "ok", "source_kind": "gridform",
            "recipe": {"network": "urban6_2034" if "two" in dataset_id else "urban6", "ev_share": 0.5, "seed": 0},
            "signals": {name: {"hash": f"hash-{dataset_id}-{name}"} for name in signals}}
    return Dataset(signals, elements, card)


def fake_loader(missing=(), test_shift: float = 0.0):
    calls = []

    def load(dataset_id, build_missing=True, **_):
        calls.append((dataset_id, build_missing))
        if dataset_id in missing:
            raise FileNotFoundError(f"dataset {dataset_id} is not built under /nowhere")
        return fake_dataset(dataset_id, test_shift)

    load.calls = calls
    return load


def write_config(path: Path, **over) -> Path:
    """A TOML config over the fake datasets; keyword arguments replace top-level keys (values as TOML text)."""
    keys = {
        "study": '"fake_study"',
        "datasets": '["fake3", "fake_two"]',
        "windows": '["short"]',
        "targets": '["v_upper", "trafo_loading"]',
        "intervals_min": "[15, 60]",
        "horizons_min": "[15, 1440]",
        "levels": "[0.98, 0.95]",
        "models": "[" + ", ".join(f'"{m}"' for m in MODELS) + "]",
        "generalisation": '[["fake3", "fake_two"]]',
        "max_train_rows": "4000",
    }
    keys.update(over)
    windows = keys.pop("override_windows", SHORT)
    text = "".join(f"{k} = {v}\n" for k, v in keys.items()) + "\n" + windows
    path.write_text(text, encoding="utf-8")
    return path
