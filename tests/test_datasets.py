import json
import shutil
import warnings
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

warnings.filterwarnings("ignore")

from conftest import requires_gridform  # noqa: E402
from gridsense import bridge, datasets, powerflow, recipe, scenario, topology  # noqa: E402
from gridsense.storage import RESOLUTION  # noqa: E402

EV00 = recipe.DatasetSpec("urban6", 0.0, 0)
EV50 = recipe.DatasetSpec("urban6", 0.5, 0)
D = "datasets"   # datasets live in <root>/datasets/<id>/ (spec section 7)


@pytest.fixture(scope="module")
def rec():
    return recipe.load_recipe(recipe.DEFAULT_RECIPE)


@pytest.fixture(scope="module")
def grid():
    return bridge.load("urban6")


@pytest.fixture(scope="module")
def built(tmp_path_factory, rec):
    """urban6 ev00 and ev50, built once into a module data root (via GRIDSENSE_DATA)."""
    root = tmp_path_factory.mktemp("data")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("GRIDSENSE_DATA", str(root))
        for spec in (EV00, EV50):
            datasets.build(spec, rec)
        yield root, {s.id: datasets.load(s.id, build_missing=False) for s in (EV00, EV50)}


def _card(folder):
    return json.loads((folder / "card.json").read_text(encoding="utf-8"))


@requires_gridform
def test_build_twice_same_hashes(built, rec, tmp_path, monkeypatch):
    root, _ = built
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    again = datasets.build(EV50, rec)
    first, second = _card(root / D / EV50.id), _card(again)
    assert second["input_hash"] == first["input_hash"]
    assert set(second["signals"]) == set(datasets.SIGNALS)
    for name, meta in first["signals"].items():
        assert second["signals"][name]["hash"] == meta["hash"], name
        assert (again / "signals" / f"{name}.parquet").read_bytes() == \
            (root / D / EV50.id / "signals" / f"{name}.parquet").read_bytes(), name


@requires_gridform
def test_existing_dataset_reused_unless_forced(built, rec, monkeypatch):
    root, _ = built
    monkeypatch.setenv("GRIDSENSE_DATA", str(root))
    card = root / D / EV00.id / "card.json"
    stamp = card.stat().st_mtime_ns
    assert datasets.build(EV00, rec) == root / D / EV00.id
    assert card.stat().st_mtime_ns == stamp


@requires_gridform
def test_card_contents(built, rec):
    _, ds = built
    card = ds[EV50.id].card
    for key in ("id", "status", "recipe", "simbench_code", "source", "input_hash", "grid", "ev", "signals",
                "powerflow", "split", "measure_defaults", "versions", "limits_known"):
        assert key in card, key
    assert card["status"] == "ok" and card["id"] == EV50.id
    assert card["source"].startswith("SimBench 1-LV-urban6--0-sw via the simbench package")
    assert card["source_kind"] == "simbench"
    assert card["grid"] == {"buses": 59, "lines": 57, "loads": 111, "pv": 5, "trafo_kva": 630.0, "feeders": 7,
                            "unassigned_loads": 0, "unassigned_pv": 0}
    assert card["split"] == rec.split and card["measure_defaults"] == rec.measure
    assert set(card["versions"]) == {"python", "numpy", "pandas", "pyarrow", "pandapower", "simbench", "sklearn"}
    val = card["powerflow"]["validation"]
    assert card["powerflow"]["converged_all"] and val["steps_checked"] == 41
    assert val["max_abs_diff_vm_pu"] < 1e-6 and val["pandapower_failed"] == 0
    assert "DST ignored; SimBench 2016 calendar" in card["limits_known"]
    assert card["signals"]["vm_pu"]["shape"] == [35136, 59]
    assert card["signals"]["vm_pu"]["resolution"] == RESOLUTION["vm_pu"]
    md = (built[0] / D / EV50.id / "card.md").read_text(encoding="utf-8")
    assert EV50.id in md and card["input_hash"] in md


