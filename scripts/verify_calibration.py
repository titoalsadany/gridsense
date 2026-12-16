"""Audit a completed deployment run and derive paired losses from saved scores."""
import json
from pathlib import Path
import numpy as np
from gridsense import wpuq
from gridsense.suite import wpuq_source as wp, report, heatpump
from gridsense.suite.deployment import train_cohort


def verify(out=Path("results/calibration")):
    m = json.loads((out/"metrics.json").read_text())
    meters, _ = wpuq.load()
    wide = wp.wide_p(meters, wp.grid(meters))
    cfg = m["config"]
    assert cfg["deployment"]
    diagnostics = {}
    for split in cfg["windows"]:
        w = wp.split_window(split)
        train, val, test = [w.steps(k, 15) for k in ("train", "val", "test")]
        ids, _ = train_cohort(wide,train)
        assert ids == m["dataset_cards"]["wpuq"]["windows"][split]["homes"]
        x = wp.by_target(wp.target_frame(wide,ids))["home_total"].iloc[test]
        y = wide[wp.TRANSFORMER]
        limit = y.iloc[val].quantile(.99)
        diagnostics[split] = dict(selected=len(ids), missing_home_intervals=int(x.isna().sum().sum()),
             possible_home_intervals=int(x.size), homes_without_test=int(x.isna().all().sum()),
             test_above_p99=int((y.iloc[test]>limit).sum()), threshold_kw=float(limit))
        for h in cfg["horizons_min"]:
            rows = [r for r in m["rows"] if r["window"]==split and r["horizon_min"]==h]
            assert {r["target"] for r in rows} == set(cfg["targets"])
            for r in rows:
                if r["target"] != "transformer":
                    continue
                ev = r["events"]
                if not isinstance(ev,dict):
                    continue
                assert np.isclose(ev["limit_kw"],limit)
                for q,a in ev["deployment"].items():
                    assert np.isclose(y.iloc[val].quantile(float(q)),a["limit_kw"])
                    assert a["scored"] == r["n_steps"]
                    assert a["minutes_outside"] <= a["minutes_warned"]
                    early = [a["timing"][d]["early"] for d in ("0","5","15")]
                    assert early == sorted(early, reverse=True)
                    if h == 15:
                        assert early[0] == 0
                    if q == "0.99":
                        z = a["timing"]["0"]
                        assert sum([z["early"],z["late"],a["unknown"],a["missed"]]) == ev["events"]
    paired = []
    for r in m["rows"]:
        if r["target"]!="home_total" or r["level"]!=.98 or r["model"]!="gbm_conformal":
            continue
        other = next(s for s in m["rows"] if s["target"]=="home_household" and
                     all(s[k]==r[k] for k in ("level","model","window","horizon_min")))
        for part in ("all","winter","rest"):
            def values(row):
                return {e["series"]:e for e in row["per_series"] if e["part"]==part and
                        e["n_steps"] and e["train_mean"] and e["train_mean"]>0}
            a,b = values(r),values(other)
            ids = sorted(a.keys() & b.keys())
            assert all(a[k]["n_steps"]==b[k]["n_steps"] for k in ids)
            for metric in ("pinball","persistence_pinball","normalized_pinball"):
                def loss(x):
                    return x["pinball"]/x["train_mean"] if metric=="normalized_pinball" else x[metric]
                paired.append(dict(window=r["window"], horizon=r["horizon_min"], part=part,metric=metric,
                                   **heatpump.paired([loss(a[k]) for k in ids],[loss(b[k]) for k in ids])))
    result = dict(quality=diagnostics, paired_losses=paired)
    (out/"quality.json").write_text(json.dumps(result, indent=2, allow_nan=False))
    lines = ["# Deployment checks", "", "Frozen training cohorts. Missing counts cover all test slots before feature masks.", ""]
    for name,d in diagnostics.items():
        lines.append(f"- {name} · {d['selected']} selected, {d['homes_without_test']} with no test data, "
                     f"{d['missing_home_intervals']:,} missing of {d['possible_home_intervals']:,} home intervals.")
    lines += ["", "## Heat-pump comparison", "",
              "Calibrated GBM q98, paired medians on shared forecast times. Normalized loss divides each "
              "home’s pinball loss by its positive training mean. Other losses are in kW. Exploratory only.", ""]
    lines += report._table(("split","h min","season","metric","homes","total","household","paired difference"),
              [(p["window"],p["horizon"],p["part"],p["metric"],p["n_homes"],p["median_total"],
                p["median_household"],p["median_difference"]) for p in paired])
    (out/"QUALITY.md").write_text("\n".join(lines)+"\n", encoding="utf8")
    print(diagnostics)


if __name__ == "__main__":
    verify()
