"""WPuQ loader: the measured 15-min household, heat-pump, transformer and PV data of Schlemminger et al. (2022),
Scientific Data 9:56, Zenodo 10.5281/zenodo.5642902 (CC BY 4.0), read from the PyTables HDF5 files with h5py.

Spec: docs/specs/2026-12-14-meters-wpuq-loader.md. Missing values stay NaN (never filled); a table whose `index`
is duplicated, out of order or not on the 900 s step is an error.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
import re
import tomllib
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

from . import recipe

YEARS = (2018, 2019, 2020)
STEP_S = 900
LICENCE = "CC BY 4.0"
DOI = "10.5281/zenodo.5642902"
METERS = "wpuq_15min.parquet"
WEATHER = "wpuq_weather_15min.parquet"
_KIND = {"HOUSEHOLD": "home", "HEATPUMP": "heat_pump"}
_WEATHER_VARS = {"temp_c": ("WEATHER_TEMPERATURE_TOTAL", "TEMPERATURE:TOTAL"),
                 "ghi_wm2": ("WEATHER_SOLAR_IRRADIANCE_GLOBAL", "SOLAR_IRRADIANCE:GLOBAL")}
_VERSIONS = ("h5py", "numpy", "pandas", "pyarrow", "gridsense")
SPLIT_CONFIG = Path(__file__).resolve().parents[2] / "configs" / "wpuq" / "split.toml"
SPLIT_PARTS = ("train", "validation", "test")
WEATHER_METHOD = ("the yearly files follow the local-time year (each starts with the previous year's last UTC hour), "
                  "so all files are read together and binned once onto the 15-min UTC grid of the years covered; "
                  "readings at the same timestamp are averaged first, then the distinct timestamps in "
                  "[t, t + 15 min) are averaged; a step with no reading is NaN; readings outside the grid are dropped")


def default_raw_dir(root: str | Path | None = None) -> Path:
    """Where the downloaded WPuQ files live: <data root>/raw/wpuq."""
    return recipe.data_root(root) / "raw" / "wpuq"


def _check_index(index: np.ndarray, where: str) -> None:
    step = np.diff(index)
    if (step == 0).any():
        raise ValueError(f"{where}: duplicate index at {pd.to_datetime(index[1:][step == 0][0], unit='s')}")
    if (step < 0).any():
        raise ValueError(f"{where}: index is not increasing at {pd.to_datetime(index[1:][step < 0][0], unit='s')}")
    if (step != STEP_S).any():
        bad = step[step != STEP_S][0]
        raise ValueError(f"{where}: step of {bad} s, expected {STEP_S} s")


def _meter(table: h5py.Dataset, where: str, meter_id: str, kind: str, pv_home: bool) -> pd.DataFrame:
    rows = table[()]
    names = rows.dtype.names
    index = rows["index"].astype(np.int64)
    _check_index(index, where)
    volts = [n for n in ("U_1", "U_2", "U_3") if n in names]
    v = (pd.DataFrame({n: rows[n] for n in volts}).mean(axis=1, skipna=True).to_numpy() if volts
         else np.full(len(index), np.nan))
    return pd.DataFrame({
        "time": pd.to_datetime(index, unit="s", utc=True),
        "id": meter_id,
        "kind": kind,
        "p_kw": rows["P_TOT"] / 1000.0,
        "q_kvar": rows["Q_TOT"] / 1000.0,
        "v_v": v,
        "pv_home": pv_home,
    })


def read_year(path: str | Path) -> pd.DataFrame:
    """One `<year>_data_15min.hdf5` file as a tidy table: time (UTC), id, kind, p_kw, q_kvar, v_v, pv_home.

    Ids: `SFHnn` (home), `SFHnn_HP` (its heat pump), `TRANSFORMER`, `PV_EAST|PV_SOUTH|PV_WEST`. `v_v` is the mean
    of the available phase voltages (NaN if none, e.g. heat pumps). `pv_home` is True for both meters of a
    WITH_PV home."""
    parts = []
    with h5py.File(path, "r") as f:
        for top, pv_home in (("NO_PV", False), ("WITH_PV", True)):
            for home in sorted(f.get(top, {})):
                for sub, kind in _KIND.items():
                    if sub in f[top][home]:
                        meter_id = home if kind == "home" else f"{home}_HP"
                        where = f"{Path(path).name}:{top}/{home}/{sub}"
                        parts.append(_meter(f[top][home][sub]["table"], where, meter_id, kind, pv_home))
        tr = "MISC/ES1/TRANSFORMER/table"
        parts.append(_meter(f[tr], f"{Path(path).name}:{tr}", "TRANSFORMER", "transformer", False))
        inverters = f["MISC/PV1/PV/INVERTER"]
        for side in sorted(inverters):
            parts.append(_meter(inverters[side]["table"], f"{Path(path).name}:INVERTER/{side}", f"PV_{side}",
                                "pv", False))
    df = pd.concat(parts, ignore_index=True)
    df["id"] = df["id"].astype("category")
    df["kind"] = df["kind"].astype("category")
    return df


def _year_of(path: Path) -> int:
    return int(Path(path).name[:4])


def read_weather(paths: list[str | Path]) -> pd.DataFrame:
    """The `<year>_weather.hdf5` files together as time (UTC 15-min grid from the first to the last file's year),
    temp_c, ghi_wm2 (see WEATHER_METHOD). All files are concatenated before binning, so the readings a file holds
    for the previous UTC year fill that year's last bins."""
    paths = [Path(p) for p in paths]
    years = sorted(_year_of(p) for p in paths)
    grid = pd.date_range(f"{years[0]}-01-01", f"{years[-1] + 1}-01-01", freq="15min", inclusive="left", tz="UTC")
    out = pd.DataFrame({"time": grid})
    for col, (group, field) in _WEATHER_VARS.items():
        series = []
        for path in paths:
            with h5py.File(path, "r") as f:
                rows = f[f"WEATHER_SERVICE/IN/{group}/table"][()]
            series.append(pd.Series(rows[field],
                                    index=pd.to_datetime(rows["index"].astype(np.int64), unit="ns", utc=True)))
        s = pd.concat(series)
        s = s.groupby(level=0).mean()                     # same timestamp (also across files) averaged
        s = s.groupby(s.index.floor("15min")).mean()      # distinct readings in [t, t + 15 min)
        out[col] = s.reindex(grid).to_numpy()
    return out


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _versions() -> dict:
    out = {"python": platform.python_version()}
    out.update({name: importlib.metadata.version(name) for name in _VERSIONS if name != "gridsense"})
    from . import __version__
    out["gridsense"] = __version__
    return out


def build(raw_dir: str | Path | None = None, root: str | Path | None = None, force: bool = False) -> Path:
    """All three years into <data root>/wpuq/{wpuq_15min,wpuq_weather_15min}.parquet plus card.json.
    An existing build is reused unless `force`. Returns the wpuq folder."""
    raw = Path(raw_dir) if raw_dir is not None else default_raw_dir(root)
    out = recipe.data_root(root) / "wpuq"
    if not force and all((out / name).is_file() for name in (METERS, WEATHER, "card.json")):
        return out
    files = [raw / f"{y}_{s}.hdf5" for y in YEARS for s in ("data_15min", "weather")]
    missing = [str(p) for p in files if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"WPuQ raw files missing: {', '.join(missing)} (download from Zenodo DOI {DOI})")
    meters = pd.concat([read_year(raw / f"{y}_data_15min.hdf5") for y in YEARS], ignore_index=True)
    for col in ("id", "kind"):
        meters[col] = meters[col].astype("category")
    weather = read_weather([raw / f"{y}_weather.hdf5" for y in YEARS])
    out.mkdir(parents=True, exist_ok=True)
    (out / "card.json").unlink(missing_ok=True)   # the card is written last: no card means no valid build
    for df, name in ((meters, METERS), (weather, WEATHER)):
        tmp = out / (name + ".tmp")
        df.to_parquet(tmp, index=False)
        tmp.replace(out / name)
    year = meters["time"].dt.year
    rows = {str(y): {str(k): int(n) for k, n in g["kind"].value_counts().sort_index().items() if n}
            for y, g in meters.groupby(year)}
    card = {
        "source": "WPuQ, Schlemminger et al., Scientific Data 9:56 (2022)",
        "doi": DOI,
        "licence": LICENCE,
        "files": {p.name: str(p) for p in files},
        "sha256": {p.name: _sha256(p) for p in files},
        "outputs": {name: str(out / name) for name in (METERS, WEATHER)},
        "rows": rows,
        "weather_rows": {str(y): int(n) for y, n in weather["time"].dt.year.value_counts().sort_index().items()},
        "units": {"p_kw": "kW (P_TOT W / 1000)", "q_kvar": "kvar (Q_TOT var / 1000)",
                  "v_v": "V, mean of the available phase voltages U_1..U_3", "temp_c": "degC",
                  "ghi_wm2": "W/m2", "time": "UTC, start of the 15-min step"},
        "weather_method": WEATHER_METHOD,
        "missing": "NaN, never filled",
        "versions": _versions(),
    }
    (out / "card.json").write_text(json.dumps(card, indent=2), encoding="utf-8")
    return out


def load(root: str | Path | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(meters, weather) from a build; FileNotFoundError when not built."""
    out = recipe.data_root(root) / "wpuq"
    if not (out / "card.json").is_file():
        raise FileNotFoundError(f"WPuQ is not built in {out}; run: python -m gridsense wpuq build")
    return pd.read_parquet(out / METERS), pd.read_parquet(out / WEATHER)


def split(name: str, path: str | Path | None = None) -> dict[str, tuple[pd.Timestamp, pd.Timestamp]]:
    """A named time split from configs/wpuq/split.toml: {part: (first step, last step)}, both inclusive, UTC.

    Each part is `[first date, last date]` in the TOML (inclusive): first step is 00:00 of the first date, last step
    23:45 of the last date. ValueError when a part ends before it starts, parts overlap, they are not in the order
    train < validation < test, a part leaves the data range (YEARS) or a date is not a bare YYYY-MM-DD; KeyError
    for an unknown name."""
    cfg = tomllib.loads(Path(path or SPLIT_CONFIG).read_text(encoding="utf-8"))
    if name not in cfg:
        raise KeyError(f"split {name!r} not in {path or SPLIT_CONFIG}; have {sorted(cfg)}")
    if sorted(cfg[name]) != sorted(SPLIT_PARTS):
        raise ValueError(f"split {name!r}: parts must be exactly {SPLIT_PARTS}, got {sorted(cfg[name])}")
    last_step = pd.Timedelta(days=1) - pd.Timedelta(seconds=STEP_S)
    parts = {}
    for part in SPLIT_PARTS:
        for d in cfg[name][part]:
            if not (isinstance(d, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d)):
                raise ValueError(f"split {name!r}: {part} date {d!r} must be a bare date YYYY-MM-DD (no time)")
        first, last = (pd.Timestamp(d, tz="UTC") for d in cfg[name][part])
        if last < first:
            raise ValueError(f"split {name!r}: {part} ends before it starts (not chronological)")
        parts[part] = (first, last + last_step)
    spans = list(parts.items())
    for i, (a, (a0, a1)) in enumerate(spans):
        for b, (b0, b1) in spans[i + 1:]:
            if a0 <= b1 and b0 <= a1:
                raise ValueError(f"split {name!r}: {a} and {b} overlap")
    for (a, (_, a1)), (b, (b0, _)) in zip(spans, spans[1:]):
        if b0 <= a1:
            raise ValueError(f"split {name!r}: {b} starts before {a} ends (not chronological)")
    lo = pd.Timestamp(f"{YEARS[0]}-01-01", tz="UTC")
    hi = pd.Timestamp(f"{YEARS[-1] + 1}-01-01", tz="UTC") - pd.Timedelta(seconds=STEP_S)
    for part, (first, last) in parts.items():
        if first < lo or last > hi:
            raise ValueError(f"split {name!r}: {part} {first} .. {last} is outside the data range {lo} .. {hi}")
    return parts
