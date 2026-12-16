"""Network source selection and the refusal of double-counted EVs (spec 2026-12-14 networks loader)."""
import warnings
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

warnings.filterwarnings("ignore")

from gridsense import bridge, datasets, powerflow, recipe, scenario, study  # noqa: E402

STUDY = """name = "refused"
network = "rural3_2034"
seed = 1
[limits]
min_voltage_pu = 0.95
max_trafo_loading_pct = 100
max_line_loading_pct = 100
[risk]
alarm_trafo_loading_pct = 80
[ev]
ev_share = 0.5
"""


CHARGERS_3 = r"only allowed on base grids; rural3_2034 is a SimBench 2034 scenario \(its own chargers: 3\).*twice"


def _fake_grid(network_id, profiles):
    net = SimpleNamespace(load=pd.DataFrame({"profile": profiles}))
    return SimpleNamespace(network_id=network_id, net=net)


@pytest.fixture
def fake_load(monkeypatch):
    """bridge.load returns a grid whose loads are 2 HLS, 1 APLS, 1 H0 and 1 Air: 3 own chargers."""
    calls = []

    def load(network_id, *args, **kwargs):
        calls.append(network_id)
        return _fake_grid(network_id, ["HLS_A", "HLS_B", "APLS_1", "H0-A", "Air_1"])

    monkeypatch.setattr(bridge, "load", load)
    return calls


def test_default_source_is_simbench_and_env_can_choose(monkeypatch):
    monkeypatch.delenv("GRIDSENSE_SOURCE", raising=False)
    assert bridge.resolve_source() == "simbench"
    monkeypatch.setenv("GRIDSENSE_SOURCE", "gridform")
    assert bridge.resolve_source() == "gridform"
    assert bridge.resolve_source("simbench") == "simbench"   # an explicit argument wins
    monkeypatch.setenv("GRIDSENSE_SOURCE", "pv-magic")
    with pytest.raises(ValueError, match="unknown source"):
        bridge.resolve_source()


def test_simbench_source_never_reads_gridform(monkeypatch):
    monkeypatch.delenv("GRIDSENSE_SOURCE", raising=False)
    monkeypatch.setattr(bridge, "_from_gridform", lambda *a: pytest.fail("GRIDFORM read without being chosen"))
    monkeypatch.setattr(bridge, "_from_simbench", lambda nid, code: ("simbench", nid, code))
    assert bridge.load("urban6") == ("simbench", "urban6", "1-LV-urban6--0-sw")


def test_gridform_source_without_data_says_how_to_set_it(tmp_path, monkeypatch):
    monkeypatch.setattr(bridge, "gridform_data_dir", lambda: None)
    with pytest.raises(FileNotFoundError, match="GRIDFORM_DATA"):
        bridge.load("urban6", source="gridform")
    with pytest.raises(FileNotFoundError, match="simbench_urban6.year.npz"):
        bridge.load("urban6", source="gridform", data_dir=tmp_path)


def test_future_scenarios_and_charger_count():
    assert [n for n in bridge.NETWORKS if bridge.is_future_scenario(n)] == \
        ["urban6_2024", "urban6_2034", "rural3_2024", "rural3_2034"]
    assert bridge.own_chargers(_fake_grid("x", ["HLS_A", "APLS_1", "H0-A", "Air_1"]).net) == 2


def test_refusal_names_network_and_charger_count():
    net = _fake_grid("rural3_2034", ["HLS_A", "HLS_B", "APLS_1", "H0-A"]).net
    with pytest.raises(ValueError, match=r"rural3_2034 is a SimBench 2034 scenario \(its own chargers: 3\)"):
        scenario.refuse_double_count("rural3_2034", net, 0.5)
    scenario.refuse_double_count("rural3_2034", net, 0.0)   # the scenario's own chargers only: fine
    scenario.refuse_double_count("rural3", net, 1.0)        # base grid: an extra EV sensitivity is allowed


