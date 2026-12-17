"""Write the study report and figures from verified saved results."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
out=root/'results/independent_validation'
verification=json.loads((out/'verification.json').read_text())
assert verification['checked']
summary=pd.read_csv(out/'summary.csv')
paired=pd.read_csv(out/'paired.csv')
eligible=pd.read_csv(out/'eligibility.csv')
scores=pd.read_csv(out/'scores.csv')
primary=paired[(paired.comparison=='primary_tree90')&(paired.season=='all')].iloc[0]
exclusions=eligible[(eligible.status=='excluded')&(eligible.days==90)&(eligible.model=='tree')]
complete=scores.groupby('site').start.nunique().eq(4)
colors={'tree':'#c56b24','hybrid':'#205b97','PWCF':'#628582'}
fig,axes=plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
seasonal=paired[(paired.comparison=='primary_tree90')&(paired.season!='all')]
x=np.arange(len(seasonal))
axes[0].errorbar(x,seasonal.difference,yerr=np.array([seasonal.difference-seasonal.low,seasonal.high-seasonal.difference]),fmt='o',color='#205b97',capsize=4)
axes[0].axhline(0,color='gray',linestyle='--')
axes[0].set_xticks(x,['April','July','October','January'])
axes[0].set_ylabel('Hybrid minus tree scaled loss')
axes[0].set_title('90 days of local history\nNegative differences favour the hybrid')
for j,m in enumerate(['tree','hybrid','PWCF']):
    a=scores[(scores.days==90)&(scores.model==m)]
    axes[1].scatter(np.full(len(a),j),100*a.coverage,s=16,alpha=.5,color=colors[m])
axes[1].axhline(98,color='gray',linestyle='--',label='98% target')
axes[1].axhline(97,color='gray',linestyle=':',label='97% reporting threshold')
axes[1].set_xticks([0,1,2],['Tree','Hybrid','PWCF'])
axes[1].set_ylabel('Coverage per feeder-season (%)')
axes[1].set_title('Each dot is an eligible feeder-season')
axes[1].legend(fontsize=8)
fig.savefig(out/'seasonal_validation.png',dpi=180)
plt.close(fig)

def mdtable(df):
    lines=['| '+' | '.join(df.columns)+' |','|'+'|'.join(['---']*len(df.columns))+'|']
    return '\n'.join(lines+['| '+' | '.join(map(str,row))+' |' for row in df.itertuples(index=False,name=None)])

table=summary.copy()
table['score']=table.score.map(lambda v:f'{v:.4f}')
for c in ['coverage_mean','coverage_median','coverage_worst','below97']:
    table[c]=table[c].map(lambda v:f'{100*v:.2f}%')
table=table.rename(columns={'days':'History days','model':'Method','sites':'Feeders','periods':'Periods','score':'Scaled loss','coverage_mean':'Mean coverage','coverage_median':'Median coverage','coverage_worst':'Worst coverage','below97':'Periods below 97%'})
supported=bool(primary.high<0)
text=f'''# Independent four-season feeder validation

I tested the fixed forecasting procedure on reserved FeederBW feeders 022–040. These feeders had not informed the earlier model choices. Each model fitted the feeder's own earlier readings. This evaluates the local fitting procedure at additional sites from one operator.

The primary comparison {'supports a lower average loss for the hybrid under the saved decision rule' if supported else 'does not establish a lower average loss for the hybrid under the saved decision rule'}. The mean hybrid-minus-tree difference at 90 days is {primary.difference:.4f}, with a 95% paired feeder bootstrap interval of [{primary.low:.4f}, {primary.high:.4f}]. Negative values favour the hybrid. The hybrid has lower season-averaged loss on {int(primary.hybrid_wins)} of {int(primary.sites)} eligible feeders.

## Data and exclusions

All 19 candidate feeders were audited across four 14-day windows starting 1 April, 1 July and 1 October 2024 and 1 January 2025. {len(exclusions)} of 76 periods failed the saved eligibility rules. The retained {verification['feeder_periods']} periods contain {verification['matched_targets']:,} matched target intervals. {int(complete.sum())} feeders contribute all four seasons. Each retained feeder has equal weight after averaging its eligible seasons. Missing seasons can affect representativeness.

Every period uses the same eligible targets across all six method/history combinations. Only complete minute-derived quarter-hours are used. Missing readings are not filled. Source files, frozen protocol, implementation, eligibility table and environment versions are recorded in [manifest.json](manifest.json). Individual forecasts remain outside the repository. Their hashes are in [prediction_manifest.json](prediction_manifest.json).

## Results

{mdtable(table)}

Loss and coverage answer different questions. Lower loss favours useful upper forecasts. Coverage measures how often measured active power stayed below the forecast. The goal is 98%. A low loss does not establish satisfactory coverage on each feeder. The worst period and fraction below 97% are reported to expose weak cases. The 97% threshold is descriptive and has no equipment safety meaning. Mean coverage gives equal weight to feeders. Median, worst and below-97% columns describe the retained feeder-seasons.

![Seasonal comparisons and coverage](seasonal_validation.png)

Seasonal comparisons and secondary results are in [paired.csv](paired.csv). Only the all-season hybrid-versus-tree comparison at 90 days is primary. Secondary comparisons do not establish equivalence or a minimum required history. All results, including exclusions, are retained in [eligibility.csv](eligibility.csv) and [scores.csv](scores.csv).

## Verification

The development smoke check reproduced six previously saved score rows on feeder 002 before fitting the reserved feeders. Tests cover duplicate timestamps, infinity masking, matched targets, chronology and future-feature isolation. The independent verifier recomputed every score and coverage value from saved individual forecasts with scikit-learn pinball loss and checked identical observations, target times, prediction hashes and eligibility counts. It checked {verification['score_rows']} score rows across {verification['feeder_periods']} periods. See [verification.json](verification.json).

## Interpretation and limits

The models and rules were fixed before this run. No parameters were tuned on these results. The four dates cover seasonal windows, with 14 days per season. They do not constitute a year-long evaluation. Feeders share an operator and may share weather and other conditions. Feeder resampling does not remove all geographic dependence. The interval describes this comparison under those assumptions and cannot establish generalization across Germany.

The target is signed active power, not equipment overload or the magnitude of reverse power flow. H=4 means one hour between quarter-hour interval starts, equivalent to 45 minutes after the latest input interval ends. Local observations update lags and PWCF during evaluation. Fitted tree weights and calibration remain fixed. This is a retrospective replay with observations available at their historical times.

The saved local protocol was hashed before the run. It was not externally registered. The earlier exploratory feeders and these reserved results should be distinguished when describing the evidence.

## Reproduce

Use the original project environment. Run `python -m gridsense.independent_validation audit` once to create the frozen manifest, then `python scripts/validation_smoke.py`, `python -m gridsense.independent_validation run`, `python scripts/verify_independent_validation.py`, and `python scripts/report_independent_validation.py`. The audit refuses to overwrite an existing manifest. Preserve the reference results and use a separate working copy for a fresh reproduction. Data remain in the external data directory. No datasets were downloaded for this run.
'''
(out/'README.md').write_text(text,encoding='utf8')
print('Report and figure saved')
