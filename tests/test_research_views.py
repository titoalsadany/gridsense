"""Verify study selection and the portable Power BI score snapshot."""
import base64
import json
import re
from pathlib import Path
import pandas as pd
import pytest
from gridsense import dashboard as d


def test_research_selects_independent_by_default_and_rejects_unknown_study():
    study=d.Study.__new__(d.Study)
    study.results=Path(__file__).resolve().parents[1]/'results'
    independent=study.query('/api/research',{})
    earlier=study.query('/api/research',{'study':'exploratory'})
    assert len(independent)==408 and set(r['site'] for r in independent)==set(range(22,41))
    assert len(earlier)==600 and set(r['site'] for r in earlier)==set(range(2,22))
    assert len({r['start'] for r in independent})==4
    with pytest.raises(ValueError,match='Unknown research study'):
        study.query('/api/research',{'study':'../../private'})


def test_powerbi_snapshot_matches_verified_independent_scores():
    root=Path(__file__).resolve().parents[1]
    model=json.loads((root/'powerbi/FeederBW.SemanticModel/model.bim').read_text())
    table=model['model']['tables'][0]
    query='\n'.join(table['partitions'][0]['source']['expression'])
    chunks=re.search(r'Text.Combine\(\{(.*?)\}\)',query).group(1)
    encoded=''.join(re.findall(r'"([A-Za-z0-9+/=]+)"',chunks))
    assert base64.b64decode(encoded)==(root/'results/independent_validation/scores.csv').read_text(encoding='utf8').encode('utf8')
    scores=pd.read_csv(root/'results/independent_validation/scores.csv')
    assert len(scores)==408
    # Unequal seasonal availability must affect the aggregation rule.
    assert scores.groupby('site').start.nunique().nunique()>1
    for month in ['April 2024','July 2024','October 2024','January 2025']:
        assert month in query


def test_coverage_warning_on_every_report_page():
    root=Path(__file__).resolve().parents[1]
    for page in (root/'powerbi/FeederBW.Report/definition/pages').glob('*/page.json'):
        definitions=[json.loads(p.read_text()) for p in page.parent.glob('visuals/*/visual.json')]
        warnings=[v for v in definitions if 'Study coverage warning' in json.dumps(v)]
        assert len(warnings)==1
        assert '84.78%' in json.dumps(warnings[0]) and '97.01%' in json.dumps(warnings[0])
