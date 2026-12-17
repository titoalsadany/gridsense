"""Frozen four-season FeederBW evaluation. No parameter search."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import json
import platform
import zipfile
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_pinball_loss
from threadpoolctl import threadpool_limits
from .feeders import prepare
from .hybrid import Q, H, loss, recipe

DATES = ('2024-04-01', '2024-07-01', '2024-10-01', '2025-01-01')
BUDGETS = (90, 365)
MODELS = ('tree', 'hybrid', 'PWCF')
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/independent_validation'


def sha(path):
    path = Path(path)
    if path.suffix in {'.py', '.md'} or path.name == 'eligibility.csv':
        return hashlib.sha256(path.read_text(encoding='utf8').encode('utf8')).hexdigest()
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def quarter_hours(df, site):
    required = {'feeder', 'timestamp_UTC', 'active_power_kW'}
    if not required.issubset(df.columns) or not df.feeder.eq(site).all():
        raise ValueError('Schema or feeder ID mismatch')
    t = pd.DatetimeIndex(pd.to_datetime(df.timestamp_UTC, utc=True))
    if t.hasnans or not t.is_unique or not (t == t.floor('min')).all():
        raise ValueError('Duplicate, missing or non-minute timestamps')
    y = pd.to_numeric(df.active_power_kW, errors='raise').to_numpy(dtype=float)
    s = pd.Series(np.where(np.isfinite(y), y, np.nan), index=t).sort_index()
    g = s.resample('15min')
    return g.mean().where(g.count() == 15)


def eligible(s, date):
    start = pd.Timestamp(date, tz='UTC')
    cases = {d: prepare(s, start, d) for d in BUDGETS}
    shared = set(range(14 * 96 - H))
    for d, case in cases.items():
        shared.intersection_update(case[-1] - d * 96)
    offsets = np.array(sorted(shared), dtype=int)
    reasons = []
    if s.index.min() > start - pd.Timedelta(days=365) or s.index.max() < start + pd.Timedelta(days=14, minutes=-15):
        reasons.append('calendar coverage')
    if len(offsets) < 1000:
        reasons.append('fewer than 1000 matched targets')
    for d, c in cases.items():
        if len(c[4]) < 250 or len(c[5]) < 80:
            reasons.append(f'insufficient fitting or calibration at {d} days')
    if len(offsets):
        obs = cases[90][3][offsets + 90 * 96]
        if not np.isfinite(obs).all() or np.abs(obs).mean() <= 0:
            reasons.append('nonfinite or zero target scale')
    return cases, offsets, reasons


def evaluate(cases, offsets, site, date):
    scores, forecasts = [], []
    for d, (idx, x, b, y, tr, va, _) in cases.items():
        te = offsets + d * 96
        for name in MODELS:
            base = b if name != 'tree' else np.zeros(len(y))
            design = np.column_stack([x, b]) if name == 'hybrid' else x
            pred = base.copy()
            if name != 'PWCF':
                model = HistGradientBoostingRegressor(loss='quantile', quantile=Q,
                    max_iter=80, max_leaf_nodes=15, early_stopping=False, random_state=0)
                with threadpool_limits(limits=1):
                    model.fit(design[tr], (y - base)[tr])
                    ids = np.r_[va, te]
                    pred[ids] += model.predict(design[ids])
            bias = np.quantile(y[va] - pred[va], Q, method='higher')
            v = pred[te] + bias
            if not np.isfinite(v).all():
                raise ValueError('Nonfinite forecast')
            score = float(loss(y[te], v).mean())
            np.testing.assert_allclose(score, mean_pinball_loss(y[te], v, alpha=Q))
            scores.append(dict(site=site, start=date, days=d, model=name,
                train=len(tr), cal=len(va), test=len(te), loss_kw=score,
                coverage=float((y[te] <= v).mean()), scale_kw=float(np.abs(y[te]).mean()),
                bias_kw=float(bias)))
            forecasts.append(pd.DataFrame(dict(site=site,start=date,days=d,model=name,
                origin=idx[te],target=idx[te + H],observed=y[te],forecast=v)))
    return scores, pd.concat(forecasts, ignore_index=True)


def audit():
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / 'manifest.json').exists():
        raise ValueError('Audit already frozen. Use existing manifest.')
    data = recipe.data_root() / 'hybrid'
    archive = data / 'bw40.zip'
    rows, inputs = [], []
    with zipfile.ZipFile(archive) as z:
        for site in range(22, 41):
            name = f'feeder_measurement_data_001-040/feeder_{site:03}.parquet'
            dest = data / f'feeder_{site:03}.parquet'
            payload = z.read(name)  # zipfile checks member CRC on read
            digest = hashlib.sha256(payload).hexdigest()
            if dest.exists() and sha(dest) != digest:
                raise ValueError(f'Existing extract differs at {site}')
            if not dest.exists():
                dest.write_bytes(payload)
            inputs.append(dict(site=site,file=dest.name,sha256=digest))
            try:
                s = quarter_hours(pd.read_parquet(dest), site)
                for date in DATES:
                    cases, offsets, reasons = eligible(s,date)
                    for d, c in cases.items():
                        for model in MODELS:
                            rows.append(dict(site=site,start=date,days=d,model=model,
                                train=len(c[4]),cal=len(c[5]),test=len(offsets),
                                missing_bins=int(s.reindex(c[0]).isna().sum()),
                                status='excluded' if reasons else 'eligible',reason='; '.join(reasons)))
            except ValueError as e:
                for date in DATES:
                    for d in BUDGETS:
                        for model in MODELS:
                            rows.append(dict(site=site,start=date,days=d,model=model,
                                train=0,cal=0,test=0,missing_bins=None,status='excluded',reason=str(e)))
            print('audited',site,flush=True)
    pd.DataFrame(rows).to_csv(OUT/'eligibility.csv',index=False)
    paths = [ROOT/'docs/independent-validation.md', Path(__file__),
        ROOT/'src/gridsense/hybrid.py',ROOT/'src/gridsense/feeders.py',ROOT/'src/gridsense/suite/pwcf.py',
        ROOT/'scripts/verify_independent_validation.py',ROOT/'tests/test_independent_validation.py']
    manifest = dict(inputs=inputs,archive_sha256=sha(archive),
        code={str(p.relative_to(ROOT)):sha(p) for p in paths},
        eligibility_sha256=sha(OUT/'eligibility.csv'),python=platform.python_version(),
        packages={p:importlib.metadata.version(p) for p in ['numpy','pandas','scikit-learn','pyarrow','torch','threadpoolctl']},
        dates=DATES,budgets=BUDGETS,models=MODELS,sites=list(range(22,41)))
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))


def run():
    manifest=json.loads((OUT/'manifest.json').read_text())
    for p,digest in manifest['code'].items():
        if sha(ROOT/p)!=digest:
            raise ValueError(f'Frozen file changed: {p}')
    if sha(OUT/'eligibility.csv') != manifest['eligibility_sha256']:
        raise ValueError('Eligibility changed')
    data=recipe.data_root()/'hybrid'
    saved=recipe.data_root()/'independent_validation'
    saved.mkdir(exist_ok=True)
    rows=[]
    checks=[]
    for item in manifest['inputs']:
        site=item['site']; file=data/item['file']
        if sha(file)!=item['sha256']:
            raise ValueError('Input changed')
        s=quarter_hours(pd.read_parquet(file),site)
        for date in DATES:
            cases,offsets,reasons=eligible(s,date)
            if reasons:
                print('excluded',site,date,reasons,flush=True)
                continue
            records,pred=evaluate(cases,offsets,site,date)
            dest=saved/f'{site:03}_{date}.parquet'
            pred.to_parquet(dest,index=False)
            checks.append(dict(file=dest.name,sha256=sha(dest),rows=len(pred)))
            rows.extend(records)
            pd.DataFrame(rows).to_csv(OUT/'scores.csv',index=False)
            (OUT/'prediction_manifest.json').write_text(json.dumps(checks,indent=2))
            print('finished',site,date,len(offsets),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['audit','run'])
    args=parser.parse_args()
    audit() if args.action=='audit' else run()
