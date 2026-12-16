"""WPuQ audit: write results/wpuq_audit/metrics.json, then docs/data_card_wpuq.md rendered from that JSON only.

Usage: python scripts/wpuq_audit.py   (needs `python -m gridsense wpuq build`; run from anywhere)

Spec docs/specs/2026-12-14-meters-wpuq-loader.md items 3-6. The functions are in gridsense.wpuq_audit (tested on
synthetic data in tests/test_wpuq_audit.py); this script only applies them to the built data and formats the card.
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")

from gridsense import recipe, wpuq, wpuq_audit as au  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "results" / "wpuq_audit" / "metrics.json"
CARD = ROOT / "docs" / "data_card_wpuq.md"
SPLITS = ("main", "precovid")
# residual conventions: name -> pv_sign (see gridsense.wpuq_audit.residual)
CONVENTIONS = {"with_pv": -1, "without_pv": 0, "pv_added_back": +1}
HEADLINE = "pv_added_back"
# Homes supplied by the transformer: Schlemminger et al., Scientific Data 9:56 (2022), the WPuQ data descriptor.
HOMES_BEHIND_TRANSFORMER = 68


def _year_grid(year: int) -> pd.DatetimeIndex:
    return pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="15min", inclusive="left", tz="UTC")


def _wide(meters: pd.DataFrame, year: int) -> pd.DataFrame:
    """time x id p_kw of one year on the full year grid, only the ids present in that year's file."""
    g = meters[meters["time"].dt.year == year]
    ids = sorted(set(map(str, g["id"].unique())))
    wide = g.pivot(index="time", columns="id", values="p_kw")
    wide.columns = wide.columns.astype(str)
    return wide.reindex(index=_year_grid(year), columns=ids)


def audit(meters: pd.DataFrame, weather: pd.DataFrame) -> dict:
    info = meters.drop_duplicates("id").set_index("id")[["kind", "pv_home"]]
    info.index = info.index.astype(str)
    years = sorted(meters["time"].dt.year.unique())
    wides = {y: _wide(meters, y) for y in years}

    per_meter = []
    for y, wide in wides.items():
        for mid in wide.columns:
            per_meter.append({"year": int(y), "id": mid, "kind": str(info.at[mid, "kind"]),
                              "pv_home": bool(info.at[mid, "pv_home"]), **au.meter_stats(wide[mid].to_numpy())})

    pv = meters.loc[meters["kind"] == "pv", "p_kw"].dropna()
    pv_sign = {"min_kw": float(pv.min()), "max_kw": float(pv.max()), "negative_share": float((pv < 0).mean())}

    w_year = weather["time"].dt.year
    weather_nan = {str(y): {c: float(g[c].isna().mean()) for c in ("temp_c", "ghi_wm2")}
                   for y, g in weather.groupby(w_year)}

    consistency = {}
    for y, wide in wides.items():
        c = au.consistency(wide, CONVENTIONS)
        c["homes_not_used"] = HOMES_BEHIND_TRANSFORMER - c["homes_used"]
        consistency[str(y)] = c

    transformer = pd.concat([w[au.TRANSFORMER] for w in wides.values()])
    year_max = {str(y): float(w[au.TRANSFORMER].max()) for y, w in wides.items()}
    peak_time = transformer.idxmax()
    peak_year = peak_time.year
    threshold = max(v for y, v in year_max.items() if int(y) != peak_year)
    wide, _ = au.covered(wides[peak_year])          # the meters the p99 values below are computed over
    tr = wide[au.TRANSFORMER]
    first, last = au.run_above(tr, wide.index.get_loc(peak_time), threshold)
    loads, pvs = au.meter_groups(wide)
    steps = []
    for t in wide.index[first:last + 1]:
        row = wide.loc[t]
        metered, pv_kw = float(row[loads].sum()), float(row[pvs].sum())
        steps.append({"time": str(t), "transformer_kw": float(row[au.TRANSFORMER]), "metered_load_kw": metered,
                      "metered_missing": int(row[loads].isna().sum()), "pv_kw": pv_kw,
                      "residual_kw": float(row[au.TRANSFORMER]) - metered + CONVENTIONS[HEADLINE] * pv_kw,
                      "residual_without_pv_kw": float(row[au.TRANSFORMER]) - metered})
    at_peak = next(s for s in steps if s["time"] == str(peak_time))
    c = consistency[str(peak_year)]
    verdict, reason = au.peak_verdict(at_peak["residual_kw"], c[HEADLINE]["p99"],
                                      at_peak["metered_load_kw"], c["metered_load_p99"])
    peak = {"time": str(peak_time), "transformer_kw": float(tr[peak_time]), "year_max_kw": year_max,
            "threshold_kw": threshold, "steps_above_threshold": last - first + 1, "steps": steps,
            "residual_p99_kw": c[HEADLINE]["p99"], "metered_load_p99_kw": c["metered_load_p99"],
            "residual_exceedance": at_peak["residual_kw"] / c[HEADLINE]["p99"],
            "verdict": verdict, "reason": reason}

    splits = {name: au.split_coverage(transformer, wpuq.split(name)) for name in SPLITS}

    return {"years": [int(y) for y in years], "pv_sign": pv_sign, "meters": per_meter,
            "homes_by_year": au.home_ids_by_year(meters), "weather_nan_share": weather_nan,
            "homes_behind_transformer": HOMES_BEHIND_TRANSFORMER, "consistency": consistency,
            "residual_conventions": CONVENTIONS, "headline_convention": HEADLINE,
            "peak": peak, "splits": splits}


