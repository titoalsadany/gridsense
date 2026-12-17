"""Recompute study metrics from individual saved forecasts, then report paired effects."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from sklearn.metrics import mean_pinball_loss

root=Path(__file__).resolve().parents[1]
out=root/'results/independent_validation'
data=Path.home()/'gridsense-data/independent_validation'
manifest=json.loads((out/'manifest.json').read_text())
scores=pd.read_csv(out/'scores.csv')
eligibility=pd.read_csv(out/'eligibility.csv')
assert len(eligibility)==19*4*6
keys=['site','start','days','model']
assert not scores.duplicated(keys).any()
expected=set(map(tuple,eligibility.loc[eligibility.status.eq('eligible'),keys].to_numpy()))
assert set(map(tuple,scores[keys].to_numpy()))==expected
records=[]
for entry in json.loads((out/'prediction_manifest.json').read_text()):
    file=data/entry['file']
    assert hashlib.sha256(file.read_bytes()).hexdigest()==entry['sha256']
    df=pd.read_parquet(file)
    assert len(df)==entry['rows']
    reference=None
    for key,g in df.groupby(keys):
        assert not g.origin.duplicated().any()
        assert (g.target-g.origin).eq(pd.Timedelta(hours=1)).all()
        assert g.origin.min()>=pd.Timestamp(key[1],tz='UTC')
        assert g.target.max()<pd.Timestamp(key[1],tz='UTC')+pd.Timedelta(days=14)
        obs=g[['origin','observed']].reset_index(drop=True)
        if reference is None: reference=obs
        else: pd.testing.assert_frame_equal(reference,obs)
        scale=np.abs(g.observed).mean()
        records.append(dict(zip(keys,key))|dict(test=len(g),loss_kw=mean_pinball_loss(g.observed,g.forecast,alpha=.98),
            coverage=(g.observed<=g.forecast).mean(),scale_kw=scale))
computed=pd.DataFrame(records).set_index(keys).sort_index()
saved=scores.set_index(keys).sort_index()
pd.testing.assert_index_equal(computed.index,saved.index)
for field in ['test','loss_kw','coverage','scale_kw']:
    np.testing.assert_allclose(computed[field],saved[field],rtol=1e-10,atol=1e-12)
scores['score']=100*scores.loss_kw/scores.scale_kw
rows=[]
for (d,m),g in scores.groupby(['days','model']):
    rows.append(dict(days=int(d),model=m,sites=g.site.nunique(),periods=len(g),
        score=g.groupby('site').score.mean().mean(),coverage_mean=g.groupby('site').coverage.mean().mean(),
        coverage_median=g.coverage.median(),coverage_worst=g.coverage.min(),
        below97=float(g.coverage.lt(.97).mean())))
pd.DataFrame(rows).to_csv(out/'summary.csv',index=False)
t=scores.pivot(index=['site','start'],columns=['days','model'],values='score')
pairs=[]
for label,rhs in [('primary_tree90',(90,'tree')),('secondary_PWCF90',(90,'PWCF')),('secondary_tree365',(365,'tree'))]:
    diff=t[90,'hybrid']-t[rhs]
    for season in ['all',*manifest['dates']]:
        v=diff if season=='all' else diff.loc[diff.index.get_level_values('start')==season]
        by=v.groupby('site').mean()
        lo,hi=np.quantile(np.random.default_rng(42).choice(by.to_numpy(),(5000,len(by))).mean(1),[.025,.975])
        pairs.append(dict(comparison=label,season=season,sites=len(by),difference=by.mean(),low=lo,high=hi,
                          hybrid_wins=int((by<0).sum()),supported_primary=bool(label=='primary_tree90' and season=='all' and hi<0)))
pd.DataFrame(pairs).to_csv(out/'paired.csv',index=False)
for label,rhs in [('tree90',(90,'tree')),('tree365',(365,'tree'))]:
    d=(t[90,'hybrid']-t[rhs]).groupby('site').mean()
    pd.DataFrame({'difference':d}).to_csv(out/f'feeder_difference_{label}.csv')
result=dict(score_rows=len(scores),feeder_periods=len(t),sites=scores.site.nunique(),
    matched_targets=int(scores.groupby(['site','start']).test.first().sum()),
    forecast_groups=len(computed),forecast_rows=sum(e["rows"] for e in json.loads((out/"prediction_manifest.json").read_text())),prediction_files=len(json.loads((out/'prediction_manifest.json').read_text())),
    checked=True)
(out/'verification.json').write_text(json.dumps(result,indent=2,default=int))
print(json.dumps(result,indent=2,default=int))
print(pd.DataFrame(rows).to_string(index=False))
print(pd.DataFrame(pairs).to_string(index=False))
