"""Private, loopback-only GridSense research dashboard backed by saved runs."""

import argparse
import csv
import os
import re
import json
import secrets
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

import numpy as np
import pandas as pd
from . import recipe, detection, wpuq
from .storage import read_signal

ASSETS = Path(__file__).with_name("web")
ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "index.html": "text/html; charset=utf-8",
    "app.js": "text/javascript; charset=utf-8",
    "style.css": "text/css; charset=utf-8",
    "Inter.woff2": "font/woff2",
    "SpaceGrotesk.woff2": "font/woff2",
    "font-licenses.txt": "text/plain; charset=utf-8",
}
REPORTS = {
    "independent": "independent_validation/README.md",
    "independent_scores": "independent_validation/scores.csv",
    "eligibility": "independent_validation/eligibility.csv",
    "feeders": "feeders/scores.csv",
    "history": "feeders/README.md",
    "validation": "validation/README.md",
    "methods": "hybrid/README.md",
    "scenarios": "flexibility/README.md",
    "anomalies": "detection/README.md",
    "forecast": "transfer_sim2real/REVIEW.md",
    "quality": "calibration/QUALITY.md",
    "verification": "flexibility/verification.json",
    "metrics": "flexibility/forecasts.json",
}
NAMES = ["wpuq"] + [g + y for g in ("rural3", "urban6") for y in ("", "_2024", "_2034")]


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def numbers(values):
    return [float(x) if np.isfinite(x) else None for x in values]


def frame_info(frame):
    # Forecast rows are indexed by the last fully observed slot, never by issue end.
    valid = np.flatnonzero(
        frame.upper.notna().to_numpy() & (np.arange(len(frame)) >= 95)
    )
    if not valid.size or valid[-1] + 4 >= len(frame):
        raise ValueError("Missing or invalid forecast horizon")
    peak = int(valid[np.nanargmax(frame.power.to_numpy()[valid + 4])])
    return dict(first=int(valid[0]), last=int(valid[-1]), peak=peak)


def safe_window(frame, i):
    if i < 95 or i + 4 >= len(frame):
        raise ValueError("Outside replay range")
    x = frame.iloc[i - 95 : i + 1]
    return {col: numbers(x[col]) for col in frame.columns}


def completed(row, slot):
    return {key: v for key, v in row["reason"].items() if v <= slot}


def reviewer_id():
    value = os.getenv("GRIDSENSE_REVIEWER", "local")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", value):
        raise ValueError("Invalid GRIDSENSE_REVIEWER")
    return value


def validate_days(rows, homes, dates):
    expected = [(h, d) for h in homes for d in dates[::96].strftime("%Y-%m-%d")]
    if (
        len(set(homes)) != len(homes)
        or [(r["home"], r["date"]) for r in rows] != expected
    ):
        raise ValueError("Review archive and replay calendar differ")


