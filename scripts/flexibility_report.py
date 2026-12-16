"""Generate the plain-language results and self-contained scenario explorer."""
from pathlib import Path
import base64
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT=Path("results/flexibility")


def read(name):
    return json.loads((OUT/(name+".json")).read_text())


def label(name):
    return name.replace("rural3","Rural").replace("urban6","Urban").replace("_double"," ×2").replace("_"," ")


def figure(cases,ladder):
    fig,axes=plt.subplots(1,2,figsize=(11.6,5.1))
    fig.subplots_adjust(left=.085,right=.97,bottom=.2,top=.75,wspace=.31)
    ink="#e9f2f1"
    dim="#b3c9c8"
    colors=["#46dbbd","#f6b96f"]
    fig.patch.set_facecolor("#101b20")
    fig.text(.055,.895,"How much of the transformer did each grid use?",color=ink,size=19,weight="bold")
    fig.text(.055,.822,"Highest 15-minute loading in the simulated year   /   100% is the equipment rating",color=dim,size=11)
    for ax in axes:
        ax.set_facecolor("#101b20")
        ax.tick_params(colors=dim,length=0,pad=7)
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y",color="#304043")
    ax,bx=axes
    for j,g in enumerate(["rural3","urban6"]):
        y=[cases[g+k]["annual"]["trafo_pct"] for k in ("","_2024","_2034")]
        bars=ax.bar(np.arange(3)+.18*(2*j-1),y,width=.34,color=colors[j],label=label(g))
        ax.bar_label(bars,fmt="%.1f%%",color=ink,padding=4,fontsize=10)
        values=np.array([[r["ac"]["trafo_pct"] for r in ladder[g]["rows"] if r["seed"]==seed] for seed in range(3)])
        x=np.arange(0,101,10)
        bx.fill_between(x,values.min(0),values.max(0),color=colors[j],alpha=.25)
        bx.plot(x,values.mean(0),"o-",color=colors[j],ms=4,label=label(g))
    ax.set(ylim=(0,101),xticks=[0,1,2],xticklabels=["Base","2024","2034"])
    ax.axhline(100,lw=1,color="#e69882",ls="--")
    ax.set_title("Full SimBench scenarios",color=ink,loc="left",pad=12)
    bx.set(ylim=(25,70),xticks=[0,25,50,75,100],xticklabels=["0%","25%","50%","75%","100%"])
    bx.set_title("Add devices to the 2024 grid",color=ink,loc="left",pad=12)
    for a in axes:
        a.yaxis.set_major_formatter(lambda y,pos:f"{y:.0f}%")
    bx.legend(frameon=False,labelcolor=ink,loc="center right",ncol=2)
    fig.text(.055,.056,"Right panel: extra heat pumps and chargers only. Shading shows the range across three installation orders.",color=dim,size=10)
    fig.savefig(OUT/"scenarios.png",dpi=155)
    plt.close(fig)