@requires_gridform
def test_signals_and_elements(built, grid):
    ds = built[1][EV50.id]
    T = 35136
    assert set(ds.signals) == set(datasets.SIGNALS)
    assert set(ds.elements) == {"loads", "buses", "lines", "pv"}
    assert ds.mask is None
    assert ds.signals["meter_p_kw"].shape == (T, 111) and ds.signals["vm_pu"].shape == (T, 59)
    assert ds.signals["feeder_p_kw"].shape == (T, 7)
    assert list(ds.signals["exogenous"].columns) == ["tod_sin", "tod_cos", "weekday", "holiday", "pv_shape"]
    exo = ds.signals["exogenous"]
    assert exo.index[0].isoformat() == "2016-01-01T00:00:00" and exo.index.freqstr in (None, "15min", "15T")
    holidays = sorted({d.strftime("%m-%d") for d in exo.index[exo.holiday == 1].normalize()})
    assert holidays == ["01-01", "03-25", "03-28", "05-01", "05-05", "05-16", "10-03", "12-25", "12-26"]
    assert exo.weekday.iloc[0] == 4  # 2016-01-01 was a Friday
    assert abs(exo.pv_shape.max() - 1) < 1e-6 and exo.pv_shape.min() >= 0
    loads = ds.elements["loads"]
    assert list(loads.columns[:7]) == ["id", "bus", "feeder", "category", "profile", "p_rated_kw", "has_ev"]
    assert int(loads.has_ev.sum()) == ds.card["ev"]["homes"] == 51
    assert (loads.feeder.values == topology.feeder_of_bus(grid.net)[grid.net.load.bus].values).all()
    assert list(ds.elements["pv"].meter_load) == list(grid.net.load.index[topology.pv_load_map(grid.net)[1]])
    # feeder aggregates agree with the per-element signals
    feeder = ds.elements["lines"].feeder.values
    line = ds.signals["line_loading_pct"].to_numpy()
    assert np.allclose(ds.signals["feeder_max_line_loading_pct"]["2"], line[:, feeder == 2].max(1), atol=1e-9)
    bus_feeder = ds.elements["buses"].feeder.values
    vm = ds.signals["vm_pu"].to_numpy()
    assert np.allclose(ds.signals["feeder_min_vm_pu"]["0"], vm[:, bus_feeder == 0].min(1), atol=1e-9)


def test_feeder_net_power_counts_unmetered_pv():
    load_p = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])   # MW, (n_load, T)
    sgen_p = np.array([[0.5, 0.5], [0.25, 1.0]])
    out = datasets._feeder_p_kw(load_p, sgen_p, load_feeder=np.array([0, 1, -1]),
                                pv_feeder=np.array([1, 1]), n_feeders=2)
    assert np.allclose(out, [[1000.0, 2000.0], [2250.0, 2500.0]])


def test_trafo_kva_counts_parallel_units():
    net = SimpleNamespace(trafo=pd.DataFrame({"sn_mva": [0.4, 0.63], "parallel": [2, 1]}))
    assert datasets._trafo_kva(net) == pytest.approx(1430.0)


