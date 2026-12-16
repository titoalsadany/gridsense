from pathlib import Path

import pytest

from gridsense import bridge, recipe

networks = Path(__file__).resolve().parents[1] / "configs" / "data" / "networks.toml"


def test_recipe_counts_and_ids_round_trip():
    rec = recipe.load_recipe(networks)
    # 6 networks at ev 0, plus the 2 base grids at 3 shares x 3 seeds; 2024/2034 grids get no external fleet
    assert len(rec.specs) == 6 + 2 * 3 * 3
    assert len(rec.default) == 6
    assert {s.network for s in rec.specs} == set(bridge.NETWORKS)
    for spec in rec.specs:
        assert recipe.parse_id(spec.id, rec) == spec
    assert recipe.parse_id("rural3-ev50-s1").id == "rural3-ev50-s1"
    assert recipe.DatasetSpec("urban6", 0.0, 0).id == "urban6-ev00-s0"
    assert recipe.DatasetSpec("urban6", 0.25, 2).id == "urban6-ev25-s2"


def test_recipe_ev_zero_only_first_seed_and_sections():
    rec = recipe.load_recipe(networks)
    assert {s.seed for s in rec.specs if s.ev_share == 0} == {0}
    assert all(s.seed == 0 and s.ev_share == 0 for s in rec.default)
    assert rec.ev["charger_kw"] == 11.0 and "ev_share" not in rec.ev
    assert rec.split == {"train_days": [0, 272], "validation_days": [273, 303], "test_days": [304, 365]}
    assert rec.measure["noise_rel_pq"] == 0.005
    assert "networks" in rec.raw


def test_recipe_skips_external_fleet_on_future_grids_with_a_note(tmp_path):
    text = recipe.DEFAULT_RECIPE.read_text(encoding="utf-8")
    body = text[text.index("[ev]"):]
    path = tmp_path / "r.toml"
    path.write_text('networks = ["rural3", "rural3_2034"]\nev_shares = [0.0, 0.5]\nseeds = [0, 1]\n'
                    'default = { ev_shares = [0.0, 0.5], seeds = [0] }\n\n' + body, encoding="utf-8")
    rec = recipe.load_recipe(path)    # does not raise: the refused combination is left out
    assert [s.id for s in rec.specs] == ["rural3-ev00-s0", "rural3-ev50-s0", "rural3-ev50-s1", "rural3_2034-ev00-s0"]
    assert [s.id for s in rec.default] == ["rural3-ev00-s0", "rural3-ev50-s0", "rural3_2034-ev00-s0"]
    assert len(rec.skipped) == 1 and "rural3_2034 at ev_share 0.5: refused" in rec.skipped[0]
    assert "only allowed on base grids; rural3_2034 is a SimBench 2034 scenario" in rec.skipped[0]
    with pytest.raises(ValueError, match="refused.*only allowed on base grids; rural3_2034 is a SimBench 2034"):
        recipe.parse_id("rural3_2034-ev50-s0", rec)


@pytest.mark.parametrize("bad", ["nonsense", "mars-ev50-s0", "urban6-ev33-s0", "urban6-ev50-s9", "urban6-ev50", "urban6-ev00-s1"])
def test_parse_id_rejects_bad_ids_listing_valid(bad):
    with pytest.raises(ValueError, match="urban6-ev00-s0"):
        recipe.parse_id(bad)


def test_data_root_default_created_under_home(tmp_path, monkeypatch):
    monkeypatch.delenv("GRIDSENSE_DATA", raising=False)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    root = recipe.data_root()
    assert root == (tmp_path / "gridsense-data").resolve()
    assert root.is_dir()


def test_data_root_env_override(tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path / "x" / "y"))
    assert recipe.data_root() == (tmp_path / "x" / "y").resolve()
    assert (tmp_path / "x" / "y").is_dir()


def test_data_root_refuses_onedrive(tmp_path, monkeypatch):
    target = tmp_path / "OneDrive" / "data"
    monkeypatch.setenv("GRIDSENSE_DATA", str(target))
    with pytest.raises(ValueError, match="OneDrive"):
        recipe.data_root()
    assert not target.exists()


def test_data_root_refuses_gridform_folder(tmp_path, monkeypatch):
    gf = tmp_path / "gf"
    gf.mkdir()
    monkeypatch.setenv("GRIDFORM_DATA", str(gf))
    monkeypatch.setenv("GRIDSENSE_DATA", str(gf / "sub"))
    with pytest.raises(ValueError, match="GRIDFORM"):
        recipe.data_root()
    assert not (gf / "sub").exists()


def _gridform_checkout(tmp_path, monkeypatch):
    """A fake GRIDFORM checkout laid out as <checkout>/src/gridform/data, pointed to by GRIDFORM_DATA."""
    checkout = tmp_path / "gridform"
    data = checkout / "src" / "gridform" / "data"
    data.mkdir(parents=True)
    monkeypatch.setenv("GRIDFORM_DATA", str(data))
    return checkout, data


@pytest.mark.parametrize("where", ["data", "data_child", "checkout_sibling", "checkout"])
def test_data_root_refuses_anywhere_in_gridform_checkout(where, tmp_path, monkeypatch):
    checkout, data = _gridform_checkout(tmp_path, monkeypatch)
    target = {"data": data, "data_child": data / "sub", "checkout_sibling": checkout / "gridsense-data",
              "checkout": checkout}[where]
    monkeypatch.setenv("GRIDSENSE_DATA", str(target))
    with pytest.raises(ValueError, match="GRIDFORM"):
        recipe.data_root()
    assert target in (data, checkout) or not target.exists()


def test_data_root_outside_gridform_checkout_accepted(tmp_path, monkeypatch):
    _gridform_checkout(tmp_path, monkeypatch)
    target = tmp_path / "gridsense-data"
    monkeypatch.setenv("GRIDSENSE_DATA", str(target))
    assert recipe.data_root() == target.resolve() and target.is_dir()
