import numpy as np
import pandas as pd
import pytest
from gridsense.independent_validation import quarter_hours, eligible
from gridsense.feeders import prepare


def test_minute_quality_rejects_duplicate_and_masks_infinity():
    t=pd.date_range('2024-01-01',periods=30,freq='min',tz='UTC')
    df=pd.DataFrame(dict(feeder=22,timestamp_UTC=t,active_power_kW=1.0))
    df.loc[2,'active_power_kW']=np.inf
    s=quarter_hours(df,22)
    assert np.isnan(s.iloc[0]) and s.iloc[1]==1.0
    with pytest.raises(ValueError,match='Duplicate'):
        quarter_hours(pd.concat([df,df.iloc[:1]]),22)
    with pytest.raises(ValueError,match='ID mismatch'):
        quarter_hours(df,23)


def test_common_targets_and_temporal_boundaries():
    start=pd.Timestamp('2024-07-01',tz='UTC')
    idx=pd.date_range(start-pd.Timedelta(days=365),periods=379*96,freq='15min')
    s=pd.Series(10+np.sin(np.arange(len(idx))/10),index=idx)
    cases,offsets,reasons=eligible(s,'2024-07-01')
    assert not reasons and len(offsets)==1340
    targets=[]
    for d,c in cases.items():
        i,x,b,y,tr,va,te=c
        assert i[tr[-1]+4]<start-pd.Timedelta(days=7)
        assert i[va[-1]+4]<start
        targets.append(y[offsets+d*96])
    np.testing.assert_equal(*targets)
    broken=s.copy();broken.loc[start+pd.Timedelta(days=1)]=np.nan
    _,smaller,_=eligible(broken,'2024-07-01')
    assert len(smaller)<len(offsets)


def test_future_values_do_not_change_forecast_features():
    start=pd.Timestamp('2024-07-01',tz='UTC')
    idx=pd.date_range(start-pd.Timedelta(days=90),periods=104*96,freq='15min')
    s=pd.Series(10+np.sin(np.arange(len(idx))/10),index=idx)
    a=prepare(s,start,90)
    cut=90*96+100
    s.iloc[cut+1:]=1e6
    b=prepare(s,start,90)
    np.testing.assert_equal(a[1][:cut+1],b[1][:cut+1])
    np.testing.assert_equal(a[2][:cut+1],b[2][:cut+1])


def test_code_hash_ignores_git_line_endings_but_data_hash_does_not(tmp_path):
    from gridsense.independent_validation import sha
    code = tmp_path / 'model.py'
    code.write_bytes(b'fixed settings\r\n')
    windows_hash = sha(code)
    code.write_bytes(b'fixed settings\n')
    assert sha(code) == windows_hash
    data = tmp_path / 'input.parquet'
    data.write_bytes(b'raw\r\n')
    raw_hash = sha(data)
    data.write_bytes(b'raw\n')
    assert sha(data) != raw_hash


def test_eligibility_hash_ignores_checkout_line_endings(tmp_path):
    from gridsense.independent_validation import sha
    table = tmp_path / 'eligibility.csv'
    table.write_bytes(b'eligible\r\n')
    expected = sha(table)
    table.write_bytes(b'eligible\n')
    assert sha(table) == expected
