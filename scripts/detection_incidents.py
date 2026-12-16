"""Group contiguous alerts across midnight. Keep event times and meter IDs local."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from gridsense.recipe import data_root


def runs(mask):
    boundaries=np.diff(np.r_[0,np.asarray(mask,dtype=np.int8),0])
    return zip(np.flatnonzero(boundaries==1),np.flatnonzero(boundaries==-1))


def groups(rows, archive):
    out=[]
    count=len(set(r["date"] for r in rows))
    for start in range(0,len(rows),count):
        end=start+count
        home=rows[start]["home"]
        first=pd.Timestamp(rows[start]["date"],tz="UTC")
        if not all(r["home"]==home for r in rows[start:end]):
            raise ValueError("Mixed meter order")
        for reason in ("missing","flat","zero_run","daytime_export","combined"):
            flags=archive["measured_"+reason][start:end].ravel()
            for a,b in runs(flags):
                onset=first+pd.Timedelta(minutes=int(a)*15)
                stop=first+pd.Timedelta(minutes=int(b)*15)
                out.append(dict(home=home, reason=reason, first_flag_utc=onset,
                     available_utc=onset+pd.Timedelta(minutes=15), end_exclusive_utc=stop,
                     flagged_minutes=int(b-a)*15, left_censored=bool(a==0), right_censored=bool(b==len(flags))))
    return pd.DataFrame(out,columns=["home","reason","first_flag_utc","available_utc",
                        "end_exclusive_utc","flagged_minutes","left_censored","right_censored"])


def chart(stats,out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d=stats["injected"]
    names=["gap","zero","stuck","solar","step","drift","clock_shift","spike"]
    labels=["Missing data","Zero readings","Stuck meter","Solar-like export","Load step","Gradual drift",
            "Clock shift","Single spike"]
    fig,ax=plt.subplots(figsize=(10.2,5.6))
    fig.subplots_adjust(left=.22,top=.76,bottom=.15,right=.91)
    fig.patch.set_facecolor("#101c20")
    ax.set_facecolor("#101c20")
    ax.set_xlim(0,108)
    ax.set_ylim(-.6,7.6)
    ax.invert_yaxis()
    ax.set_yticks(range(8),labels)
    ax.set_xticks(range(0,101,20),[str(k)+"%" for k in range(0,101,20)])
    ax.tick_params(colors="#d9e7e5",length=0,pad=8,labelsize=11)
    ax.spines[:].set_visible(False)
    ax.grid(axis="x",color="#2e4044")
    ax.set_axisbelow(True)
    for i,name in enumerate(names):
        base=d["monitor_v1"][name]["recall"]*100
        value=d["monitor"][name]["recall"]*100
        ax.barh(i,value,color="#46dbbd",height=.52)
        ax.plot(base,i,"|",ms=17,mew=3,color="#ffb365")
        ax.text(value+1.6,i,f"{value:.1f}%",color="white",va="center",fontsize=10)
    fig.text(.055,.91,"Which injected events did GridSense catch?",color="white",size=19,weight="bold")
    fig.text(.055,.852,"Recall across 6,106 paired test windows   /   WPuQ household power   /   April–December 2020",
             color="#bfd3d3",size=11)
    fig.text(.22,.80,"■  Revised monitor",color="#46dbbd",size=11)
    fig.text(.46,.80,"┃ Original monitor",color="#ffb365",size=11)
    fig.text(.055,.028,"Exploratory comparison on the same windows. Real alerts still require human review.",
             color="#bfd3d3",size=10)
    fig.savefig(out/"recall.png",dpi=155)
    plt.close(fig)


def run():
    out=Path("results/detection")
    stats=json.loads((out/"metrics.json").read_text())
    folder=data_root()/"monitoring"/"detection"/stats["run"]
    rows=json.loads((folder/"days.json").read_text())["rows"]
    with np.load(folder/"audit.npz",allow_pickle=False) as archive:
        events=groups(rows,dict(archive))
        for k,g in events.groupby("reason"):
            assert g.flagged_minutes.sum()==15*archive["measured_"+k].sum()
    assert (events.reason=="missing").sum()==stats["gap_episodes"]
    events.sort_values("available_utc").to_csv(folder/"incidents.csv",index=False)
    summary=events.groupby("reason").agg(episodes=("home","size"),meters=("home","nunique"),
         flagged_minutes=("flagged_minutes","sum"),open_at_end=("right_censored","sum"))
    summary.to_csv(out/"episodes.csv")
    print(summary)
    chart(stats,out)


if __name__=="__main__":
    run()
