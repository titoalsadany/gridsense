"""Build and load networks datasets: one folder per dataset id, signals as quantised Parquet, a data card.

Datasets live in `<root>/datasets/<id>/`. A build writes into `<id>.partial/` and renames it to `<id>/` only
after every gate passes (all quarter-hours converged; sampled steps agree with pandapower); an earlier
`<id>/` is moved to `<id>.old/` for the swap and deleted after it. Otherwise the folder becomes
`<id>.failed/`, its card says why, `BuildFailed` is raised, and an earlier valid `<id>/` is kept.
`load` never reads partial or failed data.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.metadata
import json
import platform
import shutil
import time
import warnings
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import pandapower as pp

from . import bridge, measure, powerflow, scenario, topology
from .recipe import DEFAULT_RECIPE, DatasetSpec, Recipe, data_root, load_recipe, parse_id, refuse_id
from .storage import RESOLUTION, read_signal, write_signal

DAY = 96
VALIDATION_STEPS = 40      # seeded random steps re-solved with pandapower, plus the peak step
VM_TOL_PU = 1e-6
LOADING_TOL_PCT = 1e-3

# name -> (storage kind, unit)
SIGNALS = {
    "meter_p_kw": ("kw", "kW"),
    "meter_q_kvar": ("kvar", "kvar"),
    "ev_kw": ("kw", "kW"),
    "vm_pu": ("vm_pu", "p.u."),
    "line_loading_pct": ("loading_pct", "%"),
    "trafo_loading_pct": ("loading_pct", "%"),
    "trafo_p_kw": ("kw", "kW"),
    "trafo_q_kvar": ("kvar", "kvar"),
    "feeder_p_kw": ("kw", "kW"),
    "feeder_max_line_loading_pct": ("loading_pct", "%"),
    "feeder_min_vm_pu": ("vm_pu", "p.u."),
    "exogenous": ("unitless", "unitless"),
}
ELEMENTS = ("loads", "buses", "lines", "pv")
# German national holidays 2016 (no regional ones).
HOLIDAYS_2016 = pd.to_datetime(["2016-01-01", "2016-03-25", "2016-03-28", "2016-05-01", "2016-05-05",
                                "2016-05-16", "2016-10-03", "2016-12-25", "2016-12-26"])
_VERSIONS = {"numpy": "numpy", "pandas": "pandas", "pyarrow": "pyarrow", "pandapower": "pandapower",
             "simbench": "simbench", "sklearn": "scikit-learn"}


class BuildFailed(RuntimeError):
    def __init__(self, dataset_id: str, reasons: list[str]):
        super().__init__(f"dataset {dataset_id} failed its gates: " + "; ".join(reasons))
        self.dataset_id = dataset_id
        self.reasons = reasons


@dataclass
class Dataset:
    signals: dict[str, pd.DataFrame]
    elements: dict[str, pd.DataFrame]
    card: dict
    mask: pd.DataFrame | None = None


def build(spec: DatasetSpec, recipe: Recipe, root: Path | None = None, force: bool = False,
          timings: dict | None = None) -> Path:
    """Build one dataset. If `timings` is given, it receives seconds for the stages load, solve, validate, write."""
    final, partial, failed, old = _folders(data_root(root), spec.id)
    _recover_old(final, old)
    source = bridge.resolve_source()
    if final.is_dir() and not force:
        refuse_id(spec.id)
        _check_source(spec.id, _read_card(final), source)
        return final
    with _stage(timings, "load"):
        grid = bridge.load(spec.network, source)
    scenario.refuse_double_count(spec.network, grid.net, spec.ev_share)   # before any folder is made
    if partial.exists():
        shutil.rmtree(partial)
    (partial / "signals").mkdir(parents=True)
    (partial / "elements").mkdir()

    card = _build_into(partial, spec, recipe, grid, source, timings)
    with _stage(timings, "write"):
        _write_card(partial, card)
    if card["status"] != "ok":   # quarantine the attempt; an earlier valid <id>/ stays untouched
        if failed.exists():
            shutil.rmtree(failed)
        partial.rename(failed)
        raise BuildFailed(spec.id, card["reasons"])
    if final.exists():           # move the old copy aside first, so a crash here leaves it recoverable
        final.rename(old)
    partial.rename(final)
    for stale in (old, failed):
        if stale.exists():
            shutil.rmtree(stale)
    return final


def load(dataset_id: str, root: Path | None = None, measured: bool = False, measure_seed: int = 0,
         build_missing: bool = True) -> Dataset:
    refuse_id(dataset_id)   # whether or not a folder exists: one built before the refusal is not read
    root = data_root(root)
    folder, _, failed, _ = _folders(root, dataset_id)
    if failed.is_dir():
        if not folder.is_dir():
            raise BuildFailed(dataset_id, _read_card(failed).get("reasons", ["see card.json"]))
        warnings.warn(f"the last build of {dataset_id} failed (see {failed}); loading the earlier valid "
                      f"build in {folder}", stacklevel=2)
    if not folder.is_dir():
        if not build_missing:
            raise FileNotFoundError(f"dataset {dataset_id} is not built under {folder.parent}")
        rec = load_recipe(DEFAULT_RECIPE)
        folder = build(parse_id(dataset_id, rec), rec, root)
    card = _read_card(folder)
    if card.get("status") != "ok":
        raise BuildFailed(dataset_id, card.get("reasons", [f"status {card.get('status')!r}"]))
    _check_source(dataset_id, card, bridge.resolve_source())
    signals = {name: read_signal(folder / "signals" / f"{name}.parquet", SIGNALS[name][0])
               for name in card["signals"]}
    elements = {name: pd.read_parquet(folder / "elements" / f"{name}.parquet") for name in ELEMENTS}
    ds = Dataset(signals, elements, card)
    if measured:
        _add_measured(ds, measure_seed)
    return ds


def _add_measured(ds: Dataset, seed: int) -> None:
    """Add the meter view: clean voltage at each load's bus plus measured P, Q, V and the missing mask.

    Uses the [measure] settings saved in the card, so an old dataset reads the same way later.
    """
    p, q = ds.signals["meter_p_kw"], ds.signals["meter_q_kvar"]
    bus = ds.elements["loads"].set_index("id").bus
    v = ds.signals["vm_pu"][[str(bus[c]) for c in p.columns]]
    v.columns = p.columns
    mp, mq, mv, ds.mask = measure.apply(p, q, v, ds.card["measure_defaults"], seed, ds.card["id"])
    ds.signals.update({"meter_v_pu": v, "meter_p_kw_measured": mp, "meter_q_kvar_measured": mq,
                       "meter_v_pu_measured": mv})


def _check_source(dataset_id: str, card: dict, source: str) -> None:
    """The source is part of a dataset's identity: a folder built from another source is not reused."""
    if card.get("source_kind") != source:
        raise ValueError(f"dataset {dataset_id} was built from {card.get('source_kind')}, current source is "
                         f"{source}; rebuild with --force or set GRIDSENSE_SOURCE")