def run():
    cases={r["name"]:r for r in read("flexibility")}
    forecasts={r["network"]:r for r in read("forecasts")["rows"]}
    ladder=read("adoption")
    audit=read("verification")
    monitoring=read("monitoring")
    figure(cases,ladder)
    rural=cases["rural3_2034"]
    basic=rural["policies"]["evening"]
    cautious=rural["policies"]["upper"]
    lines=["# GridSense · Future grids and EV charging","",
           "All six standard grids stayed inside the study limits. The rural transformer had less spare capacity. "
           "Heat pumps made a bigger difference to its busiest quarter-hour than the additional chargers did.","",
           f"In rural 2034, delaying evening charging lowered peak import from {rural['baseline']['max_import_kw']:.1f} "
           f"to {basic['ac']['max_import_kw']:.1f} kW. The cautious forecast reached "
           f"{cautious['ac']['max_import_kw']:.1f} kW and moved "
           f"{100*(1-cautious['shift_kwh']/basic['shift_kwh']):.1f}% less charging energy. "
           "Every modelled overnight request received its scheduled energy by 07:00.","",
           "## What changed as demand grew?","",
           "| Scenario | Heat pumps | Home chargers | Transformer maximum | Line maximum | Voltage range (pu) | Steps outside limits |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for k in forecasts:
        r=cases[k]
        a=r["annual"]
        lines.append(f"| {label(k)} | {r['heat_pumps']} | {r['hls']} | {a['trafo_pct']:.2f}% | "
                     f"{a['line_pct']:.2f}% | {a['min_pu']:.3f}–{a['max_pu']:.3f} | {a['breach_steps']} |")
    lines+=["","![Transformer comparison](scenarios.png)","",
            "The 2024 network stays fixed in the next comparison. Only the extra devices change. "
            "The full 2034 case also changes solar generation and other network settings.","",
            "| Grid | 2024 | Only more heat pumps | Only more chargers | Both |",
            "|---|---:|---:|---:|---:|"]
    for g,v in ladder.items():
        lookup={r["percent"]:r["ac"]["trafo_pct"] for r in v["rows"]}
        lines.append("| "+label(g)+" | "+" | ".join(f"{lookup[t]:.2f}%" for t in (0,"heat_only","charging_only",100))+" |")
    lines+=["","## Can the forecast travel to another grid?","",
            "Average absolute error in kW. Smaller is better. The model predicts a quarter-hour starting "
            "45 minutes after the latest complete measurement arrives. Each case has 32,444 scored times.",
            "", "| Scenario | Last reading | Last week | WPuQ weights | After four weeks |",
            "|---|---:|---:|---:|---:|"]
    for k,r in forecasts.items():
        lines.append("| "+label(k)+" | "+" | ".join(f"{r['models'][m]['mae_kw']:.2f}" for m in
                       ("persistence","weekly","frozen","adapted"))+" |")
    lines+=["","The last reading gave the best average point estimate in all six cases. "
            "The upper forecast asks a different question about how high demand might go. "
            "Its warning threshold is the first four weeks’ 95th percentile of power. "
            "Crossing this threshold alone says nothing about whether an actual limit was exceeded.","",
            "| Scenario | Upper forecast | q98 loss (kW) | Coverage | Warning intervals | Early events | Unmatched alerts | AC violations during warnings |",
            "|---|---|---:|---:|---:|---:|---:|---:|"]
    for k,r in forecasts.items():
        for method,v in r["models"].items():
            e=v["events"]
            lines.append(f"| {label(k)} | {method} | {v['q98_loss']:.3f} | {100*v['coverage']:.2f}% | "
                         f"{v['warning_steps']} | {e['timing']['0']['early']} | {e['unmatched_alerts']} | {v['warned_violations']} |")
    lines+=["","## Moving EV charging","",
            "These rows use the common post-training period. Moved kWh is energy charged later. "
            "Rebound is the largest increase in import at any single time after moving charging.","",
            "| Grid | Rule | Peak kW | Max transformer | Hours outside limits | Moved kWh | Rebound kW | Energy losses kWh | New breach steps |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k,r in cases.items():
        if not r["hls"]:
            continue
        for method,v in {"original":{"ac":r["baseline"]},**r["policies"]}.items():
            a=v["ac"]
            lines.append(f"| {label(k)} | {method} | {a['max_import_kw']:.2f} | {a['trafo_pct']:.2f}% | "
                         f"{a['breach_steps']/4:.2f} | {v.get('shift_kwh',0):.1f} | {v.get('rebound_kw',0):.2f} | "
                         f"{a['loss_kwh']:.1f} | {v.get('new_breach_steps',0)} |")
    lines+=["","Evening delays charging from 18:00 to 22:00. Persistence acts on the last reading. "
            "Adapted acts on the neural median. Upper uses its more cautious q98 prediction. "
            "Telemetry gaps suspend new forecast-driven deferrals after simulated data loss. "
            "The upper rule was tested after inspecting the median result, so treat it as exploratory.",
            "", "The ×2 cases are separate artificial stress tests. Doubling non-charging consumption in the rural "
            "2034 case caused 55 quarter-hours outside limits. The evening rule left 54. Both the transformer "
            "and lines need further study under that assumption. The ordinary 2034 scenario stayed within limits.",
            "", "## Does the anomaly detector still work?", "",
            "Twelve matched residential profiles per grid. Each original day has an injected copy. "
            "Recall measures how many injected patterns were caught. Flags on unchanged days are review workload.","",
            "| Grid | Days flagged before injection | Injected recall |", "|---|---:|---:|"]
    for k,r in monitoring.items():
        lines.append(f"| {label(k)} | {100*r['control_rate']:.2f}% | {100*r['scores']['all']['recall']:.2f}% |")
    lines+=["","Household channels can repeat across scenarios. EVs and heat pumps are separate simulated loads. "
            "Similar household results cannot establish robustness to an entire feeder changing.","",
            "## Verification", "",
            f"Rechecked {audit['verified_forecasts']:,} forecast times and {audit['unique_annual_runs']} distinct "
            f"annual AC runs. Compared {audit['checked_snapshots']} selected snapshots with pandapower. "
            f"Maximum per-charger overnight energy mismatch was {audit['max_error_kwh']:.2e} kWh.",
            "", "The grid and the availability of the cars are simulated. No live charging was controlled."]
    (OUT/"README.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    explorer(cases,ladder,forecasts)

def explorer(cases,ladder,forecasts):
    import pandas as pd
    from gridsense.recipe import data_root
    folder=data_root()/"models"/"flexibility"
    demo={}
    for key,r in cases.items():
        def power(name):
            return pd.read_parquet(folder/f"{key}_{name}.parquet",columns=["p"]).p
        p=power("original")
        peak=int(p.iloc[2692:].idxmax())
        sl=slice(peak-48,peak+48)
        demo[key]=dict(start=(pd.Timestamp("2016-01-01")+pd.Timedelta(minutes=15*(peak-48))).strftime("%d %b, %H:%M"),
                       baseline=r["baseline"],annual=r["annual"],hls=r["hls"],
                       original=p.iloc[sl].round(3).tolist(),methods={})
        for name,value in r["policies"].items():
            demo[key]["methods"][name]=dict(ac=value["ac"],energy=value["shift_kwh"],
                        rebound=value["rebound_kw"],profile=power(name).iloc[sl].round(3).tolist())
    settings={k:[[r["ac"]["trafo_pct"] for r in v["rows"] if r["seed"]==seed] for seed in range(3)]
              for k,v in ladder.items()}
    html=Path(__file__).with_name("flexibility_template.html").read_text(encoding="utf8")
    page=html.replace("/*CASES*/",json.dumps(demo)).replace("/*STEPS*/",json.dumps(settings))
    page=page.replace("/*CHART*/",base64.b64encode((OUT/"scenarios.png").read_bytes()).decode())
    (OUT/"explore.html").write_text(page,encoding="utf8")


if __name__=="__main__":
    run()
