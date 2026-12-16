import numpy as np
import pytest
torch = pytest.importorskip("torch")
from gridsense.suite import neural as n


def test_window_gaps_and_boundary():
    x = np.arange(60.)
    x[7] = np.nan
    t, m = n.origins(x, 0, 40, 4)
    assert not set(range(7,11)) & set(t)
    assert 6 in t and not m[t == 6, 0].item()
    assert t.max() == 38 and not m[:,2].any()
    assert ((t[:,None]+n.H)[m] < 40).all()
    a = n.scale(-x, 30)
    x[30:] *= 100
    assert a == n.scale(x, 30)
    with pytest.raises(ValueError):
        n.scale(np.zeros(50), 30)


def test_paired_cpu_and_reload(tmp_path):
    torch.set_num_threads(1)
    cfg = dict(hidden=4, lr=.002, epochs=2, updates=2, batch=4, patience=2, val_samples=10)
    y = np.sin(np.arange(400)/10)
    s = n.Series(y, np.zeros((400,5)), 180, "cpu", 8)
    def fit():
        return n.fit([(s,180,300)],cfg,0,"cpu")[0]
    net = fit()
    t = np.arange(300,307)
    a = n.predict(net,s,t)
    assert (np.diff(a,axis=2)>=0).all()
    assert np.array_equal(a,n.predict(fit(),s,t))
    torch.save(net.state_dict(),tmp_path/"tiny.pt")
    b = n.Forecaster(4)
    b.load_state_dict(torch.load(tmp_path/"tiny.pt", weights_only=True))
    y[307:] *= 100
    s2 = n.Series(y, np.zeros((400,5)), 180, "cpu", 8)
    assert np.array_equal(a,n.predict(b,s2,t))
