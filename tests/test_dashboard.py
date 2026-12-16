import threading
from urllib.request import urlopen
from urllib.error import HTTPError

import numpy as np
import pandas as pd
import pytest

from gridsense import dashboard as d


def test_replay_horizon():
    f = pd.DataFrame(
        dict(power=np.arange(102.0), upper=[np.nan] * 95 + [4, 5, 6] + [np.nan] * 4)
    )
    assert d.frame_info(f) == dict(first=95, last=97, peak=97)
    view = d.safe_window(f, 96)
    assert view["power"] == list(range(1, 97))
    assert view["upper"][0] is None
    for bad in (94, 98):
        with pytest.raises(ValueError):
            d.safe_window(f, bad)
    f.loc[98, "upper"] = 10
    with pytest.raises(ValueError):
        d.frame_info(f)


def test_partial_day():
    s = d.Study.__new__(d.Study)
    s.days = 1
    s.rows = [dict(reason={"monitor": 9, "flat": 12}, date="2020-03-04")]
    s.history = pd.DataFrame(np.ones((29 * 96, 1)))
    s.homes = ["home"]
    s.queue = [0]
    s.decisions = {}
    assert s.heat(9)[0]["reason"] == {"monitor": 9}
    assert s.trace(0, 8, False)["actual"] == [1] * 9
    assert s.trace(0, 8, True)["home"] is None
    assert s.trace(0, 8, True)["reason"] == {}
    with pytest.raises(ValueError):
        s.save(-1, "normal")


def test_local_http():
    with d.ThreadingHTTPServer(("127.0.0.1", 0), d.Handler) as server:
        server.study = d.Study.__new__(d.Study)
        server.study.token = "test"
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            for path, data, status in [
                ("/../dashboard.py", None, 404),
                ("/api/review", b"{}", 403),
            ]:
                with pytest.raises(HTTPError) as err:
                    urlopen(base + path, data, timeout=3)
                assert err.value.code == status
        finally:
            server.shutdown()
            thread.join()


def test_review_round_trip(tmp_path, monkeypatch):
    import json
    from urllib.request import Request

    root = tmp_path / "data"
    monkeypatch.setenv("GRIDSENSE_DATA", str(root))
    study = d.Study.__new__(d.Study)
    study.results = tmp_path / "results"
    study.token = "test"
    study.a = {"run": "abcde01234567890"}
    study.rows = [{"reason": {"monitor": 3}}]
    study.private = root / "monitoring" / "detection" / study.a["run"]
    study.private.mkdir(parents=True)
    (study.results / "detection").mkdir(parents=True)
    (study.results / "detection" / "metrics.json").write_text(json.dumps(study.a))
    (study.private / "days.json").write_text(
        json.dumps({"queue": [0], "rows": study.rows})
    )
    study.lock = threading.RLock()
    study.decisions = {}
    with d.ThreadingHTTPServer(("127.0.0.1", 0), d.Handler) as server:
        server.study = study
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            for label in ("confirmed", "normal", "uncertain", "reset"):
                body = json.dumps({"index": 0, "decision": label}).encode()
                req = Request(
                    base + "/api/review",
                    data=body,
                    headers={"X-GridSense-Token": study.token},
                )
                with urlopen(req, timeout=4) as resp:
                    assert json.load(resp)["decision"] == label
                with urlopen(base + "/api/labels", timeout=4) as resp:
                    assert json.load(resp) == {"0": label}
            assert len((study.private / "labels.csv").read_text().splitlines()) == 5
            for key in d.FILES:
                with urlopen(base + "/" + key, timeout=4) as resp:
                    assert resp.read() == (d.ASSETS / key).read_bytes()
        finally:
            server.shutdown()
            thread.join()


def test_outcome_has_no_later_forecast():
    s = d.Study.__new__(d.Study)
    s.frames = {
        "wpuq": pd.DataFrame(
            {"power": range(100), "voltage": 230, "upper": 500, "point": 400}
        )
    }
    s.info = {"wpuq": {"first": 95, "last": 95}}
    assert s.query("/api/reveal", dict(grid="wpuq", i=95)) == {
        "power": 99,
        "voltage": 230,
    }
    assert d.numbers([1.000001])[0] > 1


def test_reviewer_id(monkeypatch):
    monkeypatch.setenv("GRIDSENSE_REVIEWER", "reviewer-2")
    assert d.reviewer_id() == "reviewer-2"
    monkeypatch.setenv("GRIDSENSE_REVIEWER", "<script>")
    with pytest.raises(ValueError):
        d.reviewer_id()


def test_mismatched_days():
    dates = pd.date_range("2020-04-01", periods=192, freq="15min")
    rows = [dict(home="A", date="2020-04-01"), dict(home="A", date="2020-04-02")]
    d.validate_days(rows, ["A"], dates)
    with pytest.raises(ValueError):
        d.validate_days(rows[::-1], ["A"], dates)
