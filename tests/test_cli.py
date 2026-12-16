import json
import shutil
import warnings

import pytest

warnings.filterwarnings("ignore")

from conftest import requires_gridform  # noqa: E402
from gridsense import bench, datasets, recipe  # noqa: E402
from gridsense.__main__ import main  # noqa: E402

D = "datasets"
ONE = 'networks = ["urban6"]\nev_shares = [0.0]\nseeds = [0]\n\ndefault = { ev_shares = [0.0], seeds = [0] }\n'


@pytest.fixture
def small_recipe(tmp_path, monkeypatch):
    """The default recipe cut down to urban6 at ev 0 (one dataset), so --default stays quick."""
    text = recipe.DEFAULT_RECIPE.read_text(encoding="utf-8")
    body = text[text.index("[ev]"):]
    path = tmp_path / "small.toml"
    path.write_text(ONE + "\n" + body, encoding="utf-8")
    monkeypatch.setattr(recipe, "DEFAULT_RECIPE", path)
    return path


@pytest.fixture(scope="module")
def built_root(tmp_path_factory):
    root = tmp_path_factory.mktemp("cli")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("GRIDSENSE_DATA", str(root))
        assert main(["data", "build", "urban6-ev00-s0"]) == 0
    return root


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    return tmp_path


def test_list_prints_24_ids_with_state(root, capsys):
    assert main(["data", "list"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 24   # no external EV fleet on the 2024/2034 grids (spec 2026-12-14)
    assert all(line.split()[1] == "missing" for line in lines)
    assert lines[0].split()[0] == "urban6-ev00-s0"


def test_list_shows_built_and_failed(root, capsys):
    (root / D / "urban6-ev00-s0").mkdir(parents=True)
    (root / D / "rural3-ev00-s0.failed").mkdir()
    main(["data", "list"])
    states = dict(line.split() for line in capsys.readouterr().out.strip().splitlines())
    assert states["urban6-ev00-s0"] == "built"
    assert states["rural3-ev00-s0"] == "failed"
    assert states["urban6-ev25-s0"] == "missing"


@pytest.mark.parametrize("argv", [[], ["run"], ["run", "a", "b"], ["frob"], ["data"], ["data", "build"],
                                  ["data", "frob"], ["data", "card"], ["data", "clean"]])
def test_usage_errors_exit_2(argv, root):
    assert main(argv) == 2


def test_unknown_id_exit_2(root, capsys):
    for argv in (["data", "build", "nope"], ["data", "card", "nope"], ["data", "clean", "nope"]):
        assert main(argv) == 2
    assert "unknown dataset id" in capsys.readouterr().err


def test_build_continues_past_failure_and_exits_1(root, monkeypatch, capsys):
    calls = []

    def fake(spec, rec, root=None, force=False, timings=None):
        calls.append(spec.id)
        if spec.id == "urban6-ev00-s0":
            raise datasets.BuildFailed(spec.id, ["too bad"])
        return root

    monkeypatch.setattr(datasets, "build", fake)
    assert main(["data", "build", "urban6-ev00-s0", "rural3-ev00-s0"]) == 1
    out = capsys.readouterr()
    assert calls == ["urban6-ev00-s0", "rural3-ev00-s0"]
    assert "too bad" in out.out + out.err


def test_size_estimate_default_and_measured(root, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(datasets, "build", lambda spec, rec, root=None, force=False, timings=None: root)
    monkeypatch.setattr(bench, "OUT_DIR", tmp_path / "none")
    main(["data", "build", "urban6-ev00-s0", "rural3-ev00-s0"])
    assert "120 MB" in capsys.readouterr().out
    out_dir = tmp_path / "res"
    out_dir.mkdir()
    (out_dir / "metrics.json").write_text(json.dumps({"networks": {"urban6": {"mb": 10.0}}}))
    monkeypatch.setattr(bench, "OUT_DIR", out_dir)
    main(["data", "build", "urban6-ev00-s0", "rural3-ev00-s0"])
    assert "70 MB" in capsys.readouterr().out    # 10 measured + 60 default


@requires_gridform
def test_card_prints_status_after_build(built_root, monkeypatch, capsys):
    monkeypatch.setenv("GRIDSENSE_DATA", str(built_root))
    assert main(["data", "card", "urban6-ev00-s0"]) == 0
    assert "Status: **ok**" in capsys.readouterr().out


@requires_gridform
def test_card_of_missing_dataset_exit_1(root):
    assert main(["data", "card", "urban6-ev00-s0"]) == 1


def test_card_of_failed_dataset_prints_why(root, capsys):
    failed = root / D / "urban6-ev00-s0.failed"
    failed.mkdir(parents=True)
    (failed / "card.json").write_text(json.dumps({"status": "failed", "reasons": ["fast power flow diverged"]}),
                                      encoding="utf-8")
    (failed / "card.md").write_text("# Data card: urban6-ev00-s0\n\n- Status: **failed**\n"
                                    "  - fast power flow diverged\n", encoding="utf-8")
    assert main(["data", "card", "urban6-ev00-s0"]) == 1
    out = capsys.readouterr()
    assert "Status: **failed**" in out.out and "fast power flow diverged" in out.out
    assert "failed" in out.err and "not built" not in out.err


@requires_gridform
def test_clean_removes_only_that_id(built_root, tmp_path, monkeypatch, capsys):
    root = tmp_path / "copy"
    shutil.copytree(built_root, root)
    other = root / D / "urban6-ev50-s0"
    other.mkdir()
    (other / "keep").write_text("x")
    for suffix in (".partial", ".failed", ".old"):
        (root / D / f"urban6-ev00-s0{suffix}").mkdir()
    monkeypatch.setenv("GRIDSENSE_DATA", str(root))
    assert main(["data", "clean", "urban6-ev00-s0"]) == 0
    assert "urban6-ev00-s0.failed" in capsys.readouterr().out
    assert [p.name for p in (root / D).iterdir()] == ["urban6-ev50-s0"]
    assert (other / "keep").exists()


@requires_gridform
def test_default_build_from_simbench_source_is_ok(built_root, small_recipe, tmp_path, monkeypatch):
    """SimBench is the default source now (spec 2026-12-14), so a --default build from it is not an error."""
    root = tmp_path / "copy"
    shutil.copytree(built_root, root)
    monkeypatch.setenv("GRIDSENSE_DATA", str(root))
    assert main(["data", "build", "--default"]) == 0
    card = json.loads((root / D / "urban6-ev00-s0" / "card.json").read_text(encoding="utf-8"))
    assert card["source_kind"] == "simbench"


@requires_gridform
def test_bench_urban6(root, tmp_path, capsys):
    out = tmp_path / "bench_out"
    assert main(["data", "bench", "--networks", "urban6", "--out", str(out)]) == 0
    m = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    row = m["networks"]["urban6"]
    for key in ("load_s", "solve_s", "validate_s", "write_s", "peak_mb", "bytes", "mb"):
        assert row[key] > 0, key
    assert row["source_kind"] == "simbench"
    for key in ("max_abs_diff_vm_pu", "max_abs_diff_line_loading_pct", "max_abs_diff_trafo_loading_pct"):
        assert 0 <= row[key] < 1e-3, key
    assert row["max_abs_diff_vm_pu"] < datasets.VM_TOL_PU
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "max vm diff p.u." in report and "simbench" in report
    assert {"versions", "cpu", "date"} <= set(m)
    assert "urban6" in (out / "report.md").read_text(encoding="utf-8")
    assert not (root / bench.BENCH_DIR).exists()
    assert not (root / D).exists() or not list((root / D).iterdir())   # the user's datasets are untouched


def test_build_continues_past_unexpected_error(root, monkeypatch, capsys):
    calls = []

    def fake(spec, rec, root=None, force=False, timings=None):
        calls.append(spec.id)
        if spec.id == "urban6-ev25-s0":
            raise ValueError("boom in the build")
        return root

    monkeypatch.setattr(datasets, "build", fake)
    assert main(["data", "build", "urban6-ev00-s0", "urban6-ev25-s0", "urban6-ev50-s0"]) == 1
    out = capsys.readouterr()
    assert calls == ["urban6-ev00-s0", "urban6-ev25-s0", "urban6-ev50-s0"]
    assert "boom in the build" in out.out
    assert "usage" not in (out.out + out.err).lower() and "python -m gridsense run" not in out.err


def test_run_does_not_swallow_errors(monkeypatch):
    import gridsense.study

    def boom(config):
        raise ValueError("bad config content")

    monkeypatch.setattr(gridsense.study, "run", boom)
    with pytest.raises(ValueError, match="bad config content"):
        main(["run", "x.toml"])


def test_forecast_run_cli(tmp_path, monkeypatch, capsys):
    from forecast_fakes import fake_loader, write_config
    cfg = write_config(tmp_path / "c.toml", targets='["trafo_loading"]', intervals_min="[60]",
                       horizons_min="[60]", generalisation="[]")
    monkeypatch.setattr(datasets, "load", fake_loader())
    assert main(["forecast", "run", str(cfg), "--out", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "fake_study" / "metrics.json").is_file()
    assert main(["forecast", "run", str(tmp_path / "nope.toml")]) == 2
    assert "nope.toml" in capsys.readouterr().err
    monkeypatch.setattr(datasets, "load", fake_loader(missing={"fake3"}))
    assert main(["forecast", "run", str(cfg), "--out", str(tmp_path / "out2")]) == 1
    assert "gridsense data build" in capsys.readouterr().err


def test_malformed_metrics_falls_back(root, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(datasets, "build", lambda spec, rec, root=None, force=False, timings=None: root)
    (tmp_path / "metrics.json").write_text("{not json")
    monkeypatch.setattr(bench, "OUT_DIR", tmp_path)
    assert main(["data", "build", "urban6-ev00-s0"]) == 0
    out = capsys.readouterr().out
    assert "ignoring unreadable" in out and "60 MB" in out


def test_bench_refuses_foreign_folder_and_cleans_marked_one(root, tmp_path):
    rec = recipe.load_recipe(recipe.DEFAULT_RECIPE)
    foreign = root / bench.BENCH_DIR
    foreign.mkdir()
    (foreign / "mine.txt").write_text("x")
    with pytest.raises(RuntimeError, match="not created by the benchmark"):
        bench.run(rec, root, ["urban6"], tmp_path / "o")
    assert (foreign / "mine.txt").exists()


def test_bench_reports_build_failure_and_cleans_up(root, monkeypatch, tmp_path, capsys):
    def fail(spec, rec, root=None, force=False, timings=None):
        raise datasets.BuildFailed(spec.id, ["nope"])

    monkeypatch.setattr(datasets, "build", fail)
    assert main(["data", "bench", "--networks", "urban6", "--out", str(tmp_path / "o")]) == 1
    assert "nope" in capsys.readouterr().err
    assert not (root / bench.BENCH_DIR).exists()


def test_bench_unknown_network_is_usage_error(root, capsys):
    assert main(["data", "bench", "--networks", "bogus"]) == 2
    assert "unknown dataset id" in capsys.readouterr().err
    assert not (root / bench.BENCH_DIR).exists()


def test_bench_deletes_marked_leftover(root, monkeypatch, tmp_path):
    def stub(spec, rec, root=None, force=False, timings=None):
        folder = root / "datasets" / spec.id
        folder.mkdir(parents=True)
        (folder / "x").write_text("data")
        (folder / "card.json").write_text(json.dumps({"source_kind": "gridform", "powerflow": {"validation": {
            "max_abs_diff_vm_pu": 0.0, "max_abs_diff_line_loading_pct": 0.0,
            "max_abs_diff_trafo_loading_pct": 0.0}}}), encoding="utf-8")
        for stage in bench.STAGES:
            if timings is not None:
                timings[stage] = 0.1
        return folder

    monkeypatch.setattr(datasets, "build", stub)
    left = root / bench.BENCH_DIR
    left.mkdir()
    (left / bench.MARKER).write_text("ours")
    (left / "junk").write_text("old")
    assert main(["data", "bench", "--networks", "urban6", "--out", str(tmp_path / "o")]) == 0
    assert not left.exists()


def test_bench_report_row_has_one_cell_per_column():
    row = {"id": "urban6-ev50-s0", "load_s": 0.3, "solve_s": 1.6, "validate_s": 0.8, "write_s": 0.7,
           "total_s": 3.4, "peak_mb": 425.5, "bytes": 1, "mb": 20.79, "source_kind": "gridform",
           "max_abs_diff_vm_pu": 7.4e-09, "max_abs_diff_line_loading_pct": 1.1e-05,
           "max_abs_diff_trafo_loading_pct": 4.4e-06}
    m = {"date": "2026-12-11", "cpu": "cpu", "platform": "os", "versions": {"numpy": "x"},
         "networks": {"urban6": row}}
    lines = bench._report(m).splitlines()
    header = next(line for line in lines if line.startswith("| network"))
    body = next(line for line in lines if line.startswith("| urban6"))
    cells = [c.strip() for c in body.strip("|").split("|")]
    assert len(cells) == len(header.strip("|").split("|"))
    assert cells[-4:] == ["gridform", "7.4e-09", "1.1e-05", "4.4e-06"]
