"""Check that the simbench-package source gives the same grids as GRIDFORM's prepared files (spec item 1 gate).

Usage: python scripts/check_sources.py

For each of the six networks, loads the grid from both sources (`bridge.load(..., source=)`) and checks:
  (i)   element names, order, buses, profiles and rated values are identical (buses, lines, loads, PV,
        transformer); impedance parameters agree to 1e-12 relative (last-digit differences are printed as notes);
  (ii)  every profile GRIDFORM stores equals the SimBench factor profile after quantising the SimBench factors
        with GRIDFORM's own `lo`/`step` (GRIDFORM keeps profiles as uint16 codes), to 1e-9;
  (iii) the unquantised max abs difference per network, and how many profiles exceed half their step;
  (iv)  fast power-flow voltages on the first 96 steps from both sources, max abs difference reported;
  (v)   the final per-element arrays `load_p`, `load_q`, `sgen_p`, row by row: each element of the simbench
        source within `|rating| x step / 2` of GRIDFORM's (its quantisation bound), so a wrong row order fails;
        ext_grid `vm_pu`/`va_degree`, transformer tap fields and load ZIP (`const_*`) and `scaling` columns equal;
  (vi)  both nets solved with the SAME injections (GRIDFORM's arrays) on the first 96 steps: max |dvm| <= 1e-9 p.u.
Exit 1 if (i), (ii), (v) or (vi) fails for any network; (iii) and (iv) are reported, not gated.
Skips with a message (exit 0) when GRIDFORM_DATA is not available.
"""
from __future__ import annotations

import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")

from gridsense import bridge, powerflow  # noqa: E402

TOL = 1e-9
SAME_INJECTION_TOL_PU = 1e-9
STEPS = 96
TAP_FIELDS = ("tap_side", "tap_neutral", "tap_min", "tap_max", "tap_pos", "shift_degree", "tap_changer_type",
              "tap_phase_shifter")


def _structure(net) -> dict[str, tuple[list, list]]:
    """Per element kind: (identity and rated values, compared exactly; impedance parameters, compared to 1e-12)."""
    bus_name = net.bus.name
    line, load, sgen, trafo = net.line, net.load, net.sgen, net.trafo
    return {
        "bus": (list(zip(net.bus.name, net.bus.vn_kv)), [()] * len(net.bus)),
        "line": (list(zip(line.name, bus_name[line.from_bus].values, bus_name[line.to_bus].values, line.max_i_ka)),
                 list(zip(line.length_km, line.r_ohm_per_km, line.x_ohm_per_km, line.c_nf_per_km))),
        "load": (list(zip(load.name, bus_name[load.bus].values, load.profile, load.p_mw, load.q_mvar)),
                 [()] * len(load)),
        "sgen": (list(zip(sgen.name, bus_name[sgen.bus].values, sgen.p_mw, sgen.q_mvar)), [()] * len(sgen)),
        "trafo": (list(zip(trafo.name, trafo.sn_mva, trafo.vn_hv_kv, trafo.vn_lv_kv, trafo.tap_pos)),
                  list(zip(trafo.vk_percent, trafo.vkr_percent, trafo.pfe_kw, trafo.i0_percent,
                           trafo.tap_step_percent))),
    }


def _structure_diffs(a, b) -> tuple[list[str], list[str]]:
    """(failures, notes): exact identity/rating differences fail; parameters within 1e-12 relative are notes."""
    fails, notes = [], []
    sa, sb_ = _structure(a), _structure(b)
    for kind in sa:
        (ida, para), (idb, parb) = sa[kind], sb_[kind]
        if len(ida) != len(idb):
            fails.append(f"{kind}: {len(ida)} vs {len(idb)} elements")
            continue
        bad = [k for k, (x, y) in enumerate(zip(ida, idb)) if x != y]
        if bad:
            fails.append(f"{kind}: {len(bad)} rows differ, first {ida[bad[0]]} vs {idb[bad[0]]}")
        for k, (x, y) in enumerate(zip(para, parb)):
            if x != y:
                rel = max(abs(u - v) / max(abs(u), abs(v)) for u, v in zip(x, y) if u != v)
                (notes if rel <= 1e-12 else fails).append(
                    f"{kind} {ida[k][0]}: parameters {x} vs {y} (max relative difference {rel:.1e})")
    return fails, notes


