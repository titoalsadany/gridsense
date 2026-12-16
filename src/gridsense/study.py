"""One reproducible study: data -> forecast -> risk -> anomalies -> smart charging -> verified results."""
from __future__ import annotations

import json
import time
import tomllib
from pathlib import Path

import numpy as np

from . import anomaly, bridge, charging, forecast, powerflow, scenario

DAY = 96


def run(config_path: str | Path, out_root: str | Path = "results") -> dict:
    cfg = tomllib.loads(Path(config_path).read_text())
    out = Path(out_root) / cfg["name"]
    t0 = time.time()
    seed = cfg["seed"]
    lim = dict(cfg["limits"], alarm_trafo_loading_pct=cfg["risk"]["alarm_trafo_loading_pct"])

    grid = bridge.load(cfg["network"])
    scenario.refuse_double_count(cfg["network"], grid.net, cfg["ev"]["ev_share"])
    out.mkdir(parents=True, exist_ok=True)   # only after the refusal: a refused study leaves no folder
    fpf = powerflow.FastPowerFlow(grid.net)
    lv = grid.net.bus.vn_kv.values < 1.0   # voltages are judged on the low-voltage buses only
    steps, n_days = grid.steps, grid.steps // DAY
    households = np.flatnonzero(grid.net.load.profile.astype(str).str.startswith("H0").values)
    fleet = scenario.make_fleet(households, n_days, cfg["ev"], seed)
    base_kw = (grid.load_p.sum(0) - grid.sgen_p.sum(0)) * 1000

    def solve(ev_kw):
        lp = grid.load_p + scenario.ev_to_loads(fleet, ev_kw, len(grid.net.load))
        return fpf.run(lp, grid.load_q, grid.sgen_p), lp

    # 1. Data: today's grid and the grid with uncontrolled EV charging, every quarter-hour of the year.
    base_res = fpf.run(grid.load_p, grid.load_q, grid.sgen_p)
    ev_unc = scenario.uncontrolled(fleet, steps)
    unc_res, unc_lp = solve(ev_unc)
    check_steps = np.random.default_rng(seed).choice(steps, 40, replace=False).tolist() + [int(unc_res.trafo_loading[0].argmax())]
    validation = powerflow.validate(fpf, unc_lp, grid.load_q, grid.sgen_p, check_steps)

    trafo = unc_res.trafo_loading.max(0)
    split = (cfg["forecast"]["train_until_day"] * DAY, cfg["forecast"]["validate_until_day"] * DAY)

    # 2. Forecasting and 3. risk (warnings) on transformer loading.
    fc, risk = {}, {}
    for h in cfg["forecast"]["horizons_steps"]:
        r = forecast.evaluate(trafo, h, split, seed)
        fc[f"{h * 15}min"] = r["metrics"]
        thr = cfg["risk"]["alarm_trafo_loading_pct"]
        risk[f"{h * 15}min"] = {"point_forecast": forecast.event_scores(r["truth"], r["preds"]["gradient_boosting"], thr, h),
                                "pseudo_worst_case_q95": forecast.event_scores(r["truth"], r["upper"], thr, h),
                                "persistence": forecast.event_scores(r["truth"], r["preds"]["persistence"], thr, h)}
        if h == 4:
            hour = r

    # 4. Anomalies on smart-meter net power (kW per home, EV included).
    meters = (unc_lp - _sgen_per_load(grid)) * 1000
    pv_shape = grid.sgen_p.sum(0) / max(grid.sgen_p.sum(0).max(), 1e-9) if len(grid.net.sgen) else np.zeros(steps)
    test_days = np.arange(cfg["forecast"]["validate_until_day"], n_days)
    # Detectors learn "normal" from the 28 days just before the test period (known at that time),
    # so the season matches; the same window length as the pseudo-worst-case method (D = 28).
    train_days = np.arange(cfg["forecast"]["validate_until_day"] - 28, cfg["forecast"]["validate_until_day"])
    corrupted, labels = anomaly.inject(meters, pv_shape, test_days, cfg["anomaly"]["rate"], seed)
    anom = anomaly.fit_detect(anomaly.day_features(corrupted), labels, train_days, test_days,
                              cfg["anomaly"]["contamination"], seed)

    # 5. Smart charging, verified by the power flow.
    ev_smart, unmet = charging.schedule(fleet, base_kw, steps)
    ev_perfect, unmet_p = charging.schedule(fleet, base_kw, steps, perfect=True)
    smart_res, _ = solve(ev_smart)
    perfect_res, _ = solve(ev_perfect)
    wanted = float(fleet.energy_kwh.sum())
    charging_table = {name: _ops(res, lim, ev, wanted, um, lv) for name, res, ev, um in [
        ("today_no_ev", base_res, np.zeros((1, steps)), 0.0),
        ("uncontrolled", unc_res, ev_unc, 0.0),
        ("smart_forecast", smart_res, ev_smart, unmet),
        ("smart_perfect_information", perfect_res, ev_perfect, unmet_p)]}

    result = {
        "study": cfg["name"], "network": grid.network_id, "simbench_code": grid.simbench_code, "data_source": grid.source,
        "grid": {"buses": len(grid.net.bus), "lines": len(grid.net.line), "loads": len(grid.net.load),
                 "pv_units": len(grid.net.sgen), "trafo_kva": float(grid.net.trafo.sn_mva.sum() * 1000)},
        "evs": fleet.n, "ev_energy_wanted_kwh": wanted,
        "powerflow": {"steps_per_run": steps, "fast_solver_converged_all": bool(unc_res.converged.all()),
                      "validation_vs_pandapower": validation},
        "forecast": fc, "risk_warnings": risk, "anomaly_detection": anom, "charging": charging_table,
        "config": cfg, "runtime_s": round(time.time() - t0, 1),
    }
    (out / "metrics.json").write_text(json.dumps(result, indent=2, default=_json))
    _figures(out, hour, trafo, unc_res, smart_res, base_res, lim, split, lv)
    _report(out, result)
    return result


