"""Measured view: smart-meter noise, resolution and missing data on top of clean simulated truth.

Applied at read time (never stored) and deterministic: the RNG is seeded by (seed, crc32 of the dataset id).
Order per call: multiplicative Gaussian noise (P, Q, V), rounding to the meter resolution, then missing data.
Draw order is fixed (noise P, noise Q, noise V, isolated points, burst starts, burst lengths) so results are stable.
"""
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd

STEP_H = 0.25   # quarter-hour readings


def apply(meter_p: pd.DataFrame, meter_q: pd.DataFrame, meter_v: pd.DataFrame, settings: dict, seed: int,
          dataset_id: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return measured P, Q, V (NaN where missing) and the boolean missing mask (True = missing).

    The three inputs share index and columns (one column per meter). They are not modified.
    """
    rng = np.random.default_rng([seed, zlib.crc32(dataset_id.encode())])
    pq_step = settings["energy_resolution_wh"] / STEP_H / 1000      # kW (kvar) per count
    v_step = settings["voltage_resolution_v"] / settings["nominal_phase_voltage_v"]   # p.u. per count
    measured = []
    for frame, sigma, step in ((meter_p, settings["noise_rel_pq"], pq_step),
                               (meter_q, settings["noise_rel_pq"], pq_step),
                               (meter_v, settings["noise_rel_v"], v_step)):
        noisy = frame.to_numpy(dtype=float) * (1 + sigma * rng.standard_normal(frame.shape))
        measured.append(np.rint(noisy / step) * step)

    mask = _missing(rng, meter_p.shape, settings)
    out = []
    for values, frame in zip(measured, (meter_p, meter_q, meter_v)):
        out.append(pd.DataFrame(np.where(mask, np.nan, values), index=frame.index, columns=frame.columns))
    out.append(pd.DataFrame(mask, index=meter_p.index, columns=meter_p.columns))
    return tuple(out)


def _missing(rng: np.random.Generator, shape: tuple[int, int], settings: dict) -> np.ndarray:
    """One mask per meter (column): isolated points plus bursts. Bursts truncate at the end of the data.

    The configured total share is missing_point_rate + burst_start_rate * burst_mean_steps; points and bursts
    can overlap, so the true share is slightly lower.
    """
    mask = rng.random(shape) < settings["missing_point_rate"]
    starts = rng.random(shape) < settings["burst_start_rate"]
    lengths = rng.geometric(1.0 / settings["burst_mean_steps"], size=shape)
    for t, j in zip(*np.nonzero(starts)):
        mask[t:t + lengths[t, j], j] = True
    return mask