def _same(x, y) -> bool:
    """Equal, or both missing (None/NaN)."""
    missing = lambda v: v is None or (isinstance(v, float) and np.isnan(v))  # noqa: E731
    return (missing(x) and missing(y)) or x == y


def _field_diffs(a, b) -> list[str]:
    """ext_grid voltage, transformer tap fields and load ZIP/scaling columns, compared exactly."""
    out = []
    for table, cols in (("ext_grid", ("vm_pu", "va_degree")), ("trafo", TAP_FIELDS),
                        ("load", [c for c in a.load.columns if c.startswith("const_")] + ["scaling"])):
        for col in cols:
            ta, tb = a[table], b[table]
            if col not in ta.columns and col not in tb.columns:
                continue
            if col not in ta.columns or col not in tb.columns:
                out.append(f"{table}.{col} present in one source only")
                continue
            bad = [k for k, (x, y) in enumerate(zip(ta[col].tolist(), tb[col].tolist())) if not _same(x, y)]
            if bad:
                out.append(f"{table}.{col}: {len(bad)} rows differ, first {ta[col].iloc[bad[0]]!r} vs "
                           f"{tb[col].iloc[bad[0]]!r}")
    return out


def _row_diffs(sim, gf, steps: dict, sgen_profile: dict) -> list[str]:
    """Each element's row of load_p/load_q/sgen_p within its quantisation bound |rating| x step / 2."""
    net, out = gf.net, []
    for name, x, y, half in (
            ("load_p", sim.load_p, gf.load_p,
             [steps[f"{p}_pload"] * abs(r) / 2 for p, r in zip(net.load.profile, net.load.p_mw)]),
            ("load_q", sim.load_q, gf.load_q,
             [steps[f"{p}_qload"] * abs(r) / 2 for p, r in zip(net.load.profile, net.load.q_mvar)]),
            ("sgen_p", sim.sgen_p, gf.sgen_p,
             [steps[sgen_profile[n]] * abs(r) / 2 for n, r in zip(net.sgen.name, net.sgen.p_mw)])):
        if x.shape != y.shape:
            out.append(f"{name}: shape {x.shape} vs {y.shape}")
            continue
        worst = np.abs(x - y).max(1) if x.size else np.zeros(0)
        bad = np.flatnonzero(worst > np.array(half) * (1 + TOL) + 1e-12)
        if len(bad):
            k = bad[0]
            out.append(f"{name}: {len(bad)} of {len(worst)} rows outside their quantisation bound, first row {k} "
                       f"max|diff| {worst[k]:.3e} > {half[k]:.3e} MW")
    return out


def _factor_profiles(code: str) -> dict[str, np.ndarray]:
    """SimBench factor profiles by GRIDFORM's names: '<profile>_pload'/'_qload' for loads, '<PV>' for PV."""
    import simbench as sb
    src = sb.get_simbench_net(code)
    out = {c: src.profiles["load"][c].to_numpy(float) for c in src.profiles["load"].columns if c != "time"}
    out.update({c: src.profiles["renewables"][c].to_numpy(float)
                for c in src.profiles["renewables"].columns if c != "time"})
    return out


