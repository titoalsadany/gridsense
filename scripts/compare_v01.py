"""Compare two result trees (reference vs new) study by study.

Usage: python scripts/compare_v01.py REF_DIR NEW_DIR [--allow PREFIX ...]

Reads <dir>/<study>/metrics.json for every study folder present in REF_DIR and NEW_DIR. Numbers are equal when
within relative tolerance 1e-6 (absolute for |x| < 1). `runtime_s` and `config` are ignored. Paths under an
--allow prefix (e.g. forecast; leading slash optional, matched on whole path segments) are printed as "expected" and do not affect the exit code.
Exit code 0 when nothing unexpected differs, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TOL = 1e-6
IGNORED_KEYS = {"runtime_s", "config"}


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _close(a: float, b: float) -> bool:
    scale = max(abs(a), abs(b))
    return abs(a - b) <= TOL * (scale if scale >= 1 else 1.0)


def diff(old, new, path: str = "") -> list[tuple[str, object, object]]:
    """Return (path, old, new) for every difference beyond tolerance."""
    if isinstance(old, dict) and isinstance(new, dict):
        out = []
        for k in sorted(set(old) | set(new)):
            if k in IGNORED_KEYS:
                continue
            p = f"{path}/{k}"
            if k not in old:
                out.append((p, "<missing>", new[k]))
            elif k not in new:
                out.append((p, old[k], "<missing>"))
            else:
                out.extend(diff(old[k], new[k], p))
        return out
    if isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            return [(path, f"<list of {len(old)}>", f"<list of {len(new)}>")]
        out = []
        for i, (a, b) in enumerate(zip(old, new)):
            out.extend(diff(a, b, f"{path}/{i}"))
        return out
    if _is_num(old) and _is_num(new):
        return [] if _close(float(old), float(new)) else [(path, old, new)]
    return [] if old == new else [(path, old, new)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ref_dir", type=Path)
    ap.add_argument("new_dir", type=Path)
    ap.add_argument("--allow", action="append", default=[], metavar="PREFIX",
                    help="path prefix expected to differ, e.g. forecast or /forecast (repeatable)")
    a = ap.parse_args(argv)
    studies = sorted(p.name for p in a.ref_dir.iterdir() if (p / "metrics.json").is_file())
    if not studies:
        print(f"no metrics.json found under {a.ref_dir}", file=sys.stderr)
        return 1
    prefixes = ["/" + p.strip("/") for p in a.allow]
    unexpected = 0
    for s in studies:
        new_file = a.new_dir / s / "metrics.json"
        if not new_file.is_file():
            print(f"{s}: MISSING {new_file}")
            unexpected += 1
            continue
        old = json.loads((a.ref_dir / s / "metrics.json").read_text(encoding="utf-8"))
        new = json.loads(new_file.read_text(encoding="utf-8"))
        diffs = diff(old, new)
        print(f"== {s}: {len(diffs)} difference(s)")
        for p, o, n in diffs:
            allowed = any(p == pre or p.startswith(pre + "/") for pre in prefixes)
            tag = "expected" if allowed else "DIFF"
            unexpected += 0 if allowed else 1
            print(f"  [{tag}] {p}: {o} -> {n}")
    print("OK" if unexpected == 0 else f"{unexpected} unexpected difference(s)")
    return 0 if unexpected == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