# ---------------------------------------------------------------- card

def _f(x, nd=1, pct=False):
    if x is None:
        return "n/a"
    return f"{x * 100:.{nd}f} %" if pct else f"{x:.{nd}f}"


def _months(months: list[str]) -> str:
    """'2019-01..2019-03, 2019-06' from a sorted list of YYYY-MM (consecutive months joined)."""
    if not months:
        return "none"
    idx = [int(x[:4]) * 12 + int(x[5:]) - 1 for x in months]
    spans, start = [], 0
    for i in range(1, len(idx) + 1):
        if i == len(idx) or idx[i] != idx[i - 1] + 1:
            spans.append(months[start] if start == i - 1 else f"{months[start]}..{months[i - 1]}")
            start = i
    return ", ".join(spans)


def render(m: dict) -> str:
    card = m["source"]
    cov = next(iter(m["consistency"].values()))["min_coverage"]
    years = m["years"]
    pv = m["pv_sign"]
    pv_text = ("generation is positive (generator sign): no PV value is negative" if pv["negative_share"] == 0
               else f"{_f(pv['negative_share'], 2, True)} of PV values are negative")
    lines = [
        "# WPuQ data card (measured LV data)",
        "",
        "Generated by `python scripts/wpuq_audit.py` from `results/wpuq_audit/metrics.json`; no number here is typed "
        "by hand. Spec: `docs/specs/2026-12-14-meters-wpuq-loader.md`.",
        "",
        "## Source",
        "",
        f"- {card['source']}, DOI {card['doi']}, licence {card['licence']}. 15-min files of "
        f"{', '.join(map(str, years))} (SHA-256 in `metrics.json`).",
        "- Time: UTC, start of the 15-min step; UTC has no daylight-saving shifts. Hours below are UTC hours.",
        "- Units: " + "; ".join(f"`{k}` {v}" for k, v in card["units"].items()) + ".",
        f"- Weather: {card['weather_method']}.",
        "- Missing values stay NaN (never filled).",
        f"- PV inverters: p_kw from {_f(pv['min_kw'], 3)} to {_f(pv['max_kw'], 1)} kW, so {pv_text}.",
        "",
        "## Homes per year",
        "",
        "| year | homes | appear | disappear | weather NaN temp | weather NaN GHI |",
        "|---|---|---|---|---|---|",
    ]
    for y in map(str, years):
        h, wn = m["homes_by_year"][y], m["weather_nan_share"][y]
        fmt = lambda ids: "(first year)" if ids is None else (", ".join(ids) or "none")  # noqa: E731
        lines.append(f"| {y} | {h['count']} | {fmt(h['appear'])} | {fmt(h['disappear'])} | "
                     f"{_f(wn['temp_c'], 1, True)} | {_f(wn['ghi_wm2'], 1, True)} |")

    lines += [
        "",
        "## Consistency: transformer vs metered meters",
        "",
        f"Per year, a meter with less than {_f(cov, 0, True)} non-NaN steps in that year is left out (a home's "
        "household and heat-pump meters together); the check then uses the steps where the transformer and every "
        "remaining meter are non-NaN. The estimate of the load the metered homes do not explain is **PV added "
        "back**: residual = transformer P - sum(homes + heat pumps) + sum(PV inverters). The transformer carries "
        "load minus local generation (PV is positive in WPuQ), so the PV must be added back; this is the physical "
        "convention and the one to use. For reference only: **without PV** drops the PV term, and **with PV** "
        "subtracts it (the opposite sign, which counts PV as load and understates the unmetered load). All three "
        "use the same steps. The residual is the load of the homes behind the transformer that are not used here: "
        f"the unmetered ones and the left-out ones, {m['homes_behind_transformer']} homes behind the transformer "
        "(Schlemminger et al. 2022) minus the metered homes used, so a positive residual is expected. Energy share "
        "= residual energy over transformer energy at the same steps.",
        "",
        "| year | steps used | months covered | metered homes used | homes not used | meters left out |",
        "|---|---|---|---|---|---|",
    ]
    for y in map(str, years):
        c = m["consistency"][y]
        lines.append(f"| {y} | {c['steps']} | {_months(c['months'])} | {c['homes_used']} | {c['homes_not_used']} | "
                     f"{', '.join(c['excluded']) or 'none'} |")
    lines += [
        "",
        "| year | convention | energy share | p5 kW | p50 kW | p95 kW | p99 kW |",
        "|---|---|---|---|---|---|---|",
    ]
    for y in map(str, years):
        c = m["consistency"][y]
        for name in m["residual_conventions"]:
            r = c[name]
            lines.append(f"| {y} | {name.replace('_', ' ')} | {_f(r['energy_share'], 1, True)} | {_f(r['p5'])} | "
                         f"{_f(r['p50'])} | {_f(r['p95'])} | {_f(r['p99'])} |")
    used = [y for y in map(str, years) if m["consistency"][y][m["headline_convention"]]["steps"]]
    if used:
        h0, h1 = m["consistency"][used[0]]["midday_hours_utc"]
        diffs = ", ".join(f"{_f(m['consistency'][y]['midday_difference_kw'])} kW in {y}" for y in used)
        lines += ["", f"At midday ({h0:02d}:00-{h1:02d}:00 UTC) the PV-added-back profile is above the with-PV "
                      f"profile by {diffs} (mean of the hourly differences): the load that counting PV as load "
                      "would hide."]
    lines += ["", "Residual mean daily profile (kW, UTC hour) for the years with complete steps:", ""]
    header = "| hour | " + " | ".join(f"{y} {n.replace('_', ' ')}" for y in used for n in m["residual_conventions"])
    lines += [header + " |", "|---" * (1 + len(used) * len(m["residual_conventions"])) + "|"]
    for h in range(24):
        cells = [_f(m["consistency"][y][n]["hourly_mean"][h]) for y in used for n in m["residual_conventions"]]
        lines.append(f"| {h:02d} | " + " | ".join(cells) + " |")

    p = m["peak"]
    lines += [
        "",
        "## Transformer peak check",
        "",
        "Yearly transformer maximum: " + ", ".join(f"{y} {_f(v)} kW" for y, v in p["year_max_kw"].items()) + ".",
        f"The overall peak is {_f(p['transformer_kw'])} kW at {p['time']} UTC; {p['steps_above_threshold']} "
        f"consecutive step(s) are above the other years' maximum ({_f(p['threshold_kw'])} kW):",
        "",
        "| time (UTC) | transformer kW | metered load kW | metered missing | PV kW | residual kW (PV added back) | "
        "residual kW (without PV) |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in p["steps"]:
        lines.append(f"| {s['time']} | {_f(s['transformer_kw'])} | {_f(s['metered_load_kw'])} | "
                     f"{s['metered_missing']} | {_f(s['pv_kw'])} | {_f(s['residual_kw'])} | "
                     f"{_f(s['residual_without_pv_kw'])} |")
    lines += ["", f"**Verdict: {p['verdict']}.** {p['reason'][0].upper() + p['reason'][1:]}. "
                  f"Residual exceedance at the peak: residual / its p99 = {_f(p['residual_exceedance'], 2)}. "
                  "The p99 values are over that year's steps used in the consistency check (same meters).", ""]

    lines += ["## Time splits (`configs/wpuq/split.toml`)", "",
              "Dates inclusive, UTC. Transformer coverage = share of the part's 15-min steps with a transformer value.",
              "", "| split | part | first step | last step | steps | transformer coverage |",
              "|---|---|---|---|---|---|"]
    for name, parts in m["splits"].items():
        for part, s in parts.items():
            lines.append(f"| {name} | {part} | {s['first']} | {s['last']} | {s['steps']} | "
                         f"{_f(s['transformer_coverage'], 1, True)} |")

    lines += [
        "",
        "## Per meter and year",
        "",
        "Coverage = non-NaN share of the year's 15-min steps. A gap is a run of NaN steps. A flat run is at least "
        "4 h (16 steps) of identical non-NaN p_kw; \"at 0\" is the part of those hours at exactly 0 kW. Negative "
        "values are unexpected for homes and heat pumps unless the home has PV (`pv_home`); `!` marks such a meter "
        "with negative values and no PV.",
        "",
        "| year | id | kind | pv_home | coverage | gaps | longest gap h | flat runs | flat h (at 0) | negative | "
        "p50 kW | p99 kW | max kW |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in m["meters"]:
        flag = " !" if (r["kind"] in ("home", "heat_pump") and not r["pv_home"] and r["negative_share"]) else ""
        lines.append(f"| {r['year']} | {r['id']} | {r['kind']} | {'yes' if r['pv_home'] else 'no'} | "
                     f"{_f(r['coverage'], 1, True)} | {r['gaps']} | {_f(r['longest_gap_h'])} | {r['flat_runs']} | "
                     f"{_f(r['flat_hours'])} ({_f(r['flat_zero_hours'])}) | {_f(r['negative_share'], 2, True)}{flag} | "
                     f"{_f(r['p50'], 3)} | {_f(r['p99'], 3)} | {_f(r['max'], 3)} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    meters, weather = wpuq.load()
    METRICS.parent.mkdir(parents=True, exist_ok=True)
    build = json.loads((recipe.data_root() / "wpuq" / "card.json").read_text(encoding="utf-8"))
    metrics = {"source": {k: build[k] for k in ("source", "doi", "licence", "sha256", "units", "weather_method")},
               **audit(meters, weather)}
    METRICS.write_text(json.dumps(metrics, indent=1), encoding="utf-8")
    metrics = json.loads(METRICS.read_text(encoding="utf-8"))       # the card is rendered from the JSON only
    CARD.write_text(render(metrics), encoding="utf-8")
    print(f"wrote {METRICS.relative_to(ROOT)} and {CARD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
