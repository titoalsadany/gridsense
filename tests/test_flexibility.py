import numpy as np
import pandas as pd
import pytest
from types import SimpleNamespace
from gridsense import flexibility as f, future_grid as g


def test_cannot_shift_to_before_release_or_after_deadline():
    rng=np.random.default_rng(42)
    caps=rng.uniform(.001,.022,60)
    p=rng.random((60,52))*caps[:,None]
    p[:,0:3]=0
    original=p.copy()
    for signals in (rng.random(p.shape)<.6,np.ones_like(p,bool),np.zeros_like(p,bool)):
        new=f.postpone(p,caps,signals)
        assert np.all(new>=-1e-12) and np.all(new<=caps[:,None]+1e-12)
        assert (new.cumsum(1)<=p.cumsum(1)+1e-12).all()
        assert np.allclose(new.sum(1),p.sum(1),rtol=0,atol=1e-12)
        if not signals.any():
            assert np.allclose(new,p)
    assert np.array_equal(p,original)


def test_later_warnings_do_not_change_first_decision():
    p=np.array([[.01,.01,0,0]])
    a=f.postpone(p,np.array([.01]),np.array([[True,False,False,False]]))
    b=f.postpone(p,np.array([.01]),np.array([[True,True,True,True]]))
    assert a[0,0]==b[0,0]==0 and a[0,1]==.01
    assert np.allclose(b,[[0,0,.01,.01]])


@pytest.mark.parametrize("bad",[-.01,.012,np.nan,np.inf])
def test_bad_charging_data(bad):
    with pytest.raises(ValueError):
        f.postpone(np.array([[bad]]),np.array([.011]),np.ones((1,1),bool))


def test_night_and_nonflexible_loads():
    p=np.full((2,f.YEAR),.002)
    out,stats=f.move(p,np.array([1]),np.array([.011]),np.ones(f.YEAR,bool))
    assert np.array_equal(p[0],out[0])
    untouched=np.ones(f.YEAR,bool)
    untouched[f.STARTS[:,None]+np.arange(52)]=False
    assert np.array_equal(p[:,untouched],out[:,untouched])
    assert stats["shift_kwh"]>0 and stats["max_energy_error_kwh"]<1e-7


def test_gap_guard_and_recovery():
    y=np.arange(960,dtype=float)
    y[97]=np.nan
    bad=f.bad_context(y)
    assert not bad[96] and bad[97] and bad[768] and not bad[769]


def test_index_lag():
    from gridsense.future_forecast import baseline
    t=np.arange(700,710)
    x=np.arange(1000.)
    assert np.array_equal(baseline(x,t)["persistence"],t-4)
    assert np.array_equal(baseline(x,t)["weekly"],t-672)


def test_adoption_nested_no_duplicates():
    extras=[(i,i,"HLS" if i<6 else "Air") for i in range(13)]
    for seed in range(3):
        selections=[x for s,p,x in g.subsets(extras) if s==seed]
        assert len(selections)==11 and selections[0]==() and selections[-1]==tuple(range(13))
        assert all(set(a)<=set(b) for a,b in zip(selections,selections[1:]))


def test_existing_device_rating_change_not_new():
    def grid(names,ids):
        return SimpleNamespace(net=SimpleNamespace(bus=pd.DataFrame(dict(source_name=names)),
               load=pd.DataFrame(dict(bus=ids,profile=["HLS"]*len(ids),p_mw=np.ones(len(ids))*len(ids)))))
    old=grid(["A","B"],[0])
    new=grid(["B","A"],[1,0])
    assert g.additions(old,new)==[(1,1,"HLS")]
    with pytest.raises(ValueError):
        g.additions(new,old)


def test_physical_thresholds_not_percentiles():
    x=pd.DataFrame(dict(trafo=[100,101,0,0,0],line=[100,0,101,0,0],
                        low=[.90,1,1,.89,1],high=[1.10,1,1,1,1.11]))
    assert g.breaches(x).tolist()==[False,True,True,True,True]

def test_signed_residual_is_not_charging():
    p=np.zeros((1,f.YEAR))
    p[0,f.STARTS[0]]=-4.44e-8
    out,stats=f.move(p,np.array([0]),np.array([.011]),np.ones(f.YEAR,bool))
    assert np.array_equal(out,p)
    assert stats["negative_slots"]==1 and stats["shift_kwh"]==0


def test_forecast_guard_uses_only_completed_context():
    y=np.arange(f.YEAR,dtype=float)%96
    idx=np.arange(f.FIRST,f.YEAR)
    fc=pd.DataFrame(dict(target_step=idx,truth_kw=y[idx],adapted_point=0.,adapted_upper=200.))
    _,rules=f.actions(pd.DataFrame(dict(p=y)),fc,False)
    first_gap=f.FIT+64
    assert rules["upper"][first_gap+4] and not rules["adapted"].any()
    assert rules["telemetry_gaps"][first_gap+3] and not rules["telemetry_gaps"][first_gap+4]
    assert rules["telemetry_gaps"][first_gap+16+672+4]
    fc.loc[0,"target_step"]+=1
    with pytest.raises(ValueError,match="timing"):
        f.actions(pd.DataFrame(dict(p=y)),fc,False)


def test_cannot_mistake_statistical_peak_for_violation():
    from gridsense.future_forecast import checks
    a=np.array([0.,20.,2.])
    r=checks(a,a,a,10.,np.zeros(3,bool))
    assert r["high_warned"]==1 and r["violations"]==0
    assert r["events"]["timing"]["0"]["median_advance_min"]==45
