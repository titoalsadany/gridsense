"""python -m gridsense run configs/village_winter_ev.toml
python -m gridsense data list | build [ids... | --default | --all] [--force] | card <id> | clean <id>
python -m gridsense data bench [--networks a b] [--out DIR]
python -m gridsense forecast run configs/forecast/benchmarks.toml [--out DIR]
python -m gridsense wpuq build [--force] | card
"""
import argparse
import json
import shutil
import sys
import warnings

warnings.filterwarnings("ignore")

DEFAULT_MB = 60.0


class UsageError(Exception):
    """A bad command line, an unknown dataset id or a refused data root: exit 2 with the usage text."""


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def _parser():
    p = _Parser(prog="python -m gridsense")
    top = p.add_subparsers(dest="cmd", required=True)
    run = top.add_parser("run")
    run.add_argument("config")
    data = top.add_parser("data").add_subparsers(dest="action", required=True)
    build = data.add_parser("build")
    build.add_argument("ids", nargs="*")
    which = build.add_mutually_exclusive_group()
    which.add_argument("--default", action="store_true")
    which.add_argument("--all", action="store_true")
    build.add_argument("--force", action="store_true")
    data.add_parser("list")
    data.add_parser("card").add_argument("id")
    data.add_parser("clean").add_argument("id")
    bench = data.add_parser("bench")
    bench.add_argument("--networks", nargs="+")
    bench.add_argument("--out")
    frun = top.add_parser("forecast").add_subparsers(dest="action", required=True).add_parser("run")
    frun.add_argument("config")
    frun.add_argument("--out", default="results")
    wp = top.add_parser("wpuq").add_subparsers(dest="action", required=True)
    wp.add_parser("build").add_argument("--force", action="store_true")
    wp.add_parser("card")
    monitor = top.add_parser("monitor").add_subparsers(dest="action",required=True)
    monitor.add_parser("run").add_argument("--out", default="results")
    labels = monitor.add_parser("review")
    labels.add_argument("file")
    labels.add_argument("--reviewer", required=True)
    labels.add_argument("--out",default="results")
    return p


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        args = _parser().parse_args(argv)
        if args.cmd == "monitor":
            from . import detection
            try:
                if args.action == "run":
                    detection.write_run(args.out)
                else:
                    detection.review(args.file,args.out,args.reviewer)
            except (ValueError, OSError) as exc:
                raise UsageError(str(exc)) from exc
            return 0
        if args.cmd == "run":
            return _run(args)
        if args.cmd == "forecast":
            return _forecast(args)
        if args.cmd == "wpuq":
            return _wpuq(args)
        return _data(args)
    except UsageError as exc:
        print(f"{exc}\n\n{__doc__}", file=sys.stderr)
        return 2
    except SystemExit as exc:   # --help
        return 0 if exc.code in (0, None) else 2


def _run(args):
    from .study import run
    r = run(args.config)
    print(f"done: results/{r['study']}/report.md  ({r['runtime_s']} s)")
    return 0


def _forecast(args):
    from pathlib import Path
    from . import datasets
    from .suite import runner
    if not Path(args.config).is_file():
        raise UsageError(f"config not found: {args.config}")
    try:
        r = runner.run(args.config, args.out, loader=datasets.load)
    except runner.ConfigError as exc:
        raise UsageError(str(exc)) from exc
    except FileNotFoundError as exc:   # a dataset is not built: say which and how
        print(exc, file=sys.stderr)
        return 1
    print(f"done: {Path(args.out) / r['config']['study'] / 'metrics.json'}  ({r['runtime_s']} s)")
    return 0


def _wpuq(args):
    from . import recipe as rcp, wpuq
    try:
        root = rcp.data_root()
    except ValueError as exc:
        raise UsageError(str(exc)) from exc
    card = root / "wpuq" / "card.json"
    if args.action == "card":
        if not card.is_file():
            print(f"WPuQ is not built in {card.parent}; run: python -m gridsense wpuq build", file=sys.stderr)
            return 1
        print(card.read_text(encoding="utf-8"))
        return 0
    try:
        out = wpuq.build(wpuq.default_raw_dir(root), root, force=args.force)
    except FileNotFoundError as exc:   # raw files not downloaded: say which
        print(exc, file=sys.stderr)
        return 1
    for name in (wpuq.METERS, wpuq.WEATHER):
        print(f"{out / name}  {(out / name).stat().st_size / 1e6:.1f} MB")
    for year, kinds in json.loads(card.read_text(encoding="utf-8"))["rows"].items():
        print(year, ", ".join(f"{k} {n}" for k, n in kinds.items()))
    return 0


