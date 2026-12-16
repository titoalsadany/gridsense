"""Quantised Parquet storage for dataset signals (int32, time x element, zstd)."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# "unitless": calendar features and normalised shapes (exogenous signals), 1e-6 steps.
RESOLUTION = {"vm_pu": 1e-5, "loading_pct": 1e-3, "kw": 1e-3, "kvar": 1e-3, "unitless": 1e-6}

_KIND_KEY = b"gridsense_kind"
_RES_KEY = b"gridsense_resolution"
_INT32 = np.iinfo(np.int32)


def _resolution(kind: str) -> float:
    if kind not in RESOLUTION:
        raise ValueError(f"unknown signal kind {kind!r}; expected one of {sorted(RESOLUTION)}")
    return RESOLUTION[kind]


def _quantise(values: np.ndarray, kind: str) -> np.ndarray:
    values = np.asarray(values, dtype=np.float64)
    if not np.isfinite(values).all():
        raise ValueError(f"signal {kind!r} contains non-finite values (NaN/inf are not storable)")
    scaled = np.rint(values / _resolution(kind))
    lo, hi = float(scaled.min(initial=0.0)), float(scaled.max(initial=0.0))
    if lo < _INT32.min or hi > _INT32.max:
        raise ValueError(
            f"signal {kind!r} out of int32 range after scaling: "
            f"values {lo * RESOLUTION[kind]:g}..{hi * RESOLUTION[kind]:g}"
        )
    return scaled.astype(np.int32)


def _digest(columns: list[str], ints: np.ndarray) -> str:
    h = hashlib.sha256()
    h.update(f"{ints.shape[0]}x{ints.shape[1]}\0".encode())  # shape framing
    h.update("\0".join(columns).encode("utf-8") + b"\0")
    h.update(np.ascontiguousarray(ints, dtype="<i4").tobytes(order="C"))
    return h.hexdigest()


def write_signal(path, values: np.ndarray, columns: list[str], kind: str,
                 index: pd.DatetimeIndex) -> str:
    """Write (n_elem, T) values as int32 time x element Parquet; return the content hash."""
    values = np.asarray(values)
    if values.ndim != 2 or values.shape != (len(columns), len(index)):
        raise ValueError(f"values shape {values.shape} != ({len(columns)}, {len(index)})")
    ints = _quantise(values, kind).T  # time x element
    frame = pd.DataFrame(ints, index=index, columns=[str(c) for c in columns])
    table = pa.Table.from_pandas(frame)
    meta = dict(table.schema.metadata or {})
    meta[_KIND_KEY] = kind.encode()
    meta[_RES_KEY] = repr(RESOLUTION[kind]).encode()
    table = table.replace_schema_metadata(meta)
    pq.write_table(table, Path(path), compression="zstd")
    return _digest([str(c) for c in columns], ints)


def read_signal(path, kind: str) -> pd.DataFrame:
    """Read a stored signal back as float64 in physical units."""
    resolution = _resolution(kind)
    table = pq.read_table(Path(path))
    meta = table.schema.metadata or {}
    stored = meta.get(_KIND_KEY, b"").decode()
    if stored != kind:
        raise ValueError(f"signal kind mismatch: file holds {stored!r}, requested {kind!r}")
    stored_res = float(meta.get(_RES_KEY, b"nan").decode())
    if stored_res != resolution:
        raise ValueError(f"signal {kind!r} was stored at resolution {stored_res!r}, "
                         f"this code uses {resolution!r}; rebuild the dataset")
    frame = table.to_pandas()
    return frame.astype(np.float64) * resolution