def test_refusal_reason_is_the_policy_not_double_counting_without_chargers():
    """urban6_2024 has no HLS/APLS loads: refused by the scenario policy, with no claim of double counting."""
    net = _fake_grid("urban6_2024", ["H0-A", "Air_1"]).net
    with pytest.raises(ValueError, match=r"only allowed on base grids; urban6_2024 is a SimBench 2024 scenario "
                                         r"\(its own chargers: 0\)") as info:
        scenario.refuse_double_count("urban6_2024", net, 0.5)
    assert "twice" not in str(info.value)
    with pytest.raises(ValueError,
                       match=r"refused.*only allowed on base grids; urban6_2024 is a SimBench 2024") as info:
        recipe.parse_id("urban6_2024-ev50-s0")
    assert "twice" not in str(info.value)


def test_load_refuses_an_existing_folder_of_a_refused_id(tmp_path, monkeypatch):
    """A folder built before the refusal existed is not read: the id is checked whether or not it is on disk."""
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    folder = tmp_path / "datasets" / "rural3_2034-ev50-s0"
    folder.mkdir(parents=True)
    (folder / "card.json").write_text('{"status": "ok", "source_kind": "simbench", "signals": {}}', encoding="utf-8")
    monkeypatch.setattr(datasets, "_read_card", lambda f: pytest.fail("a refused dataset was read"))
    with pytest.raises(ValueError, match=r"rural3_2034-ev50-s0.*refused.*only allowed on base grids"):
        datasets.load("rural3_2034-ev50-s0", build_missing=False)


def test_dataset_build_refuses_external_fleet_on_future_grid(fake_load, tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    rec = recipe.load_recipe(recipe.DEFAULT_RECIPE)
    with pytest.raises(ValueError, match=CHARGERS_3):
        datasets.build(recipe.DatasetSpec("rural3_2034", 0.5, 0), rec)
    assert fake_load == ["rural3_2034"]
    assert not (tmp_path / "datasets" / "rural3_2034-ev50-s0").exists()
    assert not (tmp_path / "datasets" / "rural3_2034-ev50-s0.partial").exists()   # refused before it is made


def test_study_refuses_external_fleet_on_future_grid(fake_load, tmp_path):
    cfg = tmp_path / "refused.toml"
    cfg.write_text(STUDY, encoding="utf-8")
    with pytest.raises(ValueError, match=CHARGERS_3):
        study.run(cfg, tmp_path / "out")
    assert fake_load == ["rural3_2034"]
    assert not (tmp_path / "out" / "refused").exists()   # refused before the results folder is made


def test_simbench_rural3_2034_loads_and_solves(monkeypatch):
    """The converted SimBench grid (no GRIDFORM) solves; its own chargers are 14 HLS + 3 APLS."""
    monkeypatch.delenv("GRIDSENSE_SOURCE", raising=False)
    grid = bridge.load("rural3_2034")
    assert grid.source.startswith("SimBench 1-LV-rural3--2-sw via the simbench package")
    assert bridge.own_chargers(grid.net) == 17
    assert grid.load_p.shape == (len(grid.net.load), 35136) and grid.sgen_p.shape == (len(grid.net.sgen), 35136)
    assert list(grid.net.bus.name[:2]) == ["station_mv", "station_lv"] and grid.net.ext_grid.vm_pu.iloc[0] == 1.0
    fpf = powerflow.FastPowerFlow(grid.net)
    res = fpf.run(grid.load_p[:, :96], grid.load_q[:, :96], grid.sgen_p[:, :96])
    assert res.converged.all()
    v = powerflow.validate(fpf, grid.load_p, grid.load_q, grid.sgen_p, [0, 17000])
    assert v["pandapower_failed"] == 0 and v["max_abs_diff_vm_pu"] < 1e-6
    assert np.isfinite(res.vm_pu).all()