@requires_gridform
def test_build_leaves_grid_rated_values(rec, tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    seen = []
    real = bridge.load
    monkeypatch.setattr(bridge, "load", lambda *a, **k: seen.append(real(*a, **k)) or seen[-1])
    folder = datasets.build(EV00, rec)
    rated = real("urban6").net
    assert np.array_equal(seen[0].net.load.p_mw.values, rated.load.p_mw.values)
    assert np.array_equal(seen[0].net.sgen.p_mw.values, rated.sgen.p_mw.values)
    loads = datasets.load(EV00.id, build_missing=False).elements["loads"]
    assert np.allclose(loads.p_rated_kw.values, rated.load.p_mw.values * 1000)
    assert folder == tmp_path / D / EV00.id


@requires_gridform
def test_energy_bookkeeping(built, grid):
    _, ds = built
    meter_load = ds[EV00.id].elements["pv"].meter_load.values
    unmetered_kw = grid.sgen_p[meter_load == -1].sum(0) * 1000
    for d in ds.values():
        net_kw = d.signals["meter_p_kw"].sum(axis=1).to_numpy() - unmetered_kw
        losses = d.signals["trafo_p_kw"].sum(axis=1).to_numpy() - net_kw
        # each stored kW value is rounded to 1 W, so the sum of meters and trafo can be off by 0.5 W each
        n_rounded = d.signals["meter_p_kw"].shape[1] + d.signals["trafo_p_kw"].shape[1]
        assert losses.min() >= -n_rounded * 5e-4
        assert losses.max() <= 0.05 * d.card["grid"]["trafo_kva"]
        # no loads/PV on the busbar in urban6, so the feeders carry the whole net load
        n = d.signals["meter_p_kw"].shape[1] + d.signals["feeder_p_kw"].shape[1]
        assert np.abs(d.signals["feeder_p_kw"].sum(axis=1).to_numpy() - net_kw).max() <= n * 5e-4 + 1e-9


@requires_gridform
def test_ev_energy_matches_fleet(built, grid, rec):
    _, ds = built
    d50, d00 = ds[EV50.id], ds[EV00.id]
    households = np.flatnonzero((topology.load_category(grid.net) == "household").values)
    fleet = scenario.make_nested_fleet(households, 0.5, grid.steps // 96, rec.ev, EV50.seed)
    ev = scenario.uncontrolled(fleet, grid.steps)
    stored = d50.signals["ev_kw"]
    assert list(stored.columns) == [str(grid.net.load.index[h]) for h in fleet.home]
    quantised = np.rint(ev / RESOLUTION["kw"]) * RESOLUTION["kw"]
    assert abs(stored.to_numpy().sum() * 0.25 - quantised.sum() * 0.25) <= 1e-3
    assert abs(d50.card["ev"]["energy_delivered_kwh"] - ev.sum() * 0.25) <= 1e-3
    assert d50.card["ev"]["energy_wanted_kwh"] == pytest.approx(fleet.energy_kwh.sum(), abs=1e-6)
    assert d50.card["ev"]["homes"] == fleet.n
    # the EV is inside the meter: ev50 meters minus ev00 meters is the EV power at EV homes, zero elsewhere
    diff = d50.signals["meter_p_kw"] - d00.signals["meter_p_kw"]
    assert np.abs(diff[stored.columns].to_numpy() - stored.to_numpy()).max() <= 1.5e-3
    assert np.abs(diff.drop(columns=stored.columns).to_numpy()).max() <= 1e-9
    # ev00 has no EV at all
    assert d00.signals["ev_kw"].shape == (grid.steps, 0)
    assert d00.card["ev"]["homes"] == 0 and d00.card["ev"]["energy_delivered_kwh"] == 0
    assert not d00.elements["loads"].has_ev.any()


@requires_gridform
def test_failed_dataset_quarantined(rec, tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    real = powerflow.validate

    def off_by_a_millivolt(*args, **kwargs):
        return dict(real(*args, **kwargs), max_abs_diff_vm_pu=1e-3)

    monkeypatch.setattr(powerflow, "validate", off_by_a_millivolt)
    with pytest.raises(datasets.BuildFailed, match="vm"):
        datasets.build(EV00, rec)
    failed = tmp_path / D / f"{EV00.id}.failed"
    assert failed.is_dir()
    assert not (tmp_path / D / EV00.id).exists() and not (tmp_path / D / f"{EV00.id}.partial").exists()
    card = _card(failed)
    assert card["status"] == "failed" and any("vm" in r for r in card["reasons"])
    monkeypatch.setattr(powerflow, "validate", real)
    with pytest.raises(datasets.BuildFailed):
        datasets.load(EV00.id)
    assert not (tmp_path / D / EV00.id).exists()


@requires_gridform
def test_partial_folder_rebuilt(rec, tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    partial = tmp_path / D / f"{EV00.id}.partial"
    partial.mkdir(parents=True)
    (partial / "junk.txt").write_text("interrupted")
    with pytest.raises(FileNotFoundError):
        datasets.load(EV00.id, build_missing=False)   # a partial folder is never read
    out = datasets.build(EV00, rec)
    assert out == tmp_path / D / EV00.id
    assert not partial.exists() and not (out / "junk.txt").exists()
    assert _card(out)["status"] == "ok"


@requires_gridform
def test_gridform_source_marked(rec, tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_SOURCE", "gridform")
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    card = _card(datasets.build(EV00, rec))
    assert card["status"] == "ok" and card["source_kind"] == "gridform"
    assert card["source"].startswith("GRIDFORM data folder")
    assert any("source 'gridform'" in s for s in card["limits_known"])


@requires_gridform
def test_forced_rebuild_failure_keeps_valid(built, rec, tmp_path, monkeypatch):
    root, _ = built
    shutil.copytree(root / D / EV00.id, tmp_path / D / EV00.id)
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    before = datasets.load(EV00.id, build_missing=False).card["signals"]
    real = powerflow.validate
    monkeypatch.setattr(powerflow, "validate",
                        lambda *a, **k: dict(real(*a, **k), max_abs_diff_vm_pu=1e-3))
    with pytest.raises(datasets.BuildFailed, match="vm"):
        datasets.build(EV00, rec, force=True)
    monkeypatch.setattr(powerflow, "validate", real)
    assert (tmp_path / D / EV00.id).is_dir(), "the valid dataset was deleted by the failed rebuild"
    assert (tmp_path / D / f"{EV00.id}.failed").is_dir()
    assert not (tmp_path / D / f"{EV00.id}.partial").exists() and not (tmp_path / D / f"{EV00.id}.old").exists()
    with pytest.warns(UserWarning, match=r"\.failed"):
        ds = datasets.load(EV00.id, build_missing=False)
    assert ds.card["status"] == "ok"
    assert {n: s["hash"] for n, s in ds.card["signals"].items()} == {n: s["hash"] for n, s in before.items()}


@requires_gridform
def test_nonconverged_step_quarantined(rec, tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    step = 12345
    real = powerflow.FastPowerFlow.run

    def one_step_diverges(self, load_p, *args, **kwargs):
        res = real(self, load_p, *args, **kwargs)
        if load_p.shape[1] > step:        # the full-year run only, not the validation re-run
            res.converged[step] = False
        return res

    monkeypatch.setattr(powerflow.FastPowerFlow, "run", one_step_diverges)
    with pytest.raises(datasets.BuildFailed, match="did not converge"):
        datasets.build(EV00, rec)
    failed = tmp_path / D / f"{EV00.id}.failed"
    assert failed.is_dir() and not (tmp_path / D / EV00.id).exists()
    card = _card(failed)
    assert step not in card["powerflow"]["validation"]["steps"]          # the gate is not the sampled check
    assert card["powerflow"]["validation"]["fast_not_converged"] == 0
    assert card["status"] == "failed" and not card["powerflow"]["converged_all"]
    assert any("did not converge in 1 steps" in r for r in card["reasons"])


@requires_gridform
def test_leftover_old_folder_recovered(built, rec, tmp_path, monkeypatch):
    root, _ = built
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    final, old = tmp_path / D / EV00.id, tmp_path / D / f"{EV00.id}.old"
    shutil.copytree(root / D / EV00.id, old)          # a crash after <id>/ -> <id>.old/, before the new swap-in
    assert datasets.build(EV00, rec) == final       # restored, not rebuilt
    assert not old.exists() and _card(final)["status"] == "ok"
    shutil.copytree(root / D / EV00.id, old)          # a crash after the swap-in, before the clean-up
    (final / "marker").write_text("current")
    assert datasets.build(EV00, rec) == final
    assert not old.exists() and (final / "marker").exists()


@requires_gridform
def test_diverged_step_gets_failed_card(rec, tmp_path, monkeypatch):
    """A real divergence leaves NaN in the results; the build must still end in <id>.failed/ with a card."""
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    step = 12345
    real = powerflow.FastPowerFlow.run

    def one_step_nan(self, load_p, *args, **kwargs):
        res = real(self, load_p, *args, **kwargs)
        if load_p.shape[1] > step:        # the full-year run only, not the validation re-run
            res.converged[step] = False
            res.vm_pu[:, step] = np.nan
        return res

    monkeypatch.setattr(powerflow.FastPowerFlow, "run", one_step_nan)
    with pytest.raises(datasets.BuildFailed, match="did not converge"):
        datasets.build(EV00, rec)
    failed = tmp_path / D / f"{EV00.id}.failed"
    assert (failed / "card.json").is_file()
    assert not (tmp_path / D / f"{EV00.id}.partial").exists()
    assert not (tmp_path / D / EV00.id).exists()
    card = _card(failed)
    assert card["status"] == "failed" and any("did not converge in 1 steps" in r for r in card["reasons"])
    assert card["signals"] == {}


def _fake_built(root, dataset_id, source_kind):
    """A built-looking dataset folder: an ok card from `source_kind` and empty element tables."""
    folder = root / D / dataset_id
    (folder / "elements").mkdir(parents=True)
    (folder / "card.json").write_text(json.dumps({"id": dataset_id, "status": "ok", "source_kind": source_kind,
                                                  "signals": {}}), encoding="utf-8")
    for name in datasets.ELEMENTS:
        pd.DataFrame({"id": []}).to_parquet(folder / "elements" / f"{name}.parquet")
    return folder


def test_load_refuses_a_dataset_built_from_another_source(tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    _fake_built(tmp_path, EV00.id, "gridform")
    monkeypatch.setenv("GRIDSENSE_SOURCE", "simbench")
    with pytest.raises(ValueError, match=r"built from gridform, current source is simbench; rebuild with --force "
                                         r"or set GRIDSENSE_SOURCE"):
        datasets.load(EV00.id, build_missing=False)
    monkeypatch.setenv("GRIDSENSE_SOURCE", "gridform")
    assert datasets.load(EV00.id, build_missing=False).card["source_kind"] == "gridform"


def test_build_without_force_refuses_to_reuse_another_source(rec, tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    folder = _fake_built(tmp_path, EV00.id, "gridform")
    monkeypatch.setattr(bridge, "load", lambda *a, **k: pytest.fail("a grid was loaded"))
    monkeypatch.setenv("GRIDSENSE_SOURCE", "simbench")
    with pytest.raises(ValueError, match=r"built from gridform, current source is simbench; rebuild with --force"):
        datasets.build(EV00, rec)
    monkeypatch.setenv("GRIDSENSE_SOURCE", "gridform")
    assert datasets.build(EV00, rec) == folder   # same source: reused as before
