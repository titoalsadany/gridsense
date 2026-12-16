"""Load a SimBench low-voltage grid and its quarter-hour year profiles.

Two sources, chosen explicitly (`source=`, else the GRIDSENSE_SOURCE environment variable, else "simbench"):
- "simbench": the simbench package, converted the way GRIDFORM's snapshot script converts it (same bus,
  line, load and PV order and names, switches and home batteries dropped, constant-power loads, slack at
  1.0 p.u., ratio tap changer), so both sources give the same grid.
- "gridform": GRIDFORM's prepared files under GRIDFORM_DATA (read only; GridSense never imports GRIDFORM
  code and never writes into its folder). Its profiles are stored quantised (uint16 per profile).
"""
from __future__ import annotations

import importlib.metadata
import json
import math
import os
import warnings
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandapower as pp

warnings.filterwarnings("ignore", message=".*numba.*")

# GridSense network id -> (GRIDFORM file stem, SimBench code)
NETWORKS = {
    "urban6": ("simbench_urban6", "1-LV-urban6--0-sw"),
    "urban6_2024": ("simbench_urban6_2024", "1-LV-urban6--1-sw"),
    "urban6_2034": ("simbench_urban6_2034", "1-LV-urban6--2-sw"),
    "rural3": ("simbench_rural3", "1-LV-rural3--0-sw"),
    "rural3_2024": ("simbench_rural3_2024", "1-LV-rural3--1-sw"),
    "rural3_2034": ("simbench_rural3_2034", "1-LV-rural3--2-sw"),
}
STEPS_PER_DAY = 96
SOURCES = ("simbench", "gridform")
CHARGER_PREFIXES = ("HLS", "APLS")   # SimBench charging-point load profiles (HLS: home charging; APLS: unconfirmed)


@dataclass
class GridData:
    network_id: str
    simbench_code: str
    net: pp.pandapowerNet
    load_p: np.ndarray   # (n_load, T) MW
    load_q: np.ndarray   # (n_load, T) Mvar
    sgen_p: np.ndarray   # (n_sgen, T) MW
    start: str
    source: str

    @property
    def steps(self) -> int:
        return self.load_p.shape[1]


def gridform_data_dir() -> Path | None:
    raw = os.environ.get("GRIDFORM_DATA")
    if raw:
        path = Path(raw)
        return path if path.exists() else None
    guess = Path(__file__).resolve().parents[3] / "gridform" / "src" / "gridform" / "data"
    return guess if guess.exists() else None


def resolve_source(source: str | None = None) -> str:
    """`source`, else GRIDSENSE_SOURCE, else "simbench"; anything else is an error."""
    source = source or os.environ.get("GRIDSENSE_SOURCE") or "simbench"
    if source not in SOURCES:
        raise ValueError(f"unknown source {source!r}; choose one of {SOURCES} (argument or GRIDSENSE_SOURCE)")
    return source


def is_future_scenario(network_id: str) -> bool:
    """True for the SimBench 2024 and 2034 scenarios (codes ending --1-sw / --2-sw), False for today's grid."""
    return not NETWORKS[network_id][1].endswith("--0-sw")


def own_chargers(net) -> int:
    """Number of loads with a SimBench charging-point profile (HLS*, APLS*)."""
    return int(net.load.profile.astype(str).str.startswith(CHARGER_PREFIXES).sum())


def load(network_id: str = "urban6", source: str | None = None, data_dir: Path | None = None) -> GridData:
    if network_id not in NETWORKS:
        raise ValueError(f"unknown network {network_id!r}; choose one of {sorted(NETWORKS)}")
    stem, code = NETWORKS[network_id]
    if resolve_source(source) == "simbench":
        return _from_simbench(network_id, code)
    data_dir = data_dir or gridform_data_dir()
    if data_dir is None or not (data_dir / f"{stem}.year.npz").exists():
        raise FileNotFoundError(
            f"source 'gridform' needs GRIDFORM's {stem}.year.npz, not found "
            f"({'GRIDFORM_DATA not set' if data_dir is None else f'looked in {data_dir}'}); set GRIDFORM_DATA to "
            f"<gridform checkout>/src/gridform/data, or use source 'simbench'")
    return _from_gridform(network_id, code, data_dir / stem)


def _from_gridform(network_id, code, stem: Path) -> GridData:
    net = pp.from_json_string(Path(f"{stem}.json").read_text())
    with np.load(f"{stem}.year.npz", allow_pickle=False) as d:
        values = d["lo"][:, None] + d["codes"] * d["step"][:, None]
        profiles = dict(zip(d["names"].tolist(), values))
        sgen_profile = dict(zip(d["sgen_names"].tolist(), d["sgen_profiles"].tolist()))
        start, source = str(d["start"]), str(d["source"])
    # SimBench profiles are factors of each element's rated power.
    load_p = np.vstack([profiles[f"{p}_pload"] * pmw for p, pmw in zip(net.load.profile, net.load.p_mw)])
    load_q = np.vstack([profiles[f"{p}_qload"] * qmv for p, qmv in zip(net.load.profile, net.load.q_mvar)])
    sgen_p = np.vstack([profiles[sgen_profile.get(name, prof)] * pmw
                        for name, prof, pmw in zip(net.sgen.name, net.sgen.get("profile", net.sgen.name), net.sgen.p_mw)]) \
        if len(net.sgen) else np.zeros((0, load_p.shape[1]))
    return GridData(network_id, code, net, load_p, load_q, sgen_p, start, source)


