"""Recompute the primary contrast from per-origin predictions, never from rounded tables."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from gridsense.recipe import data_root
from gridsense.suite import scoring


def blocks(diff, days, draws=3000):
    """Resample whole adjacent blocks, retaining gaps in calendar time."""
    x = diff.resample(f"{days}D").agg(["sum","count"])
    ids = np.random.default_rng(42).integers(len(x),size=(draws,len(x)))
    totals = x["sum"].to_numpy()[ids].sum(1)
    n = x["count"].to_numpy()[ids].sum(1)
    return np.quantile(totals[n>0]/n[n>0], [.025,.975]).tolist()


def verify():
    out = Path("results/transfer_sim2real")
    store = data_root()/"models"/"transfer"/out.name
    m = json.loads((out/"metrics.json").read_text())
    rows, seeds = m["rows"], m["config"]["seeds"]
    assert len(rows)==len(seeds)*18
    paired, table = {}, []
    for r in rows:
        key,h = r["run"],r["horizon"]
        f = pd.read_parquet(store/f"{key}_{h//15}.parquet")
        assert len(f)==r["available"] and len(f)<=r["eligible"] and f.origin.is_unique
        assert (f.issue==f.origin+pd.Timedelta(minutes=15)).all()
        assert (f.target==f.origin+pd.Timedelta(minutes=h)).all()
        assert not f.isna().any().any()
        for net in ("tuned","scratch","frozen"):
            assert (f[net+"50"]<=f[net+"95"]).all() and (f[net+"95"]<=f[net+"98"]).all()
        for name, result in r["models"].items():
            score = scoring.pinball(f.truth,f[name],result["level"],"upper")
            assert np.isclose(score,result["pinball"], atol=1e-10,rtol=1e-9)
        def loss(k):
            d = f.truth-f[k]
            return np.maximum(.98*d,-.02*d).to_numpy()
        group = (key.rsplit("_",1)[0],h)
        paired.setdefault(group,[]).append(pd.Series(loss("tuned98")-loss("scratch98"), index=f.target))
    for (group,h),series in paired.items():
        assert len(series)==len(seeds) and all(x.index.equals(series[0].index) for x in series)
        d = pd.concat(series,axis=1).mean(axis=1)
        subset = [r for r in rows if r["run"].rsplit("_",1)[0]==group and r["horizon"]==h]
        def avg(name, metric="pinball"):
            return float(np.mean([r["models"][name][metric] for r in subset]))
        table.append(dict(group=group, minutes=h, n=len(d), scratch=avg("scratch98"), tuned=avg("tuned98"),
                     frozen=avg("frozen98"), gbm=avg("gbm98"), pwcf=avg("pwcf"),
                     tuned_coverage=avg("tuned98","coverage"), tuned_mae=avg("tuned50","mae"),
                     persistence_mae=avg("persistence","mae"), delta=float(d.mean()),
                     seed_deltas=[float(x.mean()) for x in series],
                     intervals={str(b):blocks(d,b) for b in (3,7,14)}))
    (out/"summary.json").write_text(json.dumps(table,indent=2,allow_nan=False))
    primary = next(t for t in table if t["group"]=="main_1" and t["minutes"]==60)
    print(primary)
    lines = ["# SimBench to WPuQ · measured transformer", "",
             "Primary comparison · 60-minute index horizon, one fitting month, raw q98 pinball loss in kW. "
             "Lower is better. Delta is tuned minus scratch. Intervals resample paired calendar weeks "
             "after averaging the three seeds. They describe this time series, not uncertainty across grids.", "",
             "| Budget | min | steps | Scratch | Tuned | Frozen | GBM q98 | PWCF at q98 loss | Delta | 95% block interval |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for t in table:
        lo,hi = t["intervals"]["7"]
        lines.append(f"| {t['group']} | {t['minutes']} | {t['n']} | " +
              " | ".join(f"{t[k]:.4f}" for k in ("scratch","tuned","frozen","gbm","pwcf","delta"))+
              f" | [{lo:.4f}, {hi:.4f}] |")
    lines += ["", "## Interpretation", "",
        "Base rural3 and urban6 transformer pretraining only. Frozen uses target-history scaling without "
        "target weight updates. PWCF above 15 minutes is an extrapolation. Its raw bound is scored at q98 for "
        "comparison. The GBM uses lag and calendar features without weather. It differs from calibration.",
        "", "Main uses December 2019 or longer fitting histories, January selection, February–March calibration "
        "and April–December scoring. The 28d case starts scoring in January without target calibration or "
        "early stopping. Its events and errors cover a different season. Pre-COVID is a separate sensitivity.",
        "", "A +60 minute index forecast affords at most 45 minutes until the target starts. "
        "Metrics include 0/5/15 minutes of extra delay. MAE belongs to point/median forecasts. "
        "Calibration and matched coverage are separate from raw q98. No three-head CRPS approximation.",
        "", "See summary.json for seed differences and 3/7/14-day sensitivity, metrics.json for complete scores. "
        "This is exploratory, with previously examined 2020 observations."]
    lines += ["", "## One-month alarm burden", "",
              "Raw and adjusted 60-minute forecasts at the validation p99 load threshold. Each continuous "
              "alarm can claim one overlapping event. Early counts assume zero additional delay. "
              "The table is descriptive because only four high intervals occurred.", "",
              "| Seed | Model | Coverage | Margin kW | Early | Late | Missed | Unmatched alerts | Minutes outside |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in rows:
        if row["horizon"]==60 and row["run"].startswith("main_1_"):
            for name in ("pwcf","gbm_cal","scratch98","tuned98","tuned98_cal","tuned98_matched"):
                item = row["models"][name]
                ev = item["events"]
                clock = ev["timing"]["0"]
                lines.append(f"| {row['run'].split('_')[-1]} | {name} | {item['coverage']:.4f} | "
                             f"{item['margin']:.2f} | {clock['early']} | {clock['late']} | {ev['missed']} | "
                             f"{ev['unmatched_alerts']} | {ev['minutes_outside']} |")
    lines += ["", "![Data efficiency and training curves](transfer.png)", ""]
    (out/"README.md").write_text("\n".join(lines)+"\n", encoding="utf8")
    plot(table, m, out)


def plot(table,m,out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(1,2,figsize=(11,4.7),layout="constrained")
    groups=["main_1","main_3","main_6","main_all"]
    runs = [next(t for t in table if t["group"]==g and t["minutes"]==60) for g in groups]
    for k,color,title in [("scratch","#bd5313","Scratch"),("tuned","#007760","Fine-tuned"),("gbm","#364475","GBM"),
                          ("pwcf","#6c6d71","PWCF extension")]:
        z = [t[k] for t in runs]
        axes[0].plot(range(4),z,"o-",color=color,label=title)
        if k in ("scratch","tuned"):
            values = np.array([[r["models"][k+"98"]["pinball"] for r in m["rows"]
                                if r["run"].rsplit("_",1)[0]==g and r["horizon"]==60] for g in groups])
            axes[0].fill_between(range(4),values.min(1),values.max(1),color=color,alpha=.14)
    axes[0].set(xticks=range(4),xticklabels=["1","3","6","20"],xlabel="Fitting months",
                ylabel="q98 pinball loss (kW)",title="60-minute forecast · seed range")
    for k,c in [("scratch","#bd5313"),("tuned","#007760")]:
        curve=m["fits"][k+"_main_1_0"]["curve"]
        for field,style in [("train","--"),("validation","-")]:
            axes[1].plot(range(1,len(curve)+1),[x[field] for x in curve],style,color=c,label=k+" "+field)
    axes[1].set(xlabel="Epoch",ylabel="Scaled joint loss",title="One fitting month · seed 0")
    for ax in axes:
        ax.legend(frameon=False)
        ax.grid(axis="y",alpha=.22)
        ax.spines[["top","right"]].set_visible(False)
    fig.savefig(out/"transfer.png",dpi=160)
    plt.close(fig)


if __name__=="__main__":
    verify()