def check(network_id: str, data_dir) -> bool:
    stem, code = bridge.NETWORKS[network_id]
    sim = bridge.load(network_id, source="simbench")
    gf = bridge.load(network_id, source="gridform", data_dir=data_dir)

    diffs, notes = _structure_diffs(sim.net, gf.net)
    sgen_prof_sim = list(sim.net.sgen.profile)
    with np.load(data_dir / f"{stem}.year.npz", allow_pickle=False) as d:
        names, codes, lo, step = d["names"].tolist(), d["codes"], d["lo"], d["step"]
        sgen_profile = dict(zip(d["sgen_names"].tolist(), d["sgen_profiles"].tolist()))
        sgen_prof_gf = [sgen_profile[n] for n in gf.net.sgen.name]
    if sgen_prof_sim != sgen_prof_gf:
        diffs.append(f"sgen profiles differ: {sgen_prof_sim[:3]} vs {sgen_prof_gf[:3]}")
    ok_structure = not diffs

    factors = _factor_profiles(code)
    missing = [n for n in names if n not in factors]
    worst_q, worst_raw, worst_ratio, n_raw_over = 0.0, 0.0, 0.0, 0
    for k, name in enumerate(names):
        if name in missing:
            continue
        f = factors[name]
        if len(f) != codes.shape[1]:
            diffs.append(f"profile {name}: {len(f)} vs {codes.shape[1]} steps")
            continue
        stored = lo[k] + codes[k] * step[k]
        q = lo[k] + np.clip(np.round((f - lo[k]) / step[k]), 0, np.iinfo(np.uint16).max) * step[k]
        worst_q = max(worst_q, float(np.max(np.abs(q - stored))))
        raw = float(np.max(np.abs(f - stored)))
        worst_raw = max(worst_raw, raw)
        worst_ratio = max(worst_ratio, raw / (step[k] / 2))
        n_raw_over += raw > step[k] / 2 + TOL
    if missing:
        diffs.append(f"{len(missing)} GRIDFORM profiles not in SimBench, first {missing[0]}")
    ok_profiles = not missing and worst_q <= TOL and not any(d.startswith("profile ") for d in diffs)

    vm = [powerflow.FastPowerFlow(g.net).run(g.load_p[:, :STEPS], g.load_q[:, :STEPS], g.sgen_p[:, :STEPS])
          for g in (sim, gf)]
    vm_diff = float(np.max(np.abs(vm[0].vm_pu - vm[1].vm_pu))) if vm[0].vm_pu.shape == vm[1].vm_pu.shape \
        else float("nan")
    conv = bool(vm[0].converged.all() and vm[1].converged.all())

    gated = _row_diffs(sim, gf, dict(zip(names, step)), sgen_profile) + _field_diffs(sim.net, gf.net)
    same = [powerflow.FastPowerFlow(g.net).run(gf.load_p[:, :STEPS], gf.load_q[:, :STEPS], gf.sgen_p[:, :STEPS])
            for g in (sim, gf)]
    same_ok = same[0].vm_pu.shape == same[1].vm_pu.shape and bool(same[0].converged.all() and same[1].converged.all())
    same_diff = float(np.max(np.abs(same[0].vm_pu - same[1].vm_pu))) if same_ok else float("nan")
    if not (same_ok and same_diff <= SAME_INJECTION_TOL_PU):
        gated.append(f"same-injection vm max|diff| {same_diff:.2e} p.u. (limit {SAME_INJECTION_TOL_PU:.0e}, "
                     f"all converged and same shape: {same_ok})")
    diffs += gated

    verdict = "PASS" if ok_structure and ok_profiles and not gated else "FAIL"
    print(f"{network_id:12s} {verdict}  (i) structure {'same' if ok_structure else 'DIFFERS'}  "
          f"(ii) quantised max|diff| {worst_q:.1e} over {len(names)} profiles  "
          f"(iii) raw max|diff| {worst_raw:.2e} (largest share of its step/2 {worst_ratio:.3f}, "
          f"{n_raw_over} profiles above step/2)  (iv) vm max|diff| {vm_diff:.2e} p.u. on {STEPS} steps, "
          f"converged {conv}  (v) rows and fields {'same' if not gated else 'see below'}  "
          f"(vi) same-injection vm max|diff| {same_diff:.2e} p.u.")
    for line in diffs:
        print(f"    - FAIL: {line}")
    for line in notes:
        print(f"    - note: {line}")
    return verdict == "PASS"


def main() -> int:
    data_dir = bridge.gridform_data_dir()
    if data_dir is None:
        print("SKIPPED: GRIDFORM_DATA is not set or does not exist; nothing to compare the simbench source with.")
        return 0
    print(f"simbench source vs GRIDFORM files in {data_dir}")
    results = {nid: check(nid, data_dir) for nid in bridge.NETWORKS}
    failed = [n for n, ok in results.items() if not ok]
    print(f"summary: {len(results) - len(failed)}/{len(results)} networks pass (i)+(ii)+(v)+(vi)"
          + (f"; FAILED: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
