import numpy as np
import pytest
from gridsense import monitoring as m, detection


def test_future_mutation():
    x=np.random.default_rng(42).normal(size=(50,96))
    y=x.copy()
    y[35,50:]=400
    y[36:]=np.nan
    def compute(z):
        med,s=m.history(z)
        return m.features(z,med,s,np.vstack([np.zeros(7),z[:-1,-7:]]))
    assert np.allclose(compute(x)[35,:50],compute(y)[35,:50],equal_nan=True)
    assert np.isnan(m.history(x)[0][:14]).all()


def test_rules_at_midnight():
    x=np.ones((2,96))
    x[:,20:24]=0
    x[:,30:33]=np.nan
    x[:,38:45]=-2
    r=m.rules(x,np.ones((2,7)),np.array([False,True]))
    assert r["flat"][0,0] and not r["zero_run"][0,22] and r["zero_run"][0,23]
    assert r["missing"].sum()==6 and not r["flat"][0,32]
    assert not r["daytime_export"][0].any() and r["daytime_export"][1].sum()==7


def test_budget_and_ties():
    x=np.arange(9600.).reshape(100,96)
    a,b=m.calibrate({"x":x},.02)
    assert (x.max(1)>b["x"]).sum()<=2
    assert np.array_equal(a["x"],x.max(1))
    with pytest.raises(ValueError):
        m.calibrate({"x":x*np.nan},.02)


def test_paired_no_mutation():
    x=np.arange(8*96.).reshape(8,96)
    original=x.copy()
    y,spans=m.inject(x,m.KINDS,2)
    assert np.array_equal(x,original)
    assert np.allclose(y,m.inject(x,m.KINDS,2)[0],equal_nan=True)
    for i,(a,b) in enumerate(spans):
        assert np.array_equal(y[i,:a],x[i,:a]) and np.array_equal(y[i,b:],x[i,b:])
        assert not np.array_equal(y[i,a:b],x[i,a:b])


def test_window_counts():
    a=np.zeros((3,96),bool)
    a[0,2]=True
    b=a.copy()
    b[1,3]=True
    b[2,5]=True
    r=m.evaluate(a,b,np.array([[2,5]]*3),np.ones(3,bool))
    assert (r["tp"],r["fp"],r["fn"],r["new_hits"],r["delay_min"])==(2,1,1,1,22.5)
    assert r["precision"]==pytest.approx(2/3)


def test_labels():
    r=dict(run="abc",index="1",decision="normal")
    assert detection.parse([r],"abc",3)=={1:"normal"}
    for rows in ([r,r],[dict(r,index="-1")],[dict(r,decision="bogus")],[dict(r,run="other")]):
        with pytest.raises(ValueError):
            detection.parse(rows,"abc",3)


def test_monitor_cli(monkeypatch):
    import gridsense.__main__ as cli
    seen=[]
    monkeypatch.setattr(detection,"write_run",seen.append)
    assert cli.main(["monitor","run"])==0 and seen==["results"]

def test_sustained_across_midnight():
    y=np.ones((1,96))
    y[0,2]=0
    z=m.sustained(y,np.zeros_like(y),np.ones((1,7)))
    assert z[0,0]==1 and z[0,9]==0 and z[0,10]==1
    y[0,11:]=100
    assert np.array_equal(m.sustained(y,np.zeros_like(y),np.ones((1,7)))[:,:11],z[:,:11])


def test_review_roundtrip(tmp_path,monkeypatch):
    import json
    monkeypatch.setattr(detection.recipe,"data_root",lambda:tmp_path)
    key="0123456789abcdef"
    folder=tmp_path/"monitoring"/"detection"/key
    folder.mkdir(parents=True)
    (folder/"days.json").write_text(json.dumps(dict(queue=[0,1],rows=[dict(reason={"monitor":0}),dict(reason={})])))
    (tmp_path/"detection").mkdir()
    (tmp_path/"detection"/"metrics.json").write_text(json.dumps(dict(run=key)))
    file=tmp_path/"input.csv"
    file.write_text("run,index,decision\n"+key+",0,confirmed\n"+key+",1,uncertain\n")
    for _ in range(2):
        counts=detection.review(file,tmp_path,"test")
        assert counts["flagged"]["confirmed_fraction"]==1 and counts["control"]["confirmed_fraction"] is None
    assert len((folder/"labels.csv").read_text().splitlines())==3
    file.write_text("run,index,decision\n"+key+",0,reset\n")
    assert detection.review(file,tmp_path,"test")["flagged"]["adjudicated"]==0