class Study:
    reviewer = "local"

    def __init__(self, results, root):
        self.root = root
        self.reviewer = reviewer_id()
        self.results = results
        self.lock = threading.RLock()
        self.token = secrets.token_urlsafe(24)
        self.frames = {}
        self.info = {}
        self.a = read(results / "detection/metrics.json")
        self.private = root / "monitoring" / "detection" / self.a["run"]
        day = read(self.private / "days.json")
        self.rows = day["rows"]
        self.queue = day["queue"]
        self.days = self.a["meter_days"] // self.a["homes"]
        self.homes = [r["home"] for r in self.rows[:: self.days]]
        self.decisions = {}
        log = self.private / "labels.csv"
        if log.exists():
            with log.open(encoding="utf8", newline="") as src:
                for r in csv.DictReader(src):
                    if r["reviewer"] == self.reviewer and r["run"] == self.a["run"]:
                        self.decisions[int(r["index"])] = r["decision"]
        p6 = results / "flexibility"
        self.forecasts = {r["network"]: r for r in read(p6 / "forecasts.json")["rows"]}
        self.cases = {r["name"]: r for r in read(p6 / "flexibility.json")}
        self.panel = dict(
            cases=self.cases,
            forecasts=self.forecasts,
            ladder=read(p6 / "adoption.json"),
            monitoring=read(p6 / "monitoring.json"),
            audit=read(p6 / "verification.json"),
            transfer=read(results / "transfer_sim2real/summary.json"),
            quality=read(results / "calibration/quality.json")["quality"],
            detection=self.a,
            info=self.info,
            homes=self.homes,
            days=self.days,
            queue=self.queue,
            token=self.token,
            reviewer=self.reviewer,
        )
        self.measured()
        for name in NAMES[1:]:
            self.simulated(name)

    def measured(self):
        path = self.root / "models/transfer/transfer_sim2real/main_all_0_4.parquet"
        f = pd.read_parquet(path)
        if not (
            (f.target - f.issue == pd.Timedelta(minutes=45))
            & (f.issue - f.origin == pd.Timedelta(minutes=15))
        ).all():
            raise ValueError("Incorrect measured clock")
        dates = pd.date_range(f.origin.min(), periods=self.days * 96, freq="15min")
        meters = pd.read_parquet(
            self.root / "wpuq" / wpuq.METERS,
            columns=["time", "id", "p_kw", "v_v"],
            filters=[
                ("time", ">=", dates[0] - pd.Timedelta(days=28)),
                ("time", "<=", dates[-1]),
            ],
        )
        p = meters.pivot(index="time", columns="id", values="p_kw").sort_index()
        voltage = meters.pivot(index="time", columns="id", values="v_v").reindex(dates)[
            self.homes
        ]
        self.history = p.reindex(
            pd.date_range(dates[0] - pd.Timedelta(days=28), dates[-1], freq="15min")
        )[self.homes]
        p = p.reindex(dates)
        frame = pd.DataFrame(index=dates)
        frame["power"] = p["TRANSFORMER"]
        if not np.allclose(frame.power.loc[f.target], f.truth):
            raise ValueError("Measured forecast and transformer differ")
        frame["voltage"] = voltage.min(axis=1)
        frame["coverage"] = voltage.count(axis=1)
        frame["household"] = p[self.homes].sum(axis=1, min_count=1)
        frame["heat_pump"] = p[[h + "_HP" for h in self.homes]].sum(axis=1, min_count=1)
        frame["other"] = frame.power - frame.household - frame.heat_pump
        frame["point"] = f.set_index("origin").gbm
        frame["upper"] = f.set_index("origin").gbm_cal
        validate_days(self.rows, self.homes, dates)
        self.frames["wpuq"] = frame.reset_index(drop=True)
        self.info["wpuq"] = dict(
            **frame_info(frame),
            start=dates[0].isoformat(),
            limit=self.panel["quality"]["main"]["threshold_kw"],
        )

    def simulated(self, name):
        folder = self.root / "models/flexibility"
        frame = pd.read_parquet(folder / f"{name}_original.parquet").rename(
            columns={"p": "power", "low": "voltage"}
        )[["power", "voltage", "high", "line", "trafo"]]
        f = pd.read_parquet(folder / f"{name}_forecast.parquet").set_index(
            "origin_step"
        )
        if not (f.target_step - f.index == 4).all() or not np.allclose(
            frame.power.iloc[f.target_step].to_numpy(), f.truth_kw, atol=0.00051, rtol=0
        ):
            raise ValueError("Scenario and forecast differ")
        frame["point"] = f.adapted_point
        frame["upper"] = f.adapted_upper
        grid = self.root / "datasets" / (name + "-ev00-s0")
        loads = pd.read_parquet(grid / "elements/loads.parquet")
        values = read_signal(grid / "signals/meter_p_kw.parquet", "kw").to_numpy()
        for cat in ("household", "heat_pump", "charger", "commercial"):
            frame[cat] = values[:, loads.category.eq(cat).to_numpy()].sum(1)
        self.frames[name] = frame
        self.info[name] = dict(
            **frame_info(frame),
            start="2016-01-01T00:00:00Z",
            limit=self.forecasts[name]["threshold_kw"],
        )

    def heat(self, i):
        if not 0 <= i < self.days * 96:
            raise ValueError("Invalid measured time")
        last, slot = divmod(i, 96)
        cells = []
        for h in range(len(self.homes)):
            for day in range(max(0, last - 27), last + 1):
                k = h * self.days + day
                r = self.rows[k]
                why = completed(r, slot if day == last else 95)
                missing = (
                    r["missing"]
                    if day < last
                    else int(
                        self.history.iloc[2688 + day * 96 : 2688 + i + 1, h]
                        .isna()
                        .sum()
                    )
                )
                cells.append(
                    dict(
                        index=k,
                        reason=why,
                        missing=missing,
                        decision=self.decisions.get(k, "reset"),
                    )
                )
        return cells

    def trace(self, k, i, blind):
        if k < 0 or k >= len(self.rows) or (blind and k not in self.queue):
            raise ValueError("Unknown day")
        h, day = divmod(k, self.days)
        end = 95 if blind else min(95, i - day * 96)
        if end < 0:
            raise ValueError("Future readings unavailable")
        v = (
            self.history.iloc[day * 96 : day * 96 + 29 * 96, h]
            .to_numpy()
            .reshape(29, 96)
        )
        past = pd.DataFrame(v[:-1])
        median = past.median().where(past.count() >= 14)
        return dict(
            date=self.rows[k]["date"],
            home=None if blind else self.homes[h],
            actual=numbers(v[-1, : end + 1]),
            expected=numbers(median[: end + 1]),
            decision=self.decisions.get(k, "reset"),
            reason={} if blind else completed(self.rows[k], end),
        )

    def save(self, k, v):
        if (
            type(k) != int
            or not 0 <= k < len(self.rows)
            or v not in ("confirmed", "normal", "uncertain", "reset")
        ):
            raise ValueError("Invalid review")
        with self.lock:
            with tempfile.NamedTemporaryFile(
                mode="w", dir=self.private, delete=False, newline=""
            ) as f:
                csv.writer(f).writerows(
                    [["run", "index", "decision"], [self.a["run"], k, v]]
                )
            try:
                detection.review(f.name, self.results, self.reviewer)
            finally:
                Path(f.name).unlink(missing_ok=True)
            self.decisions[k] = v
        return dict(index=k, decision=v)

    def query(self, route, q):
        if route == "/api/research":
            study = q.get("study", "independent")
            if study not in {"independent", "exploratory"}:
                raise ValueError("Unknown research study")
            key = "independent_scores" if study == "independent" else "feeders"
            return pd.read_csv(self.results / REPORTS[key]).to_dict("records")
        if route == "/api/start":
            return self.panel
        if route == "/api/labels":
            return self.decisions.copy()
        name = q["grid"]
        frame = self.frames[name]
        i = int(q["i"])
        if not self.info[name]["first"] <= i <= self.info[name]["last"]:
            raise ValueError("Invalid replay position")
        if route == "/api/window":
            return dict(
                data=safe_window(frame, i), cells=self.heat(i) if name == "wpuq" else []
            )
        if route == "/api/reveal":
            fields = ["power", "voltage"]
            if name != "wpuq":
                fields.extend(["high", "line", "trafo"])
            return dict(zip(fields, numbers(frame.iloc[i + 4][fields])))
        if route == "/api/day" and name == "wpuq":
            return self.trace(int(q["k"]), i, q.get("blind") == "1")
        raise ValueError("Unknown view")


