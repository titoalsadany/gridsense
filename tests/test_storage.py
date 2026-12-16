import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from gridsense.storage import RESOLUTION, read_signal, write_signal

T = 96
INDEX = pd.date_range("2016-01-01", periods=T, freq="15min")
COLUMNS = ["a", "b", "c"]


def _values(kind, rng):
    scale = {"vm_pu": 1.0, "loading_pct": 100.0, "kw": 50.0, "kvar": 50.0, "unitless": 1.0}[kind]
    return rng.uniform(-scale, scale, size=(len(COLUMNS), T))


@pytest.mark.parametrize("kind", sorted(RESOLUTION))
def test_roundtrip_error_within_resolution(tmp_path, kind):
    values = _values(kind, np.random.default_rng(0))
    path = tmp_path / "s.parquet"
    write_signal(path, values, COLUMNS, kind, INDEX)
    df = read_signal(path, kind)
    assert list(df.columns) == COLUMNS
    assert df.index.equals(INDEX)
    assert df.to_numpy().dtype == np.float64
    err = np.abs(df.to_numpy() - values.T).max()
    assert err <= RESOLUTION[kind] / 2 + 1e-12


def test_hash_stable(tmp_path):
    values = _values("vm_pu", np.random.default_rng(1))
    h1 = write_signal(tmp_path / "a.parquet", values, COLUMNS, "vm_pu", INDEX)
    h2 = write_signal(tmp_path / "b.parquet", values, COLUMNS, "vm_pu", INDEX)
    assert h1 == h2
    changed = values.copy()
    changed[1, 5] += RESOLUTION["vm_pu"]
    h3 = write_signal(tmp_path / "c.parquet", changed, COLUMNS, "vm_pu", INDEX)
    assert h3 != h1


def test_overflow_refused(tmp_path):
    values = np.zeros((len(COLUMNS), T))
    values[0, 0] = 1e5  # 1e5 / 1e-5 = 1e10 > int32 max
    with pytest.raises(ValueError, match="vm_pu"):
        write_signal(tmp_path / "s.parquet", values, COLUMNS, "vm_pu", INDEX)


def test_kind_mismatch_refused(tmp_path):
    values = _values("kw", np.random.default_rng(2))
    path = tmp_path / "s.parquet"
    write_signal(path, values, COLUMNS, "kw", INDEX)
    with pytest.raises(ValueError, match="kvar"):
        read_signal(path, "kvar")
    assert pq.read_schema(path).metadata[b"gridsense_kind"] == b"kw"


@pytest.mark.parametrize("bad", [np.nan, np.inf])
def test_nan_refused(tmp_path, bad):
    values = np.zeros((len(COLUMNS), T))
    values[2, 3] = bad
    with pytest.raises(ValueError, match="vm_pu"):
        write_signal(tmp_path / "s.parquet", values, COLUMNS, "vm_pu", INDEX)


def test_stored_resolution_change_refused(tmp_path, monkeypatch):
    path = tmp_path / "s.parquet"
    write_signal(path, np.ones((3, T)), COLUMNS, "kw", INDEX)
    monkeypatch.setitem(RESOLUTION, "kw", 1e-2)
    with pytest.raises(ValueError, match="rebuild"):
        read_signal(path, "kw")


def test_hash_golden_vector(tmp_path):
    # Pins the hash format (shape framing, NUL-separated names, little-endian int32 time x element).
    values = np.array([[1.0, 2.0], [0.5, -1.0]])  # 2 elements x 2 steps, kw -> ints 1000, 2000, 500, -1000
    digest = write_signal(tmp_path / "g.parquet", values, ["x", "y"], "kw", INDEX[:2])
    import hashlib
    ref = hashlib.sha256(b"2x2\0" + b"x\0y\0" + np.array([[1000, 500], [2000, -1000]], "<i4").tobytes())
    assert digest == ref.hexdigest()
