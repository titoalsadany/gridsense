from gridsense.suite import transfer as tr
import numpy as np
import pandas as pd
import torch


def test_transfer_integration(tmp_path):
    torch.set_num_threads(1)
    x = np.arange(4600)
    y = 40+np.sin(x/12)
    dates = pd.date_range("2020",periods=len(x),freq="15min",tz="UTC")
    s = tr.nn.Series(y,tr.calendar(dates),2800,"cpu",8)
    model = tr.nn.Forecaster(2)
    result = {"rows":[]}
    tr.compare(result,tmp_path,"tiny_1_0",(s,2800,3100),dates,4000,model,model,model,{})
    assert len(result["rows"]) == 3
    a = pd.read_parquet(tmp_path/"tiny_1_0_4.parquet")
    assert ((a.target-a.issue) == pd.Timedelta(minutes=45)).all()
    assert (a.tuned98 == a.scratch98).all()
    assert a.origin.min() >= dates[4000]