def _sgen_per_load(grid):
    """Existing PV assigned to the load at the same bus, so meters show net power."""
    out = np.zeros_like(grid.load_p)
    load_bus = grid.net.load.bus.values
    for k, bus in enumerate(grid.net.sgen.bus.values):
        rows = np.flatnonzero(load_bus == bus)
        if len(rows):
            out[rows[0]] += grid.sgen_p[k]
    return out


def _ops(res, lim, ev_kw, wanted, unmet, lv):
    trafo = res.trafo_loading.max(0)
    vmin = res.vm_pu[lv].min(0)
    line = res.line_loading.max(0)
    alarm = trafo > lim.get("alarm_trafo_loading_pct", 1e9)
    bad = (trafo > lim["max_trafo_loading_pct"]) | (vmin < lim["min_voltage_pu"]) | (line > lim["max_line_loading_pct"])
    delivered = float(ev_kw.sum() * scenario.STEP_H)
    return {"peak_trafo_loading_pct": float(trafo.max()), "min_voltage_pu": float(vmin.min()),
            "peak_line_loading_pct": float(line.max()), "hours_trafo_over_limit": float((trafo > lim["max_trafo_loading_pct"]).sum() / 4),
            "hours_trafo_above_alarm": float(alarm.sum() / 4), "hours_voltage_below_limit": float((vmin < lim["min_voltage_pu"]).sum() / 4),
            "hours_any_violation": float(bad.sum() / 4), "ev_energy_delivered_kwh": delivered,
            "ev_energy_unmet_kwh": float(unmet) if wanted else 0.0, "all_steps_converged": bool(res.converged.all())}


