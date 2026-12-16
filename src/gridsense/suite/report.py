"""Forecast study report: report.md (README.md for a WPuQ study, spec Outputs; verdict first) and calibration.png,
both read from the runner's result only.

Every number shown is a value of the result dict (metrics.json) at 4 significant digits; text values such as
"n/a (0 events)" are printed as they are, never turned into numbers.
"""
from __future__ import annotations

from pathlib import Path

from gridsense.suite.scoring import PWCF

PWCF_LINE = ("PWCF row: the published PWCF rule (thesis 2025, §4.2.1, Eqs. 4.1-4.17); rows at horizons above 1 step apply it "
             "beyond its 1-step definition")
WINDOW_COLUMNS = ("target", "horizon min", "interval min", "model", "level", "success", "margin", "pinball", "CRPS",
                  "offset", "MAE", "RMSE", "events", "recall", "precision", "early", "late", "missed", "onset unknown",
                  "median lead min",
                  "false alarms per 30 d", "feeder wins")
GEN_COLUMNS = ("train", "test", "target", "horizon min", "interval min", "window", "level", "success", "margin",
               f"{PWCF} success", f"{PWCF} margin", "feeders scored", "dropped feeders", "note")
# dataviz reference palette: categorical slots 1-4 in fixed order, neutral ink for the reference
SERIES = ("#257de0", "#f47230", "#00b894", "#f2a600")
MARKERS = ("o", "s", "^", "D")
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def write(out_dir: str | Path, result: dict) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    wpuq = result["config"].get("source") == "wpuq"
    (out / report_name(result)).write_bytes((_wpuq_markdown if wpuq else _markdown)(result).encode("utf-8"))
    _calibration(out / "calibration.png", result)
    if wpuq:
        if result.get("peak_week"):
            _peak_week(out / "peak_week.png", result["peak_week"])
        _heatpump_skill(out / "heatpump_skill.png", result)


def report_name(result: dict) -> str:
    """README.md for a WPuQ study (spec 2026-12-14 Outputs), report.md otherwise."""
    return "README.md" if result["config"].get("source") == "wpuq" else "report.md"


def _fmt(v) -> str:
    if v is None:
        return "-"
    if isinstance(v, str):
        return v
    if isinstance(v, int):
        return str(v)
    return f"{v:.4g}"


