"""Seeded EV fleet: one charging session per EV per day, stated assumptions only.

Every number here is an assumption written in the run's config and saved with its results.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import bridge

STEP_H = 0.25


def refusal(network_id: str, ev_share: float, own_chargers: int | None = None) -> str | None:
    """Why an external EV fleet of `ev_share` is refused on `network_id`, or None if it is allowed.

    The policy: extra EV fleets only on today's grids. The SimBench 2024/2034 scenarios carry SimBench's own
    assumptions for EV charging (HLS/APLS loads) and heat pumps; a fleet on top would count EV load twice where
    the scenario has chargers. `own_chargers` (when the grid is loaded) is named, and double counting only
    mentioned when it is above 0.
    """
    if not (ev_share > 0 and bridge.is_future_scenario(network_id)):
        return None
    year = network_id.rsplit("_", 1)[-1]
    reason = f"external EV fleets are only allowed on base grids; {network_id} is a SimBench {year} scenario"
    if own_chargers is not None:
        reason += f" (its own chargers: {own_chargers})"
        if own_chargers > 0:
            reason += ", so a fleet on top would count EV load twice"
    return reason + "; use ev_share = 0, or a base grid (urban6, rural3) for an extra EV sensitivity"


def refuse_double_count(network_id: str, net, ev_share: float) -> None:
    """Raise ValueError if `refusal` refuses the fleet; `net` gives the scenario's own charger count."""
    reason = refusal(network_id, ev_share, bridge.own_chargers(net) if ev_share > 0 else None)
    if reason:
        raise ValueError(f"ev_share {ev_share} refused on {network_id}: {reason}")


@dataclass
class EVFleet:
    home: np.ndarray        # (n_ev,) load index of the home
    arrival: np.ndarray     # (n_ev, n_days) step within the day
    departure: np.ndarray   # (n_ev, n_days) step, counted from the arrival day's midnight (> arrival)
    energy_kwh: np.ndarray  # (n_ev, n_days)
    p_kw: float

    @property
    def n(self) -> int:
        return len(self.home)


def make_fleet(homes: np.ndarray, n_days: int, cfg: dict, seed: int) -> EVFleet:
    """homes: load indices that are households (EVs are added only there)."""
    rng = np.random.default_rng(seed)
    n_ev = int(round(cfg["ev_share"] * len(homes)))
    home = np.sort(rng.choice(homes, n_ev, replace=False))
    arr_h = rng.normal(cfg["arrival_mean_h"], cfg["arrival_std_h"], (n_ev, n_days))
    dep_h = 24 + rng.normal(cfg["departure_mean_h"], cfg["departure_std_h"], (n_ev, n_days))
    arr = np.clip(np.round(arr_h / STEP_H), 12 * 4, 23 * 4).astype(int)
    dep = np.clip(np.round(dep_h / STEP_H), 24 * 4 + 4 * 4, 24 * 4 + 10 * 4).astype(int)
    km = rng.lognormal(np.log(cfg["daily_km_median"]), cfg["daily_km_sigma"], (n_ev, n_days))
    energy = np.minimum(km * cfg["kwh_per_km"], cfg["battery_kwh"])
    plug = rng.random((n_ev, n_days)) < cfg["plug_in_probability"]
    energy = np.where(plug, energy, 0.0)
    return EVFleet(home, arr, dep, energy, float(cfg["charger_kw"]))


def make_nested_fleet(households: np.ndarray, share: float, n_days: int, cfg: dict,
                      seed: int) -> EVFleet:
    """EV fleet for adoption sweeps: a higher share contains every EV home of a lower share,
    and each home keeps the same sessions (its draws depend only on seed and home index).
    cfg is make_fleet's cfg; its ev_share is ignored."""
    if not 0.0 <= share <= 1.0:
        raise ValueError(f"share must be in [0, 1], got {share}")
    order = np.random.default_rng(seed).permutation(households)
    home = np.sort(order[:int(round(share * len(households)))])
    arr = np.zeros((len(home), n_days), dtype=int)
    dep = np.zeros((len(home), n_days), dtype=int)
    energy = np.zeros((len(home), n_days))
    for i, h in enumerate(home):
        rng = np.random.default_rng([seed, int(h)])
        arr_h = rng.normal(cfg["arrival_mean_h"], cfg["arrival_std_h"], n_days)
        dep_h = 24 + rng.normal(cfg["departure_mean_h"], cfg["departure_std_h"], n_days)
        arr[i] = np.clip(np.round(arr_h / STEP_H), 12 * 4, 23 * 4).astype(int)
        dep[i] = np.clip(np.round(dep_h / STEP_H), 24 * 4 + 4 * 4, 24 * 4 + 10 * 4).astype(int)
        km = rng.lognormal(np.log(cfg["daily_km_median"]), cfg["daily_km_sigma"], n_days)
        kwh = np.minimum(km * cfg["kwh_per_km"], cfg["battery_kwh"])
        plug = rng.random(n_days) < cfg["plug_in_probability"]
        energy[i] = np.where(plug, kwh, 0.0)
    return EVFleet(home, arr, dep, energy, float(cfg["charger_kw"]))


def uncontrolled(fleet: EVFleet, steps: int) -> np.ndarray:
    """Charge at full power from arrival until the energy is delivered. Returns (n_ev, T) kW."""
    out = np.zeros((fleet.n, steps + 96))
    n_days = fleet.arrival.shape[1]
    for e in range(fleet.n):
        for d in range(n_days):
            need = fleet.energy_kwh[e, d]
            if need <= 0:
                continue
            start = d * 96 + fleet.arrival[e, d]
            full = int(need // (fleet.p_kw * STEP_H))
            rest = need - full * fleet.p_kw * STEP_H
            out[e, start:start + full] += fleet.p_kw
            if rest > 1e-9:
                out[e, start + full] += rest / STEP_H
    return out[:, :steps]


def ev_to_loads(fleet: EVFleet, ev_kw: np.ndarray, n_loads: int) -> np.ndarray:
    """Sum EV power onto the home load rows, (n_load, T) MW."""
    per_load = np.zeros((n_loads, ev_kw.shape[1]))
    np.add.at(per_load, fleet.home, ev_kw / 1000.0)
    return per_load