def _json(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def _figures(out, hour, trafo, unc, smart, base, lim, split, lv):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, teal, coral, amber, grey = "#0E1A1C", "#0F9C80", "#C9473A", "#B87A0B", "#9AA8A6"
    test = hour["test_index"]
    worst = int(np.argmax(trafo[split[1]:])) + split[1]
    a = max(test[0], worst - 2 * DAY); b = a + 4 * DAY
    sel = (test + 4 >= a) & (test + 4 < b)
    x = (test[sel] + 4 - a) / 4
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.plot(x, hour["truth"][sel], color=ink, lw=1.4, label="actual")
    ax.plot(x, hour["preds"]["gradient_boosting"][sel], color=teal, lw=1.2, label="1 h forecast (gradient boosting)")
    ax.plot(x, hour["preds"]["persistence"][sel], color=grey, lw=1, ls="--", label="persistence")
    ax.plot(x, hour["upper"][sel], color=amber, lw=1, label="pseudo-worst-case (q95)")
    ax.axhline(lim["alarm_trafo_loading_pct"], color=coral, ls=":", lw=1.2, label="alarm level")
    ax.set_xlabel("hours"); ax.set_ylabel("transformer loading %"); ax.legend(fontsize=8, ncol=3, frameon=False)
    ax.set_title("Transformer loading: 1-hour-ahead forecast on unseen test days", fontsize=11, loc="left")
    fig.tight_layout(); fig.savefig(out / "forecast.png", dpi=130); plt.close(fig)

    s = slice(worst - DAY // 2, worst + DAY)
    xx = np.arange(s.stop - s.start) / 4
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for res, c, n in [(base, grey, "today, no EVs"), (unc, coral, "uncontrolled charging"), (smart, teal, "smart charging (forecast)")]:
        axs[0].plot(xx, res.trafo_loading.max(0)[s], color=c, lw=1.4, label=n)
        axs[1].plot(xx, res.vm_pu[lv].min(0)[s], color=c, lw=1.4, label=n)
    axs[0].axhline(lim["alarm_trafo_loading_pct"], color=coral, ls=":"); axs[1].axhline(lim["min_voltage_pu"], color=coral, ls=":")
    axs[0].set_title("Transformer loading %", fontsize=10, loc="left"); axs[1].set_title("Lowest voltage in the grid (p.u.)", fontsize=10, loc="left")
    for ax in axs: ax.set_xlabel("hours, window around the worst quarter-hour of the test period")
    axs[0].legend(fontsize=8, frameon=False)
    fig.tight_layout(); fig.savefig(out / "charging.png", dpi=130); plt.close(fig)


def _report(out, r):
    c = r["charging"]
    lines = [f"# GridSense study: {r['study']}", "",
             f"Network: SimBench {r['simbench_code']} ({r['grid']['loads']} homes, {r['grid']['trafo_kva']:.0f} kVA). "
             f"EVs: {r['evs']}. Full year, 15-minute steps. Runtime {r['runtime_s']} s.", "",
             "## Power flow check", "", f"Fast solver vs pandapower on {r['powerflow']['validation_vs_pandapower']['steps_checked']} steps: "
             f"max voltage difference {r['powerflow']['validation_vs_pandapower']['max_abs_diff_vm_pu']:.1e} p.u.", "",
             "## Forecast (test: Nov-Dec, unseen)", "", "| horizon | persistence MAE | weekly MAE | gradient boosting MAE | q95 coverage |", "|---|---|---|---|---|"]
    for h, m in r["forecast"].items():
        lines.append(f"| {h} | {m['persistence']['mae']:.2f} | {m['seasonal_week']['mae']:.2f} | {m['gradient_boosting']['mae']:.2f} | {m['pseudo_worst_case_q95']['coverage']:.1%} |")
    lines += ["", "## Smart charging (verified by power flow)", "", "| case | peak trafo % | min V p.u. | hours above alarm | hours with a violation | EV energy unmet kWh |", "|---|---|---|---|---|---|"]
    for k, v in c.items():
        lines.append(f"| {k} | {v['peak_trafo_loading_pct']:.1f} | {v['min_voltage_pu']:.4f} | {v['hours_trafo_above_alarm']:.1f} | {v['hours_any_violation']:.1f} | {v['ev_energy_unmet_kwh']:.1f} |")
    lines += ["", "## Warnings 1 hour ahead (alarm level: transformer above the configured %)", "", "| method | events | warned | precision | recall | median lead min |", "|---|---|---|---|---|---|"]
    for k, v in r["risk_warnings"]["60min"].items():
        f = lambda x: "-" if x is None else f"{x:.2f}"
        lines.append(f"| {k} | {v['events']} | {v['events_warned']} | {f(v['precision'])} | {f(v['recall'])} | {f(v['median_lead_minutes'])} |")
    lines += ["", "## Anomaly detection (injected faults, test period)", "", "| detector | precision | recall | F1 | false alarms |", "|---|---|---|---|---|"]
    for k, a in r["anomaly_detection"].items():
        lines.append(f"| {k} | {a['precision']:.2f} | {a['recall']:.2f} | {a['f1']:.2f} | {a['false_alarm_rate']:.2%} |")
    lines += ["",
              "![forecast](forecast.png)", "", "![charging](charging.png)", ""]
    (out / "report.md").write_text("\n".join(lines))
