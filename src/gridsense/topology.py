"""Feeder structure and load/PV categories of a low-voltage grid (pandapower net)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from gridsense.bridge import CHARGER_PREFIXES   # HLS (home charging), APLS (meaning unconfirmed)

_HEAT_PUMP_PREFIXES = ("Air", "Soil")


def feeder_of_bus(net) -> pd.Series:
    """Feeder number (0..F-1) per bus; -1 for the MV side and the LV busbar.

    A feeder is the subtree reached from each in-service line leaving the transformer LV bus.
    Closed bus-bus switches merge buses; open switches and out-of-service lines do not connect.
    """
    parent = {int(b): int(b) for b in net.bus.index}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    sw = net.switch
    closed_bb = sw[(sw.et == "b") & sw.closed]
    for a, b in zip(closed_bb.bus, closed_bb.element):
        parent[find(int(a))] = find(int(b))
    # Lines with an open switch at either end are disconnected.
    open_line = set(sw[(sw.et == "l") & ~sw.closed].element.astype(int))
    adj: dict[int, list[tuple[int, int]]] = {}
    for idx, row in net.line[net.line.in_service].iterrows():
        if int(idx) in open_line:
            continue
        a, b = find(int(row.from_bus)), find(int(row.to_bus))
        adj.setdefault(a, []).append((b, int(idx)))
        adj.setdefault(b, []).append((a, int(idx)))

    busbar = find(int(net.trafo.lv_bus.iloc[0]))
    comp = {busbar: -1}
    n_feeders = 0
    for nxt, line in sorted(adj.get(busbar, []), key=lambda e: e[1]):
        if nxt in comp:
            continue
        comp[nxt] = n_feeders
        stack = [nxt]
        while stack:
            cur = stack.pop()
            for other, _ in adj.get(cur, []):
                if other not in comp:
                    comp[other] = n_feeders
                    stack.append(other)
        n_feeders += 1
    return pd.Series({int(b): comp.get(find(int(b)), -1) for b in net.bus.index}, dtype=int)


def load_category(net) -> pd.Series:
    """`household` (H0*), `commercial` (G*), `charger` (HLS*, APLS*), `heat_pump` (Air*, Soil*) or `other`, per load."""
    def cat(profile: str) -> str:
        if profile.startswith("H0"):
            return "household"
        if profile.startswith("G"):
            return "commercial"
        if profile.startswith(CHARGER_PREFIXES):
            return "charger"
        if profile.startswith(_HEAT_PUMP_PREFIXES):
            return "heat_pump"
        return "other"
    return pd.Series([cat(str(p)) for p in net.load.profile], index=net.load.index)


def pv_load_map(net) -> tuple[np.ndarray, np.ndarray]:
    """(sgen rows, load row at the same bus) per sgen; the load row is the first by position, -1 if none."""
    load_bus = net.load.bus.values
    rows = np.full(len(net.sgen), -1, dtype=int)
    for k, bus in enumerate(net.sgen.bus.values):
        hit = np.flatnonzero(load_bus == bus)
        if len(hit):
            rows[k] = hit[0]
    return np.arange(len(net.sgen)), rows
