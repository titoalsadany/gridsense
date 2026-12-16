"""Build the cross-study review after both verification scripts and sensitivities finish."""
import json
from pathlib import Path
import numpy as np


def read(folder, name):
    return json.loads((folder/(name+".json")).read_text(encoding="utf8"))


def review():
    out = Path("results/transfer_sim2real")
    district = Path("results/calibration")
    qa = read(district,"quality")
    main = qa["quality"]["main"]
    p3 = read(district,"metrics")
    p4 = read(out,"summary")
    h = read(out,"homes")
    roll = read(out,"rolling")
    weather = read(out,"weather")
    assert len(roll)==9 and len(weather)==3 and len(h["rows"])==6
    assert all(r["fitted"]==r["eligible"] for r in h["rows"])
    def average(data,k):
        return np.mean([r[k] for r in data])
    primary = next(r for r in p4 if r["minutes"]==60 and r["group"]=="main_1")
    change = -100*primary["delta"]/primary["scratch"]
    lines = ["# GridSense · What transfers from simulation?", "",
         f"With one fitting month, the fine-tuned network reduced 60-minute q98 pinball loss by {change:.1f}% "
         "against a network trained from scratch. The extended PWCF bound performed better on this comparison. "
         "The full-history effect was uncertain and the earlier split favored scratch.", "",
         "## calibration · How much time was available?", "",
         f"The main training cohort retained {main['selected']} homes. "
         f"The validation p99 threshold was {main['threshold_kw']:.2f} kW. "
         f"Only {main['test_above_p99']} measured intervals exceeded it. "
         "These statistical peaks cannot establish a thermal overload or a reliable recall rate.", "",
         "One-to-one alarms, main split. Forecasts use completed measurements. Extra latency is in minutes.", "",
         "| Horizon | Model | Level | Early +0 | Early +5 | Early +15 | Late +0 | Missed | Unmatched alerts |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in p3["rows"]:
        if r["window"]!="main" or r["target"]!="transformer" or r["horizon_min"]>60:
            continue
        if r["model"] not in ("pwcf","gbm_point","gbm_conformal","persistence"):
            continue
        a = r["events"]["deployment"]["0.99"]
        z = a["timing"]
        lines.append(f"| {r['horizon_min']} | {r['model']} | {r['level']} | {z['0']['early']} | "
                     f"{z['5']['early']} | {z['15']['early']} | {z['0']['late']} | {a['missed']} | "
                     f"{a['unmatched_alerts']} |")
    lines += ["", "## transfer · Transformer upper bounds", "",
              "Test losses in kW at q98. Lower is better. The last column resamples paired weeks. "
              "Three seeds per condition. A 60-minute index forecast leaves up to 45 minutes until onset.", "",
              "| History | Scratch | Tuned | GBM | PWCF extension | Tuned minus scratch, 95% interval |",
              "|---|---:|---:|---:|---:|---|"]
    for r in p4:
        if r["minutes"]==60:
            lo,hi=r["intervals"]["7"]
            lines.append(f"| {r['group']} | {r['scratch']:.4f} | {r['tuned']:.4f} | {r['gbm']:.4f} | "
                         f"{r['pwcf']:.4f} | {r['delta']:+.4f} [{lo:+.4f}, {hi:+.4f}] |")
    lines += ["", "![Training and data efficiency](transfer.png)", "",
          "Main fitting budgets use one selection month and two calibration months in addition to the stated history. "
          "The 28d check starts testing in January, without those additional months. "
          "PWCF beyond one step is an extension. GBM here uses lags and calendar, while calibration also uses weather.",
          "", f"Primary raw tuned coverage was {100*primary['tuned_coverage']:.2f}%. "
          f"The median head had {primary['tuned_mae']:.2f} kW MAE versus {primary['persistence_mae']:.2f} kW "
          "for persistence. A better upper bound does not imply a better point forecast.",
          "", "## Secondary checks", "",
          "All comparisons below are mean q98 losses across three seeds at the 60-minute index horizon.", ""]
    for month in (4,7,10):
        data=[r for r in roll if r["month"]==month]
        lines.append(f"- 28-day rolling fit before {['April','July','October'][(month-4)//3]} 2020, "
                     f"next 28 days · scratch {average(data,'scratch'):.4f}, tuned {average(data,'tuned'):.4f} kW.")
    for b in (1,"all"):
        data=[r for r in h["rows"] if r["budget"]==b]
        lines.append(f"- Homes, {1 if b==1 else 20} fitting month(s), {data[0]['scored']} homes and "
                     f"{data[0]['steps']:,} sampled origins per seed · scratch {average(data,'scratch'):.4f}, "
                     f"tuned {average(data,'tuned'):.4f} kW. The two budgets use different cohorts.")
    lines += [f"- Temperature adjustment, {weather[0]['n']:,} common origins · constant "
              f"{average(weather,'constant'):.4f}, past temperature {average(weather,'temperature'):.4f} kW.", "",
              "Household scores use four rotating slots per day. Weather is an adjustment fitted on calibration "
              "residuals. These comparisons are exploratory. Use independent measured feeders before claiming "
              "generalization. Keep persistence for point forecasts and compare bound policies at a preselected "
              "alarm budget before deployment."]
    (out/"REVIEW.md").write_text("\n".join(lines)+"\n", encoding="utf8")


if __name__=="__main__":
    review()