def _data(args):
    from . import bench, datasets, recipe as rcp
    rec = rcp.load_recipe(rcp.DEFAULT_RECIPE)
    try:
        root = rcp.data_root()
    except ValueError as exc:
        raise UsageError(str(exc)) from exc
    if args.action == "list":
        for spec in rec.specs:
            final, _, failed, _ = datasets._folders(root, spec.id)
            print(spec.id, "built" if final.is_dir() else "failed" if failed.is_dir() else "missing")
        return 0
    if args.action == "card":
        spec = _spec(args.id, rec, rcp)
        final, _, failed, _ = datasets._folders(root, spec.id)
        card = final / "card.md"
        if not card.is_file():
            if (failed / "card.md").is_file():   # say why the last build failed
                print(f"{spec.id}: the last build failed and no valid build exists; card from {failed}:",
                      file=sys.stderr)
                print((failed / "card.md").read_text(encoding="utf-8"))
            else:
                print(f"{spec.id} is not built", file=sys.stderr)
            return 1
        print(card.read_text(encoding="utf-8"))
        return 0
    if args.action == "clean":
        spec = _spec(args.id, rec, rcp)
        for folder in datasets._folders(root, spec.id):
            if folder.exists():
                shutil.rmtree(folder)
                print(f"removed {folder}")
        return 0
    if args.action == "bench":
        from pathlib import Path
        for n in args.networks or []:
            _spec(f"{n}-ev00-s0", rec, rcp)   # unknown network -> usage error, before anything is created
        try:
            m = bench.run(rec, root, args.networks, Path(args.out) if args.out else None)
        except (datasets.BuildFailed, RuntimeError) as exc:
            print(f"benchmark failed: {exc}", file=sys.stderr)
            return 1
        for n, r in m["networks"].items():
            print(f"{n}: {r['total_s']} s, peak {r['peak_mb']} MB, disk {r['mb']} MB")
        return 0
    return _build(args, rec, root, datasets, rcp, bench)


def _spec(dataset_id, rec, rcp):
    try:
        return rcp.parse_id(dataset_id, rec)
    except ValueError as exc:
        raise UsageError(str(exc)) from exc


def _build(args, rec, root, datasets, rcp, bench):
    if args.default:
        specs = rec.default
    elif args.all:
        specs = rec.specs
    elif args.ids:
        specs = [_spec(i, rec, rcp) for i in args.ids]
    else:
        raise UsageError("name dataset ids, or pass --default or --all")
    if args.default or args.all:
        for note in rec.skipped:
            print(f"note: skipped {note}")
    measured = {}
    metrics = bench.OUT_DIR / "metrics.json"
    if metrics.is_file():
        try:
            measured = {n: float(r["mb"])
                        for n, r in json.loads(metrics.read_text(encoding="utf-8"))["networks"].items()}
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            print(f"note: ignoring unreadable {metrics} ({type(exc).__name__}); using {DEFAULT_MB:g} MB each")
    total = sum(measured.get(s.network, DEFAULT_MB) for s in specs)
    print(f"building {len(specs)} datasets, estimated {total:g} MB "
          f"(measured per network where a benchmark exists, else {DEFAULT_MB:g} MB each)")
    failures = []
    for spec in specs:
        try:
            datasets.build(spec, rec, root, force=args.force)
            print(f"ok {spec.id}")
        except datasets.BuildFailed as exc:
            print(f"FAILED {spec.id}: {'; '.join(exc.reasons)}")
            failures.append(spec.id)
        except Exception as exc:   # one broken dataset must not stop the rest
            print(f"FAILED {spec.id}: {type(exc).__name__}: {exc}")
            failures.append(spec.id)
    if failures:
        print(f"{len(failures)} of {len(specs)} datasets failed: {', '.join(failures)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