def _table(columns, rows) -> list[str]:
    return (["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
            + ["| " + " | ".join(_fmt(c) for c in row) + " |" for row in rows])


def _sort_key(r: dict):
    return r["target"], r["interval_min"], r["horizon_min"]


def _markdown(m: dict) -> str:
    cfg = m["config"]
    lines = [f"# Forecast study: {cfg['study']}", "",
             f"Config hash {m['config_hash']}, runtime {m['runtime_s']} s, seed {cfg.get('seed', 0)}. "
             "Datasets (source): " + ", ".join(f"{k} ({c['source_kind']})" for k, c in m["dataset_cards"].items())
             + ".", "",
             PWCF_LINE, "",
             "How to read this report:", "",
             "- At the 60-min sampling interval every value is the worst value of each hour (the highest 15-min "
             "value, the lowest for v_lower), and the 1 h horizon forecasts the next hour block.",
             f"- Gradient boosting uses at most {m['max_train_rows']} training rows per model: when a fit has more, "
             "a seeded random subsample is kept (the training-rows table lists rows available and used).",
             "- Text values such as \"n/a (0 events)\" or \"n/a (offset infinite: ...)\" mean no number exists; "
             "they are shown as text, never as 0 or 1.",
             "- Early warning: a violation is early when a forecast issued before it began flagged it (median lead "
             "in minutes over early violations), late when only forecasts issued at or after its start flagged it, "
             "missed when never flagged; onset unknown when it starts a series or follows a gap, so its lead "
             "cannot be judged. A false alarm is a run of warnings touching no violation step, counted "
             "per 30 days of scored steps.",
             f"- {PWCF} is the published PWCF rule and has no nominal level. Its row is labelled \"matched\": the other bounds "
             f"are shifted on the validation period until their validation success equals {PWCF}'s (level "
             "\"matched\"). The exceptions are the raw slot rules slot_extreme_28d (the study baseline: the "
             "per-slot maximum, or minimum, of the past 28 days) and slot_extreme_28d_daytype (the same over days "
             "of the target's day type): scored unshifted like the reference and also labelled \"matched\". "
             f"{PWCF}_conformal, slot_extreme_28d_conformal and slot_extreme_28d_daytype_conformal are those rules "
             "shifted on validation.",
             "- Success is the share of test steps where the truth stays inside the bound; margin is the mean unused "
             "headroom on the worst-case side (violated steps count 0).", "",
             "## Verdict", "",
             f"A model beats {PWCF} only if, at the matched level, its test success is at least {PWCF}'s and its "
             "mean margin is strictly smaller. Success and margin are pooled over every feeder and dataset.", ""]
    verdict = []
    for key, v in m["verdict"].items():
        target, horizon, interval, window = key.split("|")
        verdict.append((target, horizon, interval, window, v["reference_success"], v["reference_margin"],
                        v["statement"]))
    lines += _table(("target", "horizon min", "interval min", "window", f"{PWCF} success", f"{PWCF} margin",
                     "statement"), verdict)
    for window in cfg["windows"]:
        rows = sorted((r for r in m["rows"] if r["window"] == window), key=_sort_key)
        lines += ["", f"## Window {window}", "",
                  "Point baselines show MAE and RMSE; bounds show success, margin, pinball and CRPS (CRPS only for "
                  "offset models). Feeder wins: series where the matched bound has success at least and margin "
                  f"below {PWCF}'s.", ""]
        lines += _table(WINDOW_COLUMNS, [_window_row(r) for r in rows])
    lines += ["", "## Generalisation", "",
              "gbm_conformal trained and calibrated on the first dataset, scored on the second without refitting. "
              "Feeders are matched by index; unmatched feeders are dropped and counted.", ""]
    lines += _table(GEN_COLUMNS, [_gen_row(g) for g in m["generalisation"]])
    lines += ["", "## Training rows per fit", ""]
    lines += _table(("target", "horizon min", "interval min", "window", "rows available", "rows used",
                     "validation steps", f"{PWCF} validation success"),
                    [(f["target"], f["horizon_min"], f["interval_min"], f["window"], f["train_rows_available"],
                      f["train_rows_used"], f["validation_steps"], f["reference_validation_success"])
                     for f in m["fits"]])
    lines += ["", "## Calibration", "",
              "Nominal level against observed test success, one dot per target, horizon and interval; "
              f"{PWCF} is shown as its observed success (no nominal level). Rows without a number are not plotted.",
              "", "![calibration](calibration.png)", ""]
    return "\n".join(lines)


def _window_row(r: dict) -> tuple:
    ev = r.get("events")
    keys = ("events", "recall", "precision", "events_early", "events_late", "events_missed", "events_onset_unknown",
            "median_lead_min",
            "false_alarms_per_30d")
    ev_cells = tuple(ev[k] for k in keys) if isinstance(ev, dict) else (ev,) * len(keys)
    wins = r.get("feeder_wins")
    return (r["target"], r["horizon_min"], r["interval_min"], r["model"], r["level"], r.get("success"),
            r.get("margin"), r.get("pinball"), r.get("crps"), r.get("offset"), r.get("mae"), r.get("rmse"),
            *ev_cells, None if wins is None else f"{wins} of {r['n_series']}")


def _gen_row(g: dict) -> tuple:
    feeders = g.get("feeders_scored")
    return (g["train"], g["test"], g["target"], g["horizon_min"], g["interval_min"], g["window"], g.get("level"),
            g.get("success"), g.get("margin"), g.get("reference_success"), g.get("reference_margin"),
            None if feeders is None else ", ".join(feeders), g.get("dropped_feeders"), g.get("skipped", ""))


def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _calibration(path: Path, m: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    levels = sorted(m["config"]["levels"])
    bound = [mo for mo in m["config"]["models"]
             if any(r["model"] == mo and _is_number(r["level"]) for r in m["rows"])]
    windows = m["config"]["windows"]
    fig, axs = plt.subplots(1, len(windows), figsize=(5.2 * len(windows), 4.4), sharey=True, squeeze=False)
    width = 0.8 / max(len(bound), 1)
    ref_x = len(levels)
    for ax, window in zip(axs[0], windows):
        rows = [r for r in m["rows"] if r["window"] == window]
        for i, lv in enumerate(levels):
            ax.hlines(lv, i - 0.45, i + 0.45, colors=INK_2, linestyles="--", linewidth=1, zorder=1)
            for j, mo in enumerate(bound):
                ys = sorted(r["success"] for r in rows if r["model"] == mo and r["level"] == lv
                            and _is_number(r["success"]))
                x0 = i - 0.4 + width * (j + 0.5)
                xs = [x0 + width * 0.3 * ((k % 5) / 4 - 0.5) for k in range(len(ys))]
                ax.scatter(xs, ys, s=36, marker=MARKERS[j % len(MARKERS)], color=SERIES[j % len(SERIES)],
                           edgecolors="white", linewidths=1, zorder=3, label=mo if (i, window) == (0, windows[0])
                           else None)
        ys = sorted(r["success"] for r in rows if r["model"] == PWCF and _is_number(r["success"]))
        xs = [ref_x + 0.3 * ((k % 5) / 4 - 0.5) for k in range(len(ys))]
        ax.scatter(xs, ys, s=36, marker="X", color=INK_2, edgecolors="white", linewidths=1, zorder=3,
                   label=f"{PWCF} (observed only)" if window == windows[0] else None)
        ax.set_xticks(range(len(levels) + 1),
                      [f"nominal {lv}" for lv in levels] + [f"{PWCF}\n(no nominal level)"])
        ax.set_xlim(-0.6, ref_x + 0.6)
        ax.set_title(f"{window} test window", fontsize=10, loc="left", color=INK)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(AXIS)
        ax.tick_params(colors=INK_2, labelsize=8)
    axs[0][0].set_ylabel("observed test success", color=INK_2)
    fig.suptitle("Calibration: dashed line = nominal level; one dot per target, horizon and interval",
                 fontsize=11, x=0.01, ha="left", color=INK)
    fig.legend(loc="lower center", ncol=len(bound) + 1, frameon=False, fontsize=8, labelcolor=INK_2)
    fig.tight_layout(rect=(0, 0.08, 1, 0.97))
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---- WPuQ (spec docs/specs/2026-12-14-district-wpuq-forecasting.md, Scores and Outputs) ----
PEAK_TARGET = "transformer"
HOME_EVENTS_NOTE = "peak events are scored on the transformer only"
PEAK_COLUMNS = ("window", "horizon min", "model", "level", "limit kW", "events", "early", "late", "missed",
                "onset unknown", "median lead min", "false alarms", "false alarms per week")
HP_COLUMNS = ("window", "horizon min", "model", "level", "metric", "part", "n homes", "n effective",
              "median home_total",
              "median home_household", "median difference", "difference q25", "difference q75", "Wilcoxon p")
WIN_COLUMNS = ("target", "window", "horizon min", "winner", "series wins", f"success vs {PWCF}",
               f"margin vs {PWCF}", "win")


def _label(model: str, r: dict) -> str:
    """Model name with its WPuQ label: perfect_weather rows are an upper bound; pwcf above 1 step is beyond its
    definition."""
    if model.endswith("_perfect_weather"):
        return f"{model} (upper bound)"
    if model == PWCF and r["horizon_min"] > r["interval_min"]:
        return f"{PWCF} (beyond definition)"
    return model


def _wpuq_window_row(r: dict) -> tuple:
    """`_window_row` with the WPuQ model label; home-target rows show - in the event columns (one footnote)."""
    row = _window_row(r)
    if r["target"] != PEAK_TARGET:
        i = WINDOW_COLUMNS.index("events")   # every event column up to, not including, feeder wins
        row = (*row[:i], *(None,) * (len(WINDOW_COLUMNS) - i - 1), row[-1])
    return (*row[:3], _label(r["model"], r), *row[4:])


def win_label(row: dict, ref_margin: float) -> str:
    """benchmarks rule: marginal when the win holds on fewer than half the series, or the margin gain is under 1 % of
    pwcf's margin; otherwise clear."""
    if row["feeder_wins"] is not None and row["feeder_wins"] < row["n_series"] / 2:
        return "marginal (few series)"
    if ref_margin - row["margin"] < 0.01 * ref_margin:
        return "marginal (small margin gain)"
    return "clear"


def _wpuq_markdown(m: dict) -> str:
    cfg, card = m["config"], m["dataset_cards"]["wpuq"]
    lines = [f"# Forecast study: {cfg['study']} (WPuQ, measured)", "",
             f"Config hash {m['config_hash']}, runtime {m['runtime_s']} s, seed {cfg.get('seed', 0)}. "
             f"WPuQ build p_kw hash {card['p_kw_hash']}, weather hash {card['weather_hash']}.", "",
             PWCF_LINE, "", "How to read this report:", "",
             "- Windows are the splits of configs/wpuq/split.toml; main (test in the COVID-19 period) is the "
             "headline, precovid is reported beside it. Fits use train, offsets and the matched level use "
             "validation, scores use test only.",
             "- Homes are selected by coverage over the whole calendar years the split touches, including the days of "
             "the last year after the test ends.",
             "- Missing values are never filled: a step whose target, a feature or a model's forecast is NaN is left "
             "out (counts in the last table).",
             f"- {PWCF} rows above 1 step are labelled \"{PWCF} (beyond definition)\": the published PWCF rule is defined for the "
             "next step only. Rows of *_perfect_weather models use the measured weather at the target time and are "
             "labelled \"(upper bound)\": a perfect weather forecast, never the headline.",
             f"- At most {m['max_train_rows']} training rows per GBM fit (seeded subsample).",
             f"- Event columns show - on home-target rows: {HOME_EVENTS_NOTE}.", ""]
    for name, wc in card["windows"].items():
        lines.append(f"- Split {name}: homes {', '.join(wc['homes']) or 'none'}; PV homes (household P net of PV) "
                     f"{', '.join(wc.get('pv_homes', [])) or 'none'}; meters left out by coverage per year: "
                     + "; ".join(f"{y}: {', '.join(v) or 'none'}" for y, v in wc["excluded"].items()) + ".")
    lines += ["", "## Verdict", "",
              f"A model beats {PWCF} only if, at the matched level, its test success is at least {PWCF}'s and its "
              "mean margin is strictly smaller (pooled over the target's series).", ""]
    lines += _table(("target", "horizon min", "interval min", "window", f"{PWCF} success", f"{PWCF} margin",
                     "statement"),
                    [(*k.split("|"), v["reference_success"], v["reference_margin"], v["statement"])
                     for k, v in m["verdict"].items()])
    wins = []
    for k, v in m["verdict"].items():
        target, horizon, interval, window = k.split("|")
        for w in v["winners"]:
            r = next(r for r in m["rows"] if r["model"] == w and r["level"] == "matched" and r["target"] == target
                     and str(r["horizon_min"]) == horizon and str(r["interval_min"]) == interval
                     and r["window"] == window)
            wins.append((target, window, horizon, _label(w, r), f"{r['feeder_wins']} of {r['n_series']}",
                         f"{_fmt(r['success'])} vs {_fmt(v['reference_success'])}",
                         f"{_fmt(r['margin'])} vs {_fmt(v['reference_margin'])}",
                         win_label(r, v["reference_margin"])))
    lines += ["", "## Wins", "",
              "Every win of the verdict. Series wins: series where the winner alone has success at least and margin "
              f"below {PWCF}'s. Marginal: fewer than half the series, or a margin gain under 1 % of {PWCF}'s.", ""]
    lines += _table(WIN_COLUMNS, wins) if wins else ["No model beats pwcf in any group."]
    for window in cfg["windows"]:
        rows = sorted((r for r in m["rows"] if r["window"] == window), key=_sort_key)
        lines += ["", f"## Window {window}", ""]
        lines += _table(WINDOW_COLUMNS, [_wpuq_window_row(r) for r in rows])
    order = {mo: i for i, mo in enumerate(["gbm_point"] + [x for x in cfg["models"] if x != "gbm_point"])}
    peaks = sorted((r for r in m["rows"] if isinstance(r.get("events"), dict)),
                   key=lambda r: (cfg["windows"].index(r["window"]), r["horizon_min"], order[r["model"]],
                                  str(r["level"])))
    keys = ("limit_kw", "events", "events_early", "events_late", "events_missed", "events_onset_unknown",
            "median_lead_min", "false_alarms", "false_alarms_per_week")
    lines += ["", "## Peak events (transformer)", "",
              "An event is a run of test steps with the transformer above its validation-period p99 (limit kW). A bound, "
              "or the point forecast gbm_point, warns at a step when it is above the limit. Early: a forecast issued "
              "before the onset warned; late: only forecasts issued at or after it; missed: none; onset unknown: the "
              "event starts after a gap. A false alarm is a run of warning steps touching no event step, per 7 days "
              "of scored steps.", ""]
    lines += _table(PEAK_COLUMNS, [(r["window"], r["horizon_min"], _label(r["model"], r), r["level"],
                                    *(r["events"][k] for k in keys)) for r in peaks])
    if cfg.get("deployment"):
        lines = [("- Home eligibility and PV metadata frozen on train only." if x.startswith("- Homes are")
                  else x) for x in lines]
        lines[2:2] = ["**Clock convention.** Legacy early and lead columns use index differences. "
                      "Use the deployment table for advance warning. Interval means arrive at interval end "
                      "under the start-label assumption. Equal issue and onset counts as late.", ""]
        lines += ["", "## Deployment clock and one-to-one alarm matching", "",
                  "First overlap per alarm run. Extra delay in minutes. Unseen onsets excluded from timing. "
                  "Validation p95 and p98 sensitivity is exploratory. Seasons differ between splits.", ""]
        lines += _table(("window", "h min", "model", "level", "peak q", "limit kW", "scored", "early 0",
                         "early 5", "early 15", "late 0", "missed", "unknown", "unmatched alerts", "outside min"),
                        [(r["window"], r["horizon_min"], r["model"], r["level"], q, a["limit_kw"], a["scored"],
                          *(a["timing"][d]["early"] for d in ("0", "5", "15")), a["timing"]["0"]["late"],
                          a["missed"], a["unknown"], a["unmatched_alerts"], a["minutes_outside"])
                         for r in peaks for q, a in r["events"]["deployment"].items()])
    for w in cfg.get("peaks_not_comparable", []):
        lines += ["", f"Split {w}: not comparable. Its validation part lies in another season than its test part, so "
                  "the validation p99 is not a peak level for the test part; its rows are shown but not used for the "
                  "peak finding."]
    lines += ["", "## Heat pumps", "",
              "Per home: skill = 1 - pinball(model) / pinball(persistence) at the same level and steps; margin = "
              "mean unused headroom of the bound (kW) at the matched level; relative_margin = that margin divided by "
              "the home's train-period mean of the same target (the headline margin row: a larger load alone does "
              "not count as harder; a home whose mean is not above 0 is left out). Difference = home_total minus "
              "home_household, paired per home on the same forecast times (the steps both targets have); p from the "
              "two-sided Wilcoxon signed-rank test over the n homes with a value for both targets, of which n "
              "effective have a non-zero difference (the test drops zero differences). Winter: target time in Dec-Feb "
              "(local). The skill headline is level 0.98, the same level for both targets. matched*: each target at "
              f"its own matched level (each matches {PWCF}'s validation success separately), so the two levels can "
              "differ.", ""]
    lines += _table(HP_COLUMNS, [(c["window"], c["horizon_min"], c["model"],
                                  "matched*" if c["level"] == "matched" and c["metric"] == "skill" else c["level"],
                                  c["metric"], c["part"], c["n_homes"], c.get("n_effective"), c["median_total"], c["median_household"], c["median_difference"],
                                  c["difference_q25"], c["difference_q75"], c["p_value"]) for c in m["heatpump"]])
    lines += ["", "## Steps left out and training rows per fit", ""]
    lines += _table(("target", "horizon min", "window", "peak limit kW", "val steps left out", "test steps left out",
                     "GBM rows dropped (train/val/test)", "train rows available", "train rows used"),
                    [(f["target"], f["horizon_min"], f["window"], f.get("peak_limit_kw"),
                      f["steps_left_out"]["val"], f["steps_left_out"]["test"],
                      "/".join(str(f["gbm_rows_dropped_nan"][k]) for k in ("train", "val", "test"))
                      if "gbm_rows_dropped_nan" in f else None, f["train_rows_available"], f["train_rows_used"])
                     for f in m["fits"]])
    lines += ["", "## Figures", "", "![calibration](calibration.png)", ""]
    if m.get("peak_week"):
        pw = m["peak_week"]
        lines += [f"Peak week: split {pw['window']}, horizon {pw['horizon_min']} min, seven days around the highest "
                  "scored transformer value of the test part.", "", "![peak week](peak_week.png)", ""]
    lines += ["Per-home skill of gbm_conformal at level 0.98 over all test steps, home_total against "
              "home_household.", "", "![heat-pump skill](heatpump_skill.png)", ""]
    return "\n".join(lines)


def _axes_style(ax) -> None:
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK_2, labelsize=8)


def _peak_week(path: Path, pw: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd

    n = len(pw["truth"])
    x = pd.date_range(pd.Timestamp(pw["first_target_time"]), periods=n, freq=f"{pw['step_min']}min")
    fig, ax = plt.subplots(figsize=(10, 4.2))
    names = [k for k in pw if k not in ("window", "horizon_min", "step_min", "limit_kw", "first_target_time",
                                        "truth")]
    for j, name in enumerate(names):
        ax.plot(x, np.array(pw[name], dtype=float), color=SERIES[j % len(SERIES)], linewidth=1.1, label=name)
    ax.plot(x, np.array(pw["truth"], dtype=float), color=INK, linewidth=1.3, label="measured")
    ax.axhline(pw["limit_kw"], color=INK_2, linestyle="--", linewidth=1, label="event limit (validation p99)")
    _axes_style(ax)
    ax.set_ylabel("transformer P (kW)", color=INK_2)
    ax.set_title(f"Peak week, split {pw['window']}, horizon {pw['horizon_min']} min (UTC target time)",
                 fontsize=10, loc="left", color=INK)
    ax.legend(loc="upper left", ncol=3, frameon=False, fontsize=8, labelcolor=INK_2)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def _heatpump_skill(path: Path, m: dict, model: str = "gbm_conformal", level: float = 0.98) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cfg = m["config"]
    windows, horizons = cfg["windows"], sorted(cfg["horizons_min"])
    pv = {h for wc in m["dataset_cards"]["wpuq"]["windows"].values() for h in wc.get("pv_homes", [])}
    fig, axs = plt.subplots(len(windows), len(horizons), figsize=(3.6 * len(horizons), 0.5 + 2.8 * len(windows)),
                            squeeze=False, sharex=True)
    for i, window in enumerate(windows):
        for j, hz in enumerate(horizons):
            ax = axs[i][j]
            vals = {}
            for r in m["rows"]:
                if (r["window"], r["horizon_min"], r["model"], r["level"]) == (window, hz, model, level) \
                        and r["target"] in ("home_total", "home_household") and "per_series" in r:
                    for e in r["per_series"]:
                        if e["part"] == "all" and _is_number(e["skill"]):
                            vals.setdefault(e["series"], {})[r["target"]] = e["skill"]
            homes = sorted((h for h in vals if len(vals[h]) == 2), key=lambda h: (len(h), h))
            for y, h in enumerate(homes):
                ax.plot([vals[h]["home_total"], vals[h]["home_household"]], [y, y], color=GRID, linewidth=1.5,
                        zorder=1)
            for k, target in enumerate(("home_total", "home_household")):
                ax.scatter([vals[h][target] for h in homes], range(len(homes)), s=28, marker=MARKERS[k],
                           color=SERIES[k], edgecolors="white", linewidths=0.8, zorder=3,
                           label=target if (i, j) == (0, 0) else None)
            ax.set_yticks(range(len(homes)), [f"{h} (PV)" if h in pv else h for h in homes])
            ax.axvline(0, color=AXIS, linewidth=0.8)
            _axes_style(ax)
            ax.set_title(f"{window}, {hz} min", fontsize=9, loc="left", color=INK)
    for ax in axs[-1]:
        ax.set_xlabel("skill vs persistence (1 - pinball ratio)", color=INK_2, fontsize=8)
    fig.suptitle(f"Per-home skill, {model} at level {level}, all test steps", fontsize=10, x=0.01, ha="left",
                 color=INK)
    fig.legend(loc="lower center", ncol=2, frameon=False, fontsize=8, labelcolor=INK_2)
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    fig.savefig(path, dpi=130)
    plt.close(fig)