def _folders(root: Path, dataset_id: str) -> tuple[Path, Path, Path, Path]:
    """<root>/datasets/ holds <id>/ plus, transiently, <id>.partial/, <id>.failed/ and <id>.old/."""
    return tuple(root / "datasets" / f"{dataset_id}{s}" for s in ("", ".partial", ".failed", ".old"))


def _recover_old(final: Path, old: Path) -> None:
    """A build interrupted while swapping folders leaves <id>.old/: restore it if <id>/ is gone, else drop it."""
    if not old.exists():
        return
    if final.exists():
        shutil.rmtree(old)
    else:
        old.rename(final)


# --- build steps ------------------------------------------------------------------------------------------

@contextmanager
def _stage(timings: dict | None, name: str):
    t0 = time.perf_counter()
    try:
        yield
    finally:
        if timings is not None:
            timings[name] = timings.get(name, 0.0) + time.perf_counter() - t0


def _build_into(folder: Path, spec: DatasetSpec, recipe: Recipe, grid: bridge.GridData, source: str,
                timings: dict | None = None) -> dict:
    net, steps = grid.net, grid.steps
    if not str(grid.start).startswith("2016-01-01"):
        raise ValueError(f"expected profiles starting 2016-01-01, got {grid.start!r}")
    index = pd.date_range("2016-01-01", periods=steps, freq="15min")
    input_hash = _input_hash(grid)

    households = np.flatnonzero((topology.load_category(net) == "household").values)
    fleet = scenario.make_nested_fleet(households, spec.ev_share, steps // DAY, recipe.ev, spec.seed)
    ev_kw = scenario.uncontrolled(fleet, steps)
    load_p = grid.load_p + scenario.ev_to_loads(fleet, ev_kw, len(net.load))

    elements = _elements(net, fleet)
    try:
        # The solver gets its own copy: validate() overwrites the net's load/sgen p_mw step by step, and
        # grid.net must keep its rated values for _elements and the card whatever the call order.
        fpf = powerflow.FastPowerFlow(copy.deepcopy(net))
    except (pp.LoadflowNotConverged, ValueError) as exc:   # no data is written for a grid that cannot be solved
        reasons = [f"power flow could not start: {type(exc).__name__}: {exc}"]
        pf = {"steps": steps, "converged_all": False, "validation": None}
        return _card(spec, recipe, grid, input_hash, source, elements, fleet, ev_kw, reasons, {}, pf)
    with _stage(timings, "solve"):
        res = fpf.run(load_p, grid.load_q, grid.sgen_p)
    peak = int(res.trafo_loading.max(0).argmax())
    check = np.random.default_rng(spec.seed).choice(steps, VALIDATION_STEPS, replace=False).tolist() + [peak]
    with _stage(timings, "validate"):
        validation = {k: (float(v) if isinstance(v, (float, np.floating)) else int(v))
                      for k, v in powerflow.validate(fpf, load_p, grid.load_q, grid.sgen_p, check).items()}
    reasons = _gate(res.converged, validation)
    pf = {"steps": steps, "converged_all": bool(res.converged.all()),
          "validation": dict(validation, steps=[int(x) for x in check])}
    if reasons:   # a failed gate writes no data, only the card: diverged steps may hold NaN, which is not storable
        return _card(spec, recipe, grid, input_hash, source, elements, fleet, ev_kw, reasons, {}, pf)

    load_feeder = elements["loads"].feeder.values
    pv_feeder = elements["pv"].feeder.values
    line_feeder = elements["lines"].feeder.values
    bus_feeder = elements["buses"].feeder.values
    n_feeders = int(bus_feeder.max()) + 1
    feeders = [str(f) for f in range(n_feeders)]
    pv_per_load = np.zeros_like(grid.load_p)
    _, meter_row = topology.pv_load_map(net)
    for k, row in enumerate(meter_row):
        if row >= 0:
            pv_per_load[row] += grid.sgen_p[k]

    ids = lambda table: [str(i) for i in table.index]  # noqa: E731
    values = {
        "meter_p_kw": ((load_p - pv_per_load) * 1000, ids(net.load)),
        "meter_q_kvar": (grid.load_q * 1000, ids(net.load)),
        "ev_kw": (ev_kw, [str(net.load.index[h]) for h in fleet.home]),
        "vm_pu": (res.vm_pu, ids(net.bus)),
        "line_loading_pct": (res.line_loading, ids(net.line)),
        "trafo_loading_pct": (res.trafo_loading, ids(net.trafo)),
        "trafo_p_kw": (res.trafo_p_mw * 1000, ids(net.trafo)),
        "trafo_q_kvar": (res.trafo_q_mvar * 1000, ids(net.trafo)),
        "feeder_p_kw": (_feeder_p_kw(load_p, grid.sgen_p, load_feeder, pv_feeder, n_feeders), feeders),
        "feeder_max_line_loading_pct": (
            np.vstack([res.line_loading[line_feeder == f].max(0) for f in range(n_feeders)]), feeders),
        "feeder_min_vm_pu": (np.vstack([res.vm_pu[bus_feeder == f].min(0) for f in range(n_feeders)]), feeders),
        "exogenous": _exogenous(index, grid.sgen_p),
    }
    signals = {}
    with _stage(timings, "write"):
        for name, (vals, columns) in values.items():
            kind, unit = SIGNALS[name]
            path = folder / "signals" / f"{name}.parquet"
            digest = write_signal(path, vals, columns, kind, index)
            signals[name] = {"unit": unit, "kind": kind, "shape": [steps, len(columns)],
                             "resolution": RESOLUTION[kind], "hash": digest, "bytes": path.stat().st_size}
        for name, table in elements.items():
            table.to_parquet(folder / "elements" / f"{name}.parquet")

    return _card(spec, recipe, grid, input_hash, source, elements, fleet, ev_kw, reasons, signals, pf)


def _card(spec, recipe, grid, input_hash, source, elements, fleet, ev_kw, reasons, signals, pf) -> dict:
    net = grid.net
    load_feeder, pv_feeder = elements["loads"].feeder.values, elements["pv"].feeder.values
    return {
        "id": spec.id,
        "status": "failed" if reasons else "ok",
        "reasons": reasons,
        "recipe": {"network": spec.network, "ev_share": spec.ev_share, "seed": spec.seed, "file": recipe.raw},
        "simbench_code": grid.simbench_code,
        "source": grid.source if source == "simbench" else f"GRIDFORM data folder: {grid.source}",
        "source_kind": source,
        "input_hash": input_hash,
        "grid": {"buses": len(net.bus), "lines": len(net.line), "loads": len(net.load), "pv": len(net.sgen),
                 "trafo_kva": _trafo_kva(net),
                 "feeders": int(elements["buses"].feeder.max()) + 1,
                 "unassigned_loads": int((load_feeder < 0).sum()), "unassigned_pv": int((pv_feeder < 0).sum())},
        "ev": {"assumptions": dict(recipe.ev), "share": spec.ev_share, "seed": spec.seed, "homes": int(fleet.n),
               "energy_wanted_kwh": float(fleet.energy_kwh.sum()),
               "energy_delivered_kwh": float(ev_kw.sum() * scenario.STEP_H)},
        "signals": signals,
        "powerflow": dict(pf, tolerances={"vm_pu": VM_TOL_PU, "loading_pct": LOADING_TOL_PCT}),
        "split": dict(recipe.split),
        "measure_defaults": dict(recipe.measure),
        "versions": _versions(),
        "limits_known": _limits(source, load_feeder, pv_feeder),
    }


def _gate(converged: np.ndarray, v: dict) -> list[str]:
    reasons = []
    if not converged.all():
        reasons.append(f"fast power flow did not converge in {int((~converged).sum())} steps")
    if v["fast_not_converged"]:
        reasons.append(f"fast power flow did not converge in {v['fast_not_converged']} validation steps")
    if v["pandapower_failed"]:
        reasons.append(f"pandapower failed in {v['pandapower_failed']} validation steps")
    if v["steps_checked"] < VALIDATION_STEPS + 1:
        reasons.append(f"only {v['steps_checked']} validation steps checked")
    if not v["max_abs_diff_vm_pu"] < VM_TOL_PU:
        reasons.append(f"max_abs_diff_vm_pu {v['max_abs_diff_vm_pu']:.3g} >= {VM_TOL_PU:g}")
    for key in ("max_abs_diff_line_loading_pct", "max_abs_diff_trafo_loading_pct"):
        if not v[key] < LOADING_TOL_PCT:
            reasons.append(f"{key} {v[key]:.3g} >= {LOADING_TOL_PCT:g}")
    return reasons


def _trafo_kva(net) -> float:
    """Installed transformer rating in kVA: sn_mva times the number of parallel units, summed."""
    return float((net.trafo.sn_mva * net.trafo.parallel).sum() * 1000)


def _feeder_p_kw(load_p, sgen_p, load_feeder, pv_feeder, n_feeders) -> np.ndarray:
    """Net active power per feeder (kW): loads (EV included) minus every PV unit on the feeder's buses."""
    out = np.zeros((n_feeders, load_p.shape[1]))
    on = load_feeder >= 0
    np.add.at(out, load_feeder[on], load_p[on])
    on = pv_feeder >= 0
    np.add.at(out, pv_feeder[on], -sgen_p[on])
    return out * 1000


def _line_feeder(net, bus_feeder: pd.Series) -> np.ndarray:
    """Feeder of each line: its buses' feeder; the line leaving the busbar belongs to its feeder; -1 otherwise."""
    a = bus_feeder[net.line.from_bus].values
    b = bus_feeder[net.line.to_bus].values
    return np.where(a == b, a, np.where(np.minimum(a, b) == -1, np.maximum(a, b), -1))


def _elements(net, fleet) -> dict[str, pd.DataFrame]:
    feeder = topology.feeder_of_bus(net)
    has_ev = np.zeros(len(net.load), dtype=bool)
    has_ev[fleet.home] = True
    _, meter_row = topology.pv_load_map(net)
    meter_load = np.where(meter_row >= 0, net.load.index.values[np.maximum(meter_row, 0)], -1)
    ids = lambda table: table.index.astype(str)  # noqa: E731
    loads = pd.DataFrame({
        "id": ids(net.load), "bus": net.load.bus.values, "feeder": feeder[net.load.bus].values,
        "category": topology.load_category(net).values, "profile": net.load.profile.astype(str).values,
        "p_rated_kw": net.load.p_mw.values * 1000, "has_ev": has_ev, "name": net.load.name.astype(str).values,
    }, index=net.load.index)
    buses = pd.DataFrame({"id": ids(net.bus), "feeder": feeder[net.bus.index].values, "vn_kv": net.bus.vn_kv.values,
                          "name": net.bus.name.astype(str).values}, index=net.bus.index)
    lines = pd.DataFrame({"id": ids(net.line), "from_bus": net.line.from_bus.values, "to_bus": net.line.to_bus.values,
                          "feeder": _line_feeder(net, feeder), "name": net.line.name.astype(str).values},
                         index=net.line.index)
    pv = pd.DataFrame({"id": ids(net.sgen), "bus": net.sgen.bus.values, "feeder": feeder[net.sgen.bus].values,
                       "p_rated_kw": net.sgen.p_mw.values * 1000, "meter_load": meter_load,
                       "name": net.sgen.name.astype(str).values}, index=net.sgen.index)
    return {"loads": loads, "buses": buses, "lines": lines, "pv": pv}


def _exogenous(index: pd.DatetimeIndex, sgen_p: np.ndarray):
    angle = 2 * np.pi * (np.arange(len(index)) % DAY) / DAY
    pv = sgen_p.sum(0)
    pv_shape = pv / pv.max() if len(sgen_p) and pv.max() > 0 else np.zeros(len(index))
    holiday = index.normalize().isin(HOLIDAYS_2016).astype(float)
    values = np.vstack([np.sin(angle), np.cos(angle), index.dayofweek.values.astype(float), holiday, pv_shape])
    return values, ["tod_sin", "tod_cos", "weekday", "holiday", "pv_shape"]


def _input_hash(grid) -> str:
    h = hashlib.sha256()
    for arr in (grid.load_p, grid.load_q, grid.sgen_p):
        h.update(np.ascontiguousarray(arr, dtype="<f8").tobytes(order="C"))
    return h.hexdigest()


def _versions() -> dict:
    out = {"python": platform.python_version()}
    out.update({key: importlib.metadata.version(dist) for key, dist in _VERSIONS.items()})
    return out


def _limits(source: str, load_feeder, pv_feeder) -> list[str]:
    limits = [
        "DST ignored; SimBench 2016 calendar",
        "SimBench has no weather data; exogenous pv_shape is the normalised SimBench PV profile, "
        "an irradiance proxy only",
        "EV charging is uncontrolled (charge at full power from arrival); EV assumptions are stated "
        "assumptions, not measured behaviour",
        "EV sessions still running at the end of the year are cut off, so delivered energy can be "
        "slightly below wanted energy",
        "Validation against pandapower covers sampled steps only (40 seeded + the peak transformer step); "
        "convergence is checked for every step",
        "Holidays are German national holidays only (no regional ones)",
        "Measured view (noise, resolution, missing data) is not stored; it is applied when a dataset is read",
    ]
    if (load_feeder < 0).any() or (pv_feeder < 0).any():
        limits.append("Loads/PV on the transformer LV busbar belong to no feeder and are missing from feeder "
                      "aggregates (see grid.unassigned_loads / unassigned_pv)")
    limits.append(f"Built from source '{source}' (see source_kind); hashes are comparable only with builds "
                  "from the same source (GRIDFORM stores its profiles quantised)")
    return limits


# --- card -------------------------------------------------------------------------------------------------

def _read_card(folder: Path) -> dict:
    return json.loads((folder / "card.json").read_text(encoding="utf-8"))


def _write_card(folder: Path, card: dict) -> None:
    (folder / "card.json").write_bytes((json.dumps(card, indent=2) + "\n").encode("utf-8"))
    (folder / "card.md").write_bytes(_render(card).encode("utf-8"))


def _render(card: dict) -> str:
    g, ev, pf = card["grid"], card["ev"], card["powerflow"]
    lines = [
        f"# Data card: {card['id']}", "",
        f"- Status: **{card['status']}**" + ("".join(f"\n  - {r}" for r in card["reasons"])),
        f"- SimBench code: {card['simbench_code']}",
        f"- Source: {card['source']}",
        f"- Input hash (sha256 of load P, load Q, PV P): `{card['input_hash']}`",
        f"- Recipe: network {card['recipe']['network']}, EV share {card['recipe']['ev_share']}, "
        f"seed {card['recipe']['seed']}", "",
        "## Grid", "",
        f"{g['buses']} buses, {g['lines']} lines, {g['loads']} loads, {g['pv']} PV units, "
        f"transformer {g['trafo_kva']:g} kVA, {g['feeders']} feeders "
        f"({g['unassigned_loads']} loads and {g['unassigned_pv']} PV units on the busbar, in no feeder).", "",
        "## EV (assumptions, uncontrolled charging)", "",
        f"{ev['homes']} EV homes; energy wanted {ev['energy_wanted_kwh']:.1f} kWh, "
        f"delivered {ev['energy_delivered_kwh']:.1f} kWh.", "",
        "| assumption | value |", "|---|---|",
        *[f"| {k} | {v} |" for k, v in ev["assumptions"].items()], "",
        "## Signals", "",
        "| name | unit | shape (time x element) | resolution | bytes | sha256 |", "|---|---|---|---|---|---|",
        *[f"| {n} | {s['unit']} | {s['shape'][0]} x {s['shape'][1]} | {s['resolution']:g} | {s['bytes']} "
          f"| `{s['hash'][:16]}…` |" for n, s in card["signals"].items()], "",
        "## Power flow", "",
        _render_powerflow(pf), "",
        "## Split (days of 2016)", "",
        *[f"- {k}: {v[0]}-{v[1]}" for k, v in card["split"].items()], "",
        "## Measured-view defaults (assumptions)", "",
        *[f"- {k}: {v}" for k, v in card["measure_defaults"].items()], "",
        "## Versions", "",
        ", ".join(f"{k} {v}" for k, v in card["versions"].items()), "",
        "## Known limits", "",
        *[f"- {x}" for x in card["limits_known"]], "",
    ]
    return "\n".join(lines)


def _render_powerflow(pf: dict) -> str:
    val = pf["validation"]
    if val is None:
        return f"The power flow could not be solved; nothing was validated (all {pf['steps']} steps unsolved)."
    tol = pf["tolerances"]
    return (f"All {pf['steps']} steps converged: {pf['converged_all']}. Validation vs pandapower on "
            f"{val['steps_checked']} steps: max |dV| {val['max_abs_diff_vm_pu']:.2e} p.u. (limit {tol['vm_pu']:g}), "
            f"max |d line loading| {val['max_abs_diff_line_loading_pct']:.2e} %-points, max |d trafo loading| "
            f"{val['max_abs_diff_trafo_loading_pct']:.2e} %-points (limit {tol['loading_pct']:g}), "
            f"pandapower failed {val['pandapower_failed']}.")
