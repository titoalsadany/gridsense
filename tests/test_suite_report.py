import copy
import json
import math
import re

import pytest

from forecast_fakes import fake_loader, write_config
from gridsense.suite import report, runner
from gridsense.suite.runner import NA_INFINITE
from gridsense.suite.scoring import NA_EVENTS

NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:e[+-]?\d+)?(?![\w.])")


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    root = tmp_path_factory.mktemp("report")
    runner.run(write_config(root / "c.toml"), root / "out", loader=fake_loader())
    out = root / "out" / "fake_study"
    return out, json.loads((out / "metrics.json").read_text(encoding="utf-8"))


def _section(text: str, heading: str) -> str:
    body = text.split(f"## {heading}\n", 1)[1]
    return body.split("\n## ", 1)[0]


def _numbers(obj):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield float(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _numbers(v)
            yield from _numbers_in_text(k)
    elif isinstance(obj, list):
        for v in obj:
            yield from _numbers(v)


def _numbers_in_text(s: str):
    for part in re.split(r"[|_]", s):
        if re.fullmatch(r"\d+", part):
            yield float(part)


def test_report_states_verdict_and_her_rule(study):
    out, m = study
    text = (out / "report.md").read_text(encoding="utf-8")   # written by runner.run itself
    assert (out / "calibration.png").stat().st_size > 0
    assert ("PWCF row: the published PWCF rule (thesis 2025, §4.2.1, Eqs. 4.1-4.17); rows at horizons above 1 step apply it "
            "beyond its 1-step definition") in text
    verdict = _section(text, "Verdict")
    lines = verdict.splitlines()
    assert m["verdict"]
    for key, v in m["verdict"].items():
        target, horizon, interval, window = key.split("|")
        cells = f"| {target} | {horizon} | {interval} | {window} |"
        (line,) = [ln for ln in lines if ln.startswith(cells)]
        assert line.rstrip().endswith(f"| {v['statement']} |"), line
    assert text.index("## Verdict") < text.index("## Window")   # verdict table first
    for word in ("worst value of each hour", "next hour block", f"at most {m['max_train_rows']} training rows"):
        assert word in text


def test_report_numbers_come_from_metrics(study):
    out, m = study
    verdict = _section((out / "report.md").read_text(encoding="utf-8"), "Verdict")
    known = list(_numbers(m))
    shown = [tok for ln in verdict.splitlines() if ln.startswith("| ") and not ln.startswith("| target")
             for tok in NUMBER.findall(ln)]
    assert len(shown) >= 4 * len(m["verdict"])   # horizon, interval, PWCF success and margin per key
    for tok in shown:
        x = float(tok)
        assert any(math.isclose(x, float(f"{v:.4g}"), rel_tol=0, abs_tol=0) or x == v for v in known), tok


def test_strings_are_shown_as_text_not_numbers(study, tmp_path):
    _, m = study
    m = copy.deepcopy(m)
    bound = next(r for r in m["rows"] if r["model"] == "gbm_conformal" and r["level"] == "matched")
    bound["events"]["recall"] = NA_EVENTS
    for k in ("success", "margin", "pinball", "offset"):
        bound[k] = NA_INFINITE
    m["generalisation"].append({"train": "a", "test": "b", "target": "v_upper", "horizon_min": 15,
                                "interval_min": 15, "window": "short", "skipped": "no matched feeders"})
    report.write(tmp_path, m)
    text = (tmp_path / "report.md").read_text(encoding="utf-8")
    window = _section(text, "Window short")
    assert NA_EVENTS in window and NA_INFINITE in window
    assert "no matched feeders" in _section(text, "Generalisation")
    assert (tmp_path / "calibration.png").stat().st_size > 0


def test_reference_row_has_no_feeder_wins(study):
    out, m = study
    window = _section((out / "report.md").read_text(encoding="utf-8"), "Window short")
    ref = [ln for ln in window.splitlines() if "| pwcf | matched |" in ln]
    assert ref and all(ln.rstrip().endswith("| - |") for ln in ref)
    others = [ln for ln in window.splitlines() if "| pwcf_conformal | matched |" in ln]
    assert others and all(re.search(r"\| \d+ of \d+ \|$", ln.rstrip()) for ln in others)
    gen = _section((out / "report.md").read_text(encoding="utf-8"), "Generalisation")
    assert "| pwcf success |" in gen and "reference success" not in gen


def test_window_table_shows_early_warning_split(study, tmp_path):
    _, m = study
    m = copy.deepcopy(m)
    row = next(r for r in m["rows"] if r["model"] == "gbm_conformal" and r["level"] == "matched")
    row["events"].update(events_early=7, events_late=3, events_missed=2, events_onset_unknown=4, median_lead_min=45.0,
                         false_alarms=9, false_alarms_per_30d=12.25)
    other = next(r for r in m["rows"] if r["model"] == "pwcf_conformal" and r["level"] == "matched")
    other["events"]["median_lead_min"] = "n/a (0 early)"
    report.write(tmp_path, m)
    window = _section((tmp_path / "report.md").read_text(encoding="utf-8"), "Window short")
    assert ("| events | recall | precision | early | late | missed | onset unknown | median lead min | false alarms per 30 d "
            "| feeder wins |") in window
    line = next(ln for ln in window.splitlines()
                if f"| {row['target']} | {row['horizon_min']} | {row['interval_min']} | gbm_conformal | matched |" in ln)
    assert "| 7 | 3 | 2 | 4 | 45 | 12.25 |" in line
    assert "| n/a (0 early) |" in window
