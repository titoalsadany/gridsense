"""Check frozen implementation against a previously studied feeder."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from gridsense.independent_validation import quarter_hours,eligible,evaluate,OUT
from gridsense.hybrid import recipe

assert (OUT/'manifest.json').exists()
s=quarter_hours(pd.read_parquet(recipe.data_root()/'hybrid/feeder_002.parquet'),2)
cases,offsets,reasons=eligible(s,'2024-07-01')
assert not reasons
a,p=evaluate(cases,offsets,2,'2024-07-01')
old=pd.read_csv(Path('results/feeders/scores.csv'))
old=old[old.site.eq(2)&old.start.eq('2024-07-01')&old.days.isin([90,365])]
new=pd.DataFrame(a)
for field in ['train','cal','test','loss_kw','scale_kw','coverage','bias_kw']:
    left=new.set_index(['days','model'])[field].sort_index()
    right=old.set_index(['days','model'])[field].sort_index()
    np.testing.assert_allclose(left,right,rtol=1e-8,atol=1e-10)
(OUT/'smoke.json').write_text(json.dumps(dict(development_feeder=2,date='2024-07-01',rows=len(a),matched_saved_results=True),indent=2))
print('Development smoke matched six saved score rows')