def _from_simbench(network_id, code) -> GridData:
    import simbench as sb
    src = sb.get_simbench_net(code)
    net, load_rows, sgen_rows = _convert(src)
    prof = sb.get_absolute_values(src, profiles_instead_of_study_cases=True)
    load_p = prof[("load", "p_mw")][load_rows].to_numpy().T
    load_q = prof[("load", "q_mvar")][load_rows].to_numpy().T
    sgen_p = prof[("sgen", "p_mw")][sgen_rows].to_numpy().T if len(sgen_rows) else np.zeros((0, load_p.shape[1]))
    version = importlib.metadata.version("simbench")
    return GridData(network_id, code, net, load_p, load_q, sgen_p, "2016-01-01T00:00",
                    f"SimBench {code} via the simbench package {version}")


def _convert(src) -> tuple[pp.pandapowerNet, list, list]:
    """GRIDFORM's conversion of a SimBench LV grid (its scripts/build_simbench_snapshot.py), re-done here.

    Buses are named station_mv/station_lv, then per feeder (clockwise from north, breadth-first)
    home_<n> (a bus with a load) or node_<n>; lines, loads and PV are ordered by those names. Closed
    switches are dropped, home batteries are not load-flow elements, the slack is at 1.0 p.u.
    Returns the net and the SimBench load and sgen index of each row.
    """
    import pandapower.topology as top
    if not src.switch.closed.all():
        raise ValueError("unexpected open switch in the SimBench grid")
    trafo = src.trafo.iloc[0]
    mv, lv = int(trafo.hv_bus), int(trafo.lv_bus)
    graph = top.create_nxgraph(src, include_trafos=False)
    lonlat = {i: json.loads(g)["coordinates"] for i, g in src.bus.geo.items()}

    def bearing(bus):
        dx = (lonlat[bus][0] - lonlat[lv][0]) * math.cos(math.radians(lonlat[lv][1]))
        dy = lonlat[bus][1] - lonlat[lv][1]
        return math.atan2(dx, dy) % (2 * math.pi)

    load_buses = set(src.load.bus)
    names, homes, nodes = {mv: "station_mv", lv: "station_lv"}, 0, 0
    for first in sorted(graph.neighbors(lv), key=bearing):
        order, seen, queue = [], {lv, first}, [first]
        while queue:
            bus = queue.pop(0)
            order.append(bus)
            for nxt in sorted(set(graph.neighbors(bus)) - seen):
                seen.add(nxt)
                queue.append(nxt)
        for bus in order:
            if bus in load_buses:
                homes += 1
                names[bus] = f"home_{homes}"
            else:
                nodes += 1
                names[bus] = f"node_{nodes}"
    if set(names) != set(src.bus.index):
        raise ValueError("bus naming did not cover the SimBench grid")

    def number(bus):
        return int(names[bus].split("_")[1])

    net = pp.create_empty_network(f_hz=50)
    new = {}
    for old in sorted(names, key=lambda b: (names[b].split("_")[0] != "station", names[b].split("_")[0],
                                            int(names[b].split("_")[1]) if names[b].split("_")[1].isdigit() else 0)):
        new[old] = pp.create_bus(net, vn_kv=float(src.bus.at[old, "vn_kv"]), name=names[old],
                                 geodata=tuple(lonlat[old]), source_name=str(src.bus.at[old, "name"]))
    pp.create_ext_grid(net, new[mv], vm_pu=1.0, name="external_grid")
    pp.create_transformer_from_parameters(
        net, new[mv], new[lv], name="transformer_1", sn_mva=float(trafo.sn_mva), vn_hv_kv=float(trafo.vn_hv_kv),
        vn_lv_kv=float(trafo.vn_lv_kv), vk_percent=float(trafo.vk_percent), vkr_percent=float(trafo.vkr_percent),
        pfe_kw=float(trafo.pfe_kw), i0_percent=float(trafo.i0_percent), shift_degree=float(trafo.shift_degree),
        tap_side=str(trafo.tap_side), tap_neutral=int(trafo.tap_neutral), tap_min=int(trafo.tap_min),
        tap_max=int(trafo.tap_max), tap_step_percent=float(trafo.tap_step_percent), tap_pos=int(trafo.tap_pos),
        tap_changer_type="Ratio", source_type=str(trafo.std_type))
    for k, row in enumerate(sorted(src.line.itertuples(), key=lambda r: (min(names[r.from_bus], names[r.to_bus]),
                                                                         max(names[r.from_bus], names[r.to_bus]))), 1):
        pp.create_line_from_parameters(
            net, new[row.from_bus], new[row.to_bus], length_km=float(row.length_km), name=f"line_{k}",
            r_ohm_per_km=float(row.r_ohm_per_km), x_ohm_per_km=float(row.x_ohm_per_km),
            c_nf_per_km=float(row.c_nf_per_km), max_i_ka=float(row.max_i_ka),
            source_name=str(row.name), cable_type=str(row.std_type))
    loads = sorted(src.load.itertuples(), key=lambda r: number(r.bus))
    for k, row in enumerate(loads, 1):
        pp.create_load(net, new[row.bus], p_mw=float(row.p_mw), q_mvar=float(row.q_mvar), name=f"load_{k}",
                       profile=str(row.profile))
    sgens = sorted(src.sgen.itertuples(), key=lambda r: number(r.bus))
    for k, row in enumerate(sgens, 1):
        pp.create_sgen(net, new[row.bus], p_mw=float(row.p_mw), q_mvar=float(row.q_mvar), name=f"existing_pv_{k}",
                       profile=str(row.profile))
    return net, [r.Index for r in loads], [r.Index for r in sgens]
