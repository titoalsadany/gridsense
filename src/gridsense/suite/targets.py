"""Forecast targets (feeder voltage and loading extremes) and the chronological winter/summer windows."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

TARGETS = {"v_upper": "upper", "v_lower": "lower", "line_loading": "upper", "trafo_loading": "upper"}
LIMITS = {"v_upper": 1.10, "v_lower": 0.90, "line_loading": 100.0, "trafo_loading": 100.0}
_PARTS = ("train", "val", "test")


@dataclass(frozen=True)
class Window:
    """Day ranges (day 0 = 1 Jan 2016, both ends inclusive) of one season's chronological split."""
    name: str
    train: tuple[int, int]
    val: tuple[int, int]
    test: tuple[int, int]

    def steps(self, part: str, interval_min: int) -> slice:
        if part not in _PARTS:
            raise ValueError(f"part must be one of {_PARTS}, got {part!r}")
        per_day = 24 * 60 // interval_min
        first, last = getattr(self, part)
        return slice(first * per_day, (last + 1) * per_day)


WINDOWS = {
    "winter": Window("winter", train=(0, 272), val=(273, 303), test=(304, 365)),
    "summer": Window("summer", train=(0, 150), val=(151, 181), test=(182, 212)),
}


def targets_from_dataset(ds, interval_min: int) -> dict[str, pd.DataFrame]:
    """The four targets at `interval_min`; an hourly value is the worst 15-min value in that hour.

    Feeder targets have one column per feeder ("0", ...); the busbar (feeder -1) is not a feeder.
    `trafo_loading` has one column "trafo": the highest loading over the transformers.
    """
    buses = ds.elements["buses"]
    vm = ds.signals["vm_pu"]
    feeders = sorted(int(f) for f in buses.feeder.unique() if f >= 0)
    ids = {f: [str(i) for i in buses.id[buses.feeder == f]] for f in feeders}
    v_upper = pd.DataFrame({str(f): vm[ids[f]].max(axis=1) for f in feeders})
    v_lower = pd.DataFrame({str(f): vm[ids[f]].min(axis=1) for f in feeders})
    line = ds.signals["feeder_max_line_loading_pct"].copy()
    trafo = ds.signals["trafo_loading_pct"].max(axis=1).to_frame("trafo")
    out = {"v_upper": v_upper, "v_lower": v_lower, "line_loading": line, "trafo_loading": trafo}
    if interval_min == 15:
        return out
    if interval_min % 15:
        raise ValueError(f"interval_min must be a multiple of 15, got {interval_min}")
    rule = f"{interval_min}min"
    return {name: (frame.resample(rule).min() if TARGETS[name] == "lower" else frame.resample(rule).max())
            for name, frame in out.items()}
