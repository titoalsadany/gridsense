import importlib.util
import json
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "compare_v01", Path(__file__).resolve().parents[1] / "scripts" / "compare_v01.py")
compare = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(compare)


def _tree(root, doc):
    (root / "s1").mkdir(parents=True)
    (root / "s1" / "metrics.json").write_text(json.dumps(doc), encoding="utf-8")
    return root


def _pair(tmp_path, old, new):
    return _tree(tmp_path / "ref", old), _tree(tmp_path / "new", new)


def test_identical_apart_from_runtime_and_tiny_noise_passes(tmp_path, capsys):
    ref, new = _pair(tmp_path,
                     {"runtime_s": 1.0, "a": {"x": 100.0, "y": 0.5}, "l": [1, 2]},
                     {"runtime_s": 9.0, "a": {"x": 100.00001, "y": 0.5 + 1e-9}, "l": [1, 2]})
    assert compare.main([str(ref), str(new)]) == 0


def test_difference_fails_and_prints_old_and_new(tmp_path, capsys):
    ref, new = _pair(tmp_path, {"a": {"x": 100.0}}, {"a": {"x": 101.0}})
    assert compare.main([str(ref), str(new)]) == 1
    assert "/a/x: 100.0 -> 101.0" in capsys.readouterr().out


def test_allowed_prefix_is_expected_and_exit_zero(tmp_path, capsys):
    ref, new = _pair(tmp_path, {"forecast": {"mae": 1.0}, "pf": 2.0},
                     {"forecast": {"mae": 2.0}, "pf": 2.0})
    assert compare.main([str(ref), str(new), "--allow", "/forecast"]) == 0
    assert "[expected] /forecast/mae" in capsys.readouterr().out
    ref2, new2 = _pair(tmp_path / "b", {"forecast": 1.0, "pf": 2.0}, {"forecast": 1.0, "pf": 3.0})
    assert compare.main([str(ref2), str(new2), "--allow", "/forecast"]) == 1


def test_allow_without_leading_slash_and_segment_boundary(tmp_path):
    ref, new = _pair(tmp_path, {"forecast": {"mae": 1.0}}, {"forecast": {"mae": 2.0}})
    assert compare.main([str(ref), str(new), "--allow", "forecast"]) == 0
    ref2, new2 = _pair(tmp_path / "b", {"forecast_x": 1.0}, {"forecast_x": 2.0})
    assert compare.main([str(ref2), str(new2), "--allow", "forecast"]) == 1
    assert compare.main([str(ref2), str(new2), "--allow", "/forecast_x"]) == 0
