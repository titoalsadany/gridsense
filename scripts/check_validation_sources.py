"""Check saved evaluation observations directly against source minute data."""
from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parents[1]
out=root/'results/independent_validation'
data=Path.home()/'gridsense-data'
manifest=json.loads((out/'manifest.json').read_text())
for path,expected in manifest['code'].items():
    assert hashlib.sha256((root/path).read_text(encoding='utf8').encode('utf8')).hexdigest()==expected,path
assert hashlib.sha256((out/'eligibility.csv').read_text(encoding='utf8').encode('utf8')).hexdigest()==manifest['eligibility_sha256']
checks=json.loads((out/'prediction_manifest.json').read_text())
count=0
for item in manifest['inputs']:
    site=item['site']
    file=data/'hybrid'/item['file']
    assert hashlib.sha256(file.read_bytes()).hexdigest()==item['sha256']
    df=pd.read_parquet(file,columns=['timestamp_UTC','active_power_kW'])
    s=pd.Series(df.active_power_kW.to_numpy(dtype=float),index=pd.to_datetime(df.timestamp_UTC,utc=True))
    s=s.where(np.isfinite(s))
    g=s.sort_index().resample('15min')
    actual=g.mean().where(g.count()==15)
    for entry in checks:
        if not entry['file'].startswith(f'{site:03}_'):continue
        pred=pd.read_parquet(data/'independent_validation'/entry['file'])
        ref=pred[(pred.days==90)&(pred.model=='tree')]
        np.testing.assert_allclose(ref.observed,actual.reindex(pd.DatetimeIndex(ref.target)).values,rtol=0,atol=0)
        count+=len(ref)
(out/'source_verification.json').write_text(json.dumps(dict(source_targets_checked=count,frozen_method_hashes_unchanged=True,documented_verifier_amendment=True),indent=2))
print('Source targets checked',count)