class Handler(BaseHTTPRequestHandler):
    def send(self, data, kind="application/json", status=200, download=None):
        if not isinstance(data, bytes):
            data = json.dumps(data, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        if download:
            self.send_header(
                "Content-Disposition", f'attachment; filename="{download}"'
            )
        self.end_headers()
        self.wfile.write(data)

    def serve(self, post=False):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.send({}, status=403)
        study = self.server.study
        url = urlsplit(self.path)
        try:
            if post:
                if (
                    url.path != "/api/review"
                    or self.headers.get("X-GridSense-Token") != study.token
                ):
                    return self.send({}, status=403)
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= 512:
                    raise ValueError
                body = json.loads(self.rfile.read(length))
                return self.send(study.save(body["index"], body["decision"]))
            key = url.path[1:] or "index.html"
            if key in FILES:
                return self.send((ASSETS / key).read_bytes(), FILES[key])
            if key.startswith("reports/") and key[8:] in REPORTS:
                path = study.results / REPORTS[key[8:]]
                return self.send(
                    path.read_bytes(),
                    "application/octet-stream",
                    download=key[8:] + path.suffix,
                )
            if key.startswith("api/"):
                return self.send(
                    study.query(
                        url.path, {k: v[0] for k, v in parse_qs(url.query).items()}
                    )
                )
            self.send({}, status=404)
        except (ValueError, TypeError, KeyError, IndexError):
            self.send({"error": "Invalid request"}, status=400)
        except OSError:
            self.send({"error": "File unavailable"}, status=500)

    def do_GET(self):
        self.serve()

    def do_POST(self):
        self.serve(True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8731)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    url = f"http://127.0.0.1:{args.port}/"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        if args.open:
            from urllib.request import urlopen

            with urlopen(url + "api/start", timeout=4) as resp:
                if "detection" in json.load(resp):
                    webbrowser.open(url)
                    return
        raise
    with server:
        server.study = Study(ROOT / "results", recipe.data_root())
        print(url, flush=True)
        if args.open:
            webbrowser.open(url)
        server.serve_forever()


if __name__ == "__main__":
    main()
