"""Build benchmark: time, memory and disk for one EV-50 dataset per network, from a real run."""
from __future__ import annotations

import datetime
import json
import platform
import shutil
import tracemalloc
from pathlib import Path

from . import datasets
from .recipe import Recipe, data_root, parse_id

OUT_DIR = Path("results/networks_benchmark")
STAGES = ("load", "solve", "validate", "write")
BENCH_DIR = ".bench-tmp"
MARKER = ".gridsense-bench"
# The card's largest fast-vs-pandapower differences over the sampled validation steps.
VALIDATION_KEYS = ("max_abs_diff_vm_pu", "max_abs_diff_line_loading_pct", "max_abs_diff_trafo_loading_pct")


def run(recipe: Recipe, root: Path | None = None, networks: list[str] | None = None,
        out_dir: Path | None = None) -> dict:
    """Build `<network>-ev00-s0` (forced) into `<root>/.bench-tmp/` for each network, then delete that sub-root.

    Two passes per network: an untraced build gives the stage times; a second, traced build gives the peak
    memory (tracemalloc slows the build, so it must not be timed). The user's datasets under `<root>/datasets/`
    are never touched. Writes metrics.json and report.md to `out_dir`.
    """
    out_dir = Path(out_dir) if out_dir is not None else OUT_DIR
    networks = networks or list(dict.fromkeys(s.network for s in recipe.specs))
    specs = [parse_id(f"{n}-ev00-s0", recipe) for n in networks]   # ev50 is refused on 2024/2034 grids
    bench_root = data_root(root) / BENCH_DIR
    if bench_root.exists():
        if not (bench_root / MARKER).is_file():
            raise RuntimeError(f"{bench_root} exists and was not created by the benchmark; not touching it")
        shutil.rmtree(bench_root)     # left behind by an interrupted benchmark
    rows = {}
    try:
        bench_root.mkdir()
        (bench_root / MARKER).write_text("created by gridsense data bench; safe to delete\n", encoding="utf-8")
        for spec in specs:
            timings: dict = {}
            folder = datasets.build(spec, recipe, bench_root, force=True, timings=timings)
            card = json.loads((folder / "card.json").read_text(encoding="utf-8"))
            check = {k: card["powerflow"]["validation"][k] for k in VALIDATION_KEYS}
            size = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())
            shutil.rmtree(folder)
            tracemalloc.start()
            try:
                datasets.build(spec, recipe, bench_root, force=True)
                peak = tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()
            shutil.rmtree(folder)
            rows[spec.network] = {"id": spec.id, **{f"{s}_s": round(timings[s], 3) for s in STAGES},
                                  "total_s": round(sum(timings[s] for s in STAGES), 3),
                                  "peak_mb": round(peak / 1e6, 1), "bytes": size, "mb": round(size / 1e6, 2),
                                  "source_kind": card["source_kind"], **check}
    finally:
        shutil.rmtree(bench_root, ignore_errors=True)
    metrics = {"date": datetime.date.today().isoformat(), "cpu": platform.processor() or "unknown",
               "platform": platform.platform(), "versions": datasets._versions(), "networks": rows}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metrics.json").write_bytes((json.dumps(metrics, indent=2) + "\n").encode("utf-8"))
    (out_dir / "report.md").write_bytes(_report(metrics).encode("utf-8"))
    return metrics


def _report(m: dict) -> str:
    lines = ["# networks build benchmark", "",
             f"Run on {m['date']}, CPU {m['cpu']}, {m['platform']}. One dataset per network (EV share 50 %, "
             "seed 0), built from scratch twice. Stage times and total come from the first, untraced build. Peak MB "
             "comes from the second build, run under tracemalloc (Python allocations only; it excludes memory "
             "held outside Python's allocator and so can understate the process size). Disk MB is the size of "
             "the built folder. Source is the card's source_kind; the max diff columns are the card's largest "
             "differences between the fast solver and pandapower over the sampled validation steps.",
             "", "| network | load s | solve s | validate s | write s | total s | peak MB | disk MB "
             "| source | max vm diff p.u. | max line diff % | max trafo diff % |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, r in m["networks"].items():
        lines.append(f"| {n} | {r['load_s']} | {r['solve_s']} | {r['validate_s']} | {r['write_s']} "
                     f"| {r['total_s']} | {r['peak_mb']} | {r['mb']} | {r['source_kind']} | "
                     + " | ".join(f"{r[k]:.2g}" for k in VALIDATION_KEYS) + " |")
    lines += ["", "Versions: " + ", ".join(f"{k} {v}" for k, v in m["versions"].items()), ""]
    return "\n".join(lines)
