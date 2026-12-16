"""Smart charging by valley filling, then checked with the power flow.

Each session is planned when the car arrives, using only a forecast of the base load
(the same quarter-hour one week earlier, which is known at that moment) plus the schedules
already planned. A perfect-information variant uses the true base load as an upper benchmark.
Every session keeps its energy target and its departure time; energy that cannot be delivered
is reported, never dropped silently.
"""
from __future__ import annotations

import numpy as np

from .scenario import STEP_H, EVFleet

WEEK = 672


def schedule(fleet: EVFleet, base_kw: np.ndarray, steps: int, perfect: bool = False) -> tuple[np.ndarray, float]:
    """base_kw: true total base load per step (kW). Returns (ev_kw (n_ev, T), unmet_kwh)."""
    expect = base_kw.copy() if perfect else np.concatenate([base_kw[:WEEK], base_kw[:-WEEK]])
    planned = np.zeros(steps + 4 * 96)
    expect = np.concatenate([expect, np.full(4 * 96, expect.mean())])
    out = np.zeros((fleet.n, steps + 4 * 96))
    unmet = 0.0
    sessions = [(d * 96 + fleet.arrival[e, d], d * 96 + fleet.departure[e, d], e, fleet.energy_kwh[e, d])
                for e in range(fleet.n) for d in range(fleet.arrival.shape[1]) if fleet.energy_kwh[e, d] > 0]
    sessions.sort()
    for a, b, e, need in sessions:
        window = np.arange(a, b)
        alloc = _water_fill(expect[window] + planned[window], need / STEP_H, fleet.p_kw)
        out[e, window] += alloc
        planned[window] += alloc
        unmet += max(0.0, need - alloc.sum() * STEP_H)
    return out[:, :steps], unmet


def _water_fill(level: np.ndarray, energy_kw_steps: float, cap: float) -> np.ndarray:
    """Raise the lowest steps first until the energy fits; each step at most `cap` kW."""
    if energy_kw_steps <= 0:
        return np.zeros_like(level)
    if energy_kw_steps >= cap * len(level):
        return np.full_like(level, cap)
    lo, hi = level.min(), level.max() + cap
    for _ in range(60):
        mid = (lo + hi) / 2
        alloc = np.clip(mid - level, 0, cap)
        if alloc.sum() > energy_kw_steps:
            hi = mid
        else:
            lo = mid
    alloc = np.clip(lo - level, 0, cap)
    gap = energy_kw_steps - alloc.sum()
    room = cap - alloc
    if gap > 0 and room.sum() > 0:
        alloc += room * min(1.0, gap / room.sum())
    return alloc
