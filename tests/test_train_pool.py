import numpy as np
import pytest
torch = pytest.importorskip("torch")
from gridsense.suite import neural as nn


def test_validation_gaps_do_not_remove_training_data():
    torch.set_num_threads(1)
    cfg = dict(hidden=3, lr=.002, epochs=1, updates=5, batch=2, patience=1, val_samples=4)
    def series(value):
        y = np.arange(60,dtype=float)
        y[30:] = value
        return nn.Series(y,np.zeros((60,5)),30,"cpu",8),30,60
    def train(value):
        m,_ = nn.fit([series(value),series(10)],cfg,0,"cpu")
        return m.head.weight
    assert torch.equal(train(np.nan),train(99))
    with pytest.raises(ValueError,match="selection"):
        nn.fit([series(np.nan)],cfg,0,"cpu")
