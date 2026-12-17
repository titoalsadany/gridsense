"""Part 2 coverage study: online recalibration of Part 1's 0.98 upper bound.

Spec: docs/specs/2026-12-17-coverage-study.md (§12 amendment binding). This module holds the four calibration
methods (pure functions on arrays), the scores, the cluster bootstrap and decision rule, and three commands:
`develop` reads feeders 001-040 only (bw40.zip) and tunes N and gamma; `freeze` writes protocol.json; `confirm`
refuses unless every frozen hash, package version and data md5 matches the protocol, then runs feeders 041-120 once.

Timing (§12.5): an origin j has data through completed interval j; the residual of origin k is complete at k + H
and is used from origin k + H + 1 (one quarter-hour publication delay, identical for every method).
"""
from pathlib import Path
import argparse
import datetime
import hashlib
import importlib.metadata
import io
import json
import platform
import time
import zipfile
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_pinball_loss
from threadpoolctl import threadpool_limits
from .independent_validation import DATES, quarter_hours, eligible, evaluate, sha
from .hybrid import Q, H, loss, recipe

SITES = tuple(range(1, 41))
CONFIRM_SITES = tuple(range(41, 121))
DAYS = 90
MODELS = ('hybrid', 'tree')
NS = (672, 1344, 2688)
GAMMAS = (0.002, 0.005, 0.01, 0.02)
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/coverage_study'
RULE = ('Among settings with feeder-weighted mean coverage >= 0.98, the lowest feeder-weighted scaled loss; '
        'if none reaches 0.98, the highest coverage. N is picked on rolling(N), gamma on aci(gamma, N*), '
        'mondrian uses N*. Hybrid (primary) only; the tree rows are descriptive. Ties: lower loss, then smaller N, '
        'then smaller gamma.')
MARGIN = 1.05
DECISION = ('Primary comparison: aci(gamma*, N*) vs fixed7, hybrid, 90 days. aci is supported iff (a) feeder-weighted '
            'mean coverage >= 0.98, (b) the lower end of its 95 % cluster-bootstrap interval (substations resampled, '
            'feeders and seasons kept together, 5,000 draws, seed 42) >= 0.975, and (c) the upper end of the 95 % '
            'interval of L_aci - 1.05 * L_fixed7 (paired, per draw; L = feeder-weighted scaled loss) <= 0. Passing '
            'means the observed target and the agreed tolerance were met, not that true coverage is proven >= 0.98. '
            'rolling, mondrian and every tree row are secondary and descriptive. Sensitivity (descriptive): (i) feeder '
            'resampling; (ii) excluding confirmation feeders whose substation also holds a development feeder.')
TIMING = ('Origin j has data through completed interval j; the residual of origin k is complete at k + H and used from '
          'origin k + H + 1 (one quarter-hour publication delay, identical for every method; fixed7 is unaffected).')
FROZEN = ('src/gridsense/coverage.py', 'src/gridsense/independent_validation.py', 'src/gridsense/feeders.py',
          'src/gridsense/hybrid.py', 'src/gridsense/suite/pwcf.py', 'tests/test_coverage.py')
PACKAGES = ('numpy', 'pandas', 'scikit-learn', 'scipy', 'pyarrow', 'threadpoolctl')
CONFIRM_DIR = 'feederbw_041-120'


class ProtocolError(RuntimeError):
    """The confirmation run is refused: protocol absent, or a frozen file, package or data file differs."""


def known(k, h=H):
    """Count of test residuals usable at each test origin: residual of origin k_i is known at j >= k_i + h + 1."""
    k = np.asarray(k)
    return np.searchsorted(k, k - h - 1, side='right')


def fixed7(p, r_cal):
    return p + np.quantile(r_cal, Q, method='higher')


def rolling(p, y, k, r_cal, N, h=H):
    r, m = np.r_[r_cal, y - p], known(k, h)
    c = len(r_cal)
    return p + np.array([np.quantile(r[:c + j][-N:], Q, method='higher') for j in m])


def aci_path(p, y, k, r_cal, N, gamma, h=H):
    """Adaptive conformal inference (Gibbs & Candes 2021) on the rolling-N residual set.
    Returns (bound, alpha used at each origin); alpha <= 0 or >= 1 means the level was clipped (saturated)."""
    r, m = np.r_[r_cal, y - p], known(k, h)
    c, a, done = len(r_cal), 1 - Q, 0
    off, alpha = np.empty(len(p)), np.empty(len(p))
    for i, j in enumerate(m):
        for l in range(done, j):  # residuals that became known since the last origin, in order
            a += gamma * ((1 - Q) - float(r[c + l] > off[l]))
        done = j
        alpha[i] = a
        off[i] = np.quantile(r[:c + j][-N:], np.clip(1 - a, 0, 1), method='higher')
    return p + off, alpha


def aci(p, y, k, r_cal, N, gamma, h=H):
    return aci_path(p, y, k, r_cal, N, gamma, h)[0]


def mondrian(p, y, k, r_cal, N, block, block_cal, h=H):
    """rolling(N) within the origin's 6-hour target block: the last N known residuals of that block. Returns (bound, fallback count)."""
    r, m = np.r_[r_cal, y - p], known(k, h)
    b, c = np.r_[block_cal, block], len(r_cal)
    off, fallback = np.empty(len(p)), 0
    for i, j in enumerate(m):
        own = r[:c + j][b[:c + j] == block[i]][-N:]
        if not len(own):
            own, fallback = r[:c + j][-N:], fallback + 1
        off[i] = np.quantile(own, Q, method='higher')
    return p + off, fallback


def blocks(index):
    return np.asarray(index.hour // 6, dtype=int)


def streak(miss, k):
    """Longest run of misses at consecutive origins (a skipped origin ends a run)."""
    best = run = 0
    prev = None
    for m, kk in zip(miss, k):
        run = (run + 1 if prev is not None and kk == prev + 1 else 1) if m else 0
        best, prev = max(best, run), kk
    return best


def scores(y, bound, p, ref=None, k=None, alpha=None):
    """Per-period scores (§6, §12.8). ref: the fixed7 bound for the paired change; alpha: ACI levels."""
    scale = np.abs(y).mean()
    value = float(loss(y, bound).mean())
    np.testing.assert_allclose(value, mean_pinball_loss(y, bound, alpha=Q))
    adj = float((bound - p).mean())  # mean signed adjustment above the raw forecast (can be negative)
    change = float((bound - (bound if ref is None else ref)).mean())
    miss = y > bound
    alpha = None if alpha is None else np.asarray(alpha)
    return dict(coverage=float((y <= bound).mean()), loss_kw=value, scale_kw=float(scale),
                scaled_loss=100 * value / scale, mean_adjustment_kw=adj, mean_adjustment_scaled=100 * adj / scale,
                bound_change_kw=change, bound_change_scaled=100 * change / scale,
                miss_kw=float((y - bound)[miss].mean()) if miss.any() else np.nan,
                miss_streak=streak(miss, np.arange(len(y)) if k is None else k),
                saturated=np.nan if alpha is None else float(((alpha <= 0) | (alpha >= 1)).mean()))


def cluster_bootstrap(values, cluster, draws=5000, seed=42):
    """Feeder-weighted means over resampled clusters (§12.4): each drawn cluster brings all its feeders (and their
    seasons, already averaged into the feeder row). values: feeders x columns. Returns draws x columns."""
    values = np.asarray(values, float)
    values = values[:, None] if values.ndim == 1 else values
    _, inv = np.unique(np.asarray(cluster), return_inverse=True)
    n = inv.max() + 1
    sums = np.zeros((n, values.shape[1]))
    np.add.at(sums, inv, values)
    counts = np.bincount(inv, minlength=n)
    idx = np.random.default_rng(seed).integers(0, n, (draws, n))
    return sums[idx].sum(1) / counts[idx].sum(1)[:, None]


def estimate(table, cluster):
    """Point estimates, 95 % percentile intervals and conditions (a)-(c) of §12.3 for one resampling scheme."""
    t = table[['coverage', 'loss', 'loss_fixed7']].to_numpy(float)
    d = cluster_bootstrap(t, cluster)
    cov, margin = d[:, 0], d[:, 1] - MARGIN * d[:, 2]
    clo, chi = np.quantile(cov, [.025, .975])
    mlo, mhi = np.quantile(margin, [.025, .975])
    point = t.mean(0)
    out = dict(feeders=len(t), clusters=int(len(np.unique(np.asarray(cluster)))), coverage=float(point[0]),
               coverage_low=float(clo), coverage_high=float(chi), loss=float(point[1]), loss_fixed7=float(point[2]),
               margin=float(point[1] - MARGIN * point[2]), margin_low=float(mlo), margin_high=float(mhi),
               loss_change_pct=float(100 * (point[1] / point[2] - 1)))
    out.update(a=out['coverage'] >= 0.98, b=out['coverage_low'] >= 0.975, c=out['margin_high'] <= 0)
    out['verdict'] = 'supported' if out['a'] and out['b'] and out['c'] else 'not supported'
    return out


def decide(table, substation, shared=()):
    """§12.3 on a per-feeder table (index feeder; columns coverage, loss of aci, loss_fixed7), substations resampled.
    shared: feeders left out in sensitivity (ii). The verdict is the primary one; sensitivities are descriptive."""
    sub = pd.Series(substation).loc[table.index].to_numpy()
    keep = ~table.index.isin(list(shared))
    out = estimate(table, sub)
    out.update(substations=int(len(np.unique(sub))), rule=DECISION, sensitivity=dict(
        feeder_resampling=estimate(table, table.index.to_numpy()),
        excluding_shared=estimate(table[keep], sub[keep]) | dict(excluded=sorted(int(s) for s in table.index[~keep]))))
    return out


def per_feeder(df, N, gamma, model='hybrid'):
    """Primary table: aci(gamma, N) and fixed7 per feeder (periods averaged within feeder)."""
    m = df[df.model == model]
    a = m[(m.method == 'aci') & (m.N == N) & (m.gamma == gamma)].groupby('site')[['coverage', 'scaled_loss']].mean()
    f = m[m.method == 'fixed7'].groupby('site').scaled_loss.mean()
    return pd.DataFrame(dict(coverage=a.coverage, loss=a.scaled_loss, loss_fixed7=f.loc[a.index]))


def bootstrap(v):
    """Part 1's paired feeder bootstrap: feeder means resampled, 5,000 draws, seed 42."""
    v = np.asarray(v, float)
    return tuple(np.quantile(np.random.default_rng(42).choice(v, (5000, len(v))).mean(1), [.025, .975]))


def pick(rows):
    """§12.1: among rows with coverage >= 0.98 the lowest loss, else the highest coverage; ties by lower loss,
    then smaller N, then smaller gamma."""
    keys = [c for c in ('N', 'gamma') if c in rows]
    ok = rows[rows.coverage >= 0.98]
    if len(ok):
        return ok.sort_values(['scaled_loss', *keys], kind='stable').iloc[0]
    order = rows.assign(_c=-rows.coverage).sort_values(['_c', 'scaled_loss', *keys], kind='stable')
    return order.iloc[0].drop('_c')


def uncalibrated(case, offsets, name):
    """Part 1's fitted forecast before its offset (same model, inputs and split as independent_validation.evaluate)."""
    idx, x, b, y, tr, va, _ = case
    te = offsets + DAYS * 96
    base = b if name != 'tree' else np.zeros(len(y))
    design = np.column_stack([x, b]) if name == 'hybrid' else x
    model = HistGradientBoostingRegressor(loss='quantile', quantile=Q,
        max_iter=80, max_leaf_nodes=15, early_stopping=False, random_state=0)
    pred = base.copy()
    with threadpool_limits(limits=1):
        model.fit(design[tr], (y - base)[tr])
        ids = np.r_[va, te]
        pred[ids] += model.predict(design[ids])
    return pred[va], pred[te], y[va], y[te], te


def load(site, root=None):
    """One development feeder, read from bw40.zip in memory. Feeders 041-120 are refused before any file access."""
    if site not in SITES:
        raise ValueError(f'Feeder {site} is not in the development set 001-040')
    archive = Path(root or recipe.data_root()) / 'hybrid' / 'bw40.zip'
    with zipfile.ZipFile(archive) as z:
        payload = z.read(f'feeder_measurement_data_001-040/feeder_{site:03}.parquet')
    return pd.read_parquet(io.BytesIO(payload), columns=['feeder', 'timestamp_UTC', 'active_power_kW'])


def load_confirmation(site, root=None):
    """One confirmation feeder (041-120), read in memory from its archive; the member is found by file name."""
    if site not in CONFIRM_SITES:
        raise ValueError(f'Feeder {site} is not in the confirmation set 041-120')
    name = 'feeder_measurement_data_041-080.zip' if site <= 80 else 'feeder_measurement_data_081-120.zip'
    with zipfile.ZipFile(Path(root or recipe.data_root()) / 'hybrid' / CONFIRM_DIR / name) as z:
        members = [n for n in z.namelist() if n.rsplit('/', 1)[-1] == f'feeder_{site:03}.parquet']
        if len(members) != 1:
            raise ValueError(f'Feeder {site}: {len(members)} matching files in {name}')
        payload = z.read(members[0])
    return pd.read_parquet(io.BytesIO(payload), columns=['feeder', 'timestamp_UTC', 'active_power_kW'])


def substations(root=None):
    """Feeder -> substation from FeederBW feeder_metadata.csv (no measurements; allowed before unblinding)."""
    m = pd.read_csv(Path(root or recipe.data_root()) / 'hybrid' / CONFIRM_DIR / 'feeder_metadata.csv',
                    usecols=['feeder', 'substation']).drop_duplicates()
    if m.feeder.duplicated().any():
        raise ValueError('A feeder maps to more than one substation')
    return m.set_index('feeder').substation


def shared_feeders(sub, sites=CONFIRM_SITES, development=SITES):
    """Feeders of `sites` whose substation also holds a feeder of `development` (sensitivity (ii))."""
    dev = set(sub.loc[[s for s in development if s in sub.index]])
    return sorted(int(s) for s in sites if s in sub.index and sub.loc[s] in dev)


def period(site, date, case, offsets, Ns=NS, gammas=GAMMAS):
    """All methods and settings on one eligible feeder-window, both models."""
    _, ref = evaluate({DAYS: case}, offsets, site, date)  # Part 1, unchanged: the fixed7 reference
    idx = case[0]
    rows = []
    for model in MODELS:
        pv, pt, yv, yt, te = uncalibrated(case, offsets, model)
        r_cal = yv - pv
        bound = fixed7(pt, r_cal)
        np.testing.assert_array_equal(bound, ref[ref.model == model].forecast.to_numpy())
        bc, bt = blocks(idx[case[5] + H]), blocks(idx[te + H])
        runs = [('fixed7', None, None, bound, 0, None)]
        for N in Ns:
            runs.append(('rolling', N, None, rolling(pt, yt, te, r_cal, N), 0, None))
            runs.append(('mondrian', N, None, *mondrian(pt, yt, te, r_cal, N, bt, bc), None))
            for g in gammas:
                b, alpha = aci_path(pt, yt, te, r_cal, N, g)
                runs.append(('aci', N, g, b, 0, alpha))
        for method, N, g, b, fallback, alpha in runs:
            rows.append(dict(site=site, start=date, model=model, method=method, N=N, gamma=g,
                             cal=len(r_cal), test=len(te), fallback=fallback,
                             **scores(yt, b, pt, ref=bound, k=te, alpha=alpha)))
    return rows


def collect(sites, loader, Ns=NS, gammas=GAMMAS):
    """Every eligible feeder-window of `sites`; ineligible ones are listed, never replaced."""
    rows, excluded = [], []
    for site in sites:
        raw = loader(site)  # a read failure stops the run; only the data checks below exclude a feeder
        try:
            s = quarter_hours(raw, site)
        except ValueError as e:
            excluded += [dict(site=site, start=d, reason=str(e)) for d in DATES]
            continue
        for date in DATES:
            cases, offsets, reasons = eligible(s, date)
            if reasons:
                excluded.append(dict(site=site, start=date, reason='; '.join(reasons)))
                continue
            rows += period(site, date, cases[DAYS], offsets, Ns, gammas)
        print('done', site, flush=True)
    return pd.DataFrame(rows), excluded


def summarize(df):
    """One row per model, method and setting: feeder-weighted scores, Part 1's feeder bootstrap (descriptive)."""
    df = df.assign(N=df.N.fillna(0).astype(int), gamma=df.gamma.fillna(0.0))
    keys = ['site', 'start']
    rows = []
    for model, m in df.groupby('model'):
        ref = m[m.method == 'fixed7'].set_index(keys).scaled_loss
        for (method, N, g), x in m.groupby(['method', 'N', 'gamma']):
            cov = x.groupby('site').coverage.mean()
            z = x.set_index(keys).scaled_loss
            diff = (z - ref.loc[z.index]).groupby(level=0).mean()
            lo, hi = bootstrap(cov)
            dlo, dhi = bootstrap(diff)
            base = ref.groupby(level=0).mean().mean()
            fw = lambda col: x.groupby('site')[col].mean().mean()  # periods within feeder, feeders equal
            rows.append(dict(model=model, method=method, N=N or None, gamma=g if method == 'aci' else None,
                feeders=len(cov), periods=len(x), coverage=cov.mean(), coverage_low=lo, coverage_high=hi,
                coverage_worst=x.coverage.min(), below97=float(x.coverage.lt(.97).mean()),
                scaled_loss=fw('scaled_loss'), loss_diff=diff.mean(),
                loss_diff_low=dlo, loss_diff_high=dhi, loss_diff_pct=100 * diff.mean() / base,
                mean_adjustment_kw=fw('mean_adjustment_kw'), mean_adjustment_scaled=fw('mean_adjustment_scaled'),
                bound_change_kw=fw('bound_change_kw'), bound_change_scaled=fw('bound_change_scaled'),
                miss_kw=fw('miss_kw'), miss_streak_mean=float(x.miss_streak.mean()),
                miss_streak_max=int(x.miss_streak.max()), saturated=fw('saturated'),
                fallback=int(x.fallback.sum())))
    return pd.DataFrame(rows)


def choose(summary):
    h = summary[summary.model == 'hybrid']
    n = pick(h[h.method == 'rolling'].reset_index(drop=True))
    N = int(n.N)
    g = pick(h[(h.method == 'aci') & (h.N == N)].reset_index(drop=True))
    chosen = {name: h[(h.method == name) & (h.N.fillna(0) == (N if name != 'fixed7' else 0))
                      & ((h.method != 'aci') | (h.gamma == g.gamma))].iloc[0] for name in
              ('fixed7', 'rolling', 'aci', 'mondrian')}
    cols = ['coverage', 'coverage_low', 'coverage_high', 'coverage_worst', 'below97', 'scaled_loss',
            'loss_diff', 'loss_diff_low', 'loss_diff_high', 'loss_diff_pct', 'mean_adjustment_kw',
            'mean_adjustment_scaled', 'bound_change_kw', 'bound_change_scaled', 'miss_kw', 'miss_streak_mean',
            'miss_streak_max', 'saturated', 'feeders', 'periods']
    return dict(N=N, gamma=float(g.gamma), rule=RULE,
                rolling_met_098=bool((h[h.method == 'rolling'].coverage >= .98).any()),
                aci_met_098=bool((h[(h.method == 'aci') & (h.N == N)].coverage >= .98).any()),
                hybrid_at_choice={k: {c: plain(v[c]) for c in cols} for k, v in chosen.items()})


def plain(v):
    v = v.item() if hasattr(v, 'item') else v
    return None if isinstance(v, float) and np.isnan(v) else v


def develop(sites=SITES, root=None, out=OUT):
    bad = [s for s in sites if s not in SITES]
    if bad:
        raise ValueError(f'Feeders {bad} are not in the development set 001-040')
    started = time.time()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    df, excluded = collect(sites, lambda site: load(site, root))
    df.to_csv(out / 'development.csv', index=False)
    summary = summarize(df)
    summary.to_csv(out / 'development_summary.csv', index=False)
    choice = choose(summary)
    inference = decide(per_feeder(df, choice['N'], choice['gamma']), substations(root))
    del inference['sensitivity']['excluding_shared']  # defined for the confirmation set only
    choice |= dict(development_inference=inference, sites=list(sites), dates=list(DATES), days=DAYS,
        grid_N=list(NS), grid_gamma=list(GAMMAS), eligible_periods=int(df[['site', 'start']].drop_duplicates().shape[0]),
        excluded=excluded, archive_sha256=sha(Path(root or recipe.data_root()) / 'hybrid' / 'bw40.zip'),
        code_sha256=sha(Path(__file__)), runtime_s=round(time.time() - started, 1))
    (out / 'development_choice.json').write_text(json.dumps(choice, indent=2, default=plain))
    return choice


def md5(path):
    h = hashlib.md5()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def versions():
    return {p: importlib.metadata.version(p) for p in PACKAGES} | {'python': platform.python_version()}


def freeze(out=OUT, code_root=ROOT, choice=OUT / 'development_choice.json', downloads=OUT / 'downloads.json'):
    """Write protocol.json (§8, §12.9) before any confirmation measurement is read. Refuses to overwrite."""
    out = Path(out)
    dest = out / 'protocol.json'
    if dest.exists():
        raise ProtocolError(f'{dest} exists; a frozen protocol is never overwritten')
    chosen = json.loads(Path(choice).read_text())
    files = json.loads(Path(downloads).read_text())['files']
    protocol = dict(
        study='Part 2 coverage study: online recalibration of the 90-day hybrid 0.98 upper bound',
        spec='docs/specs/2026-12-17-coverage-study.md (§12 amendment binding)',
        frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        code_sha256={rel: sha(Path(code_root) / rel) for rel in FROZEN},
        development_choice_sha256=sha(choice),
        settings=dict(N=int(chosen['N']), gamma=float(chosen['gamma']), alpha_target=round(1 - Q, 10), quantile=Q,
                      horizon=H, history_days=DAYS, model='hybrid', control='fixed7', challenger='aci',
                      secondary=['rolling', 'mondrian', 'tree (all methods)'],
                      mondrian_blocks_utc=['00-06', '06-12', '12-18', '18-24'], selection_rule=RULE),
        decision_rule=DECISION,
        inference=dict(primary='substation cluster bootstrap', draws=5000, seed=42, interval='95 % percentile',
                       loss_margin=MARGIN, sensitivity=['feeder resampling',
                       'excluding confirmation feeders whose substation also holds a development feeder']),
        feeders=list(CONFIRM_SITES),
        windows=dict(starts_utc=list(DATES), test_days=14, calibration_days=7, history_days=DAYS),
        eligibility='inherited unchanged from Part 1 (90- and 365-day cases must both be eligible); disclosed limit',
        timing=TIMING,
        data_md5={f['name']: f['md5'] for f in files},
        package_versions=versions(),
        recovery='If a serious bug appears after unblinding, the first run is kept and any amended run is disclosed '
                 'beside it. A local git commit is a versioned protocol, weaker evidence of timing than an external '
                 'registration.')
    out.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(protocol, indent=2))
    return protocol


def verify(protocol, code_root=ROOT):
    """Refuse unless protocol.json exists and every frozen file hash and package version matches it."""
    protocol = Path(protocol)
    if not protocol.exists():
        raise ProtocolError(f'No protocol.json at {protocol}: run freeze and commit it first')
    p = json.loads(protocol.read_text())
    if set(p['code_sha256']) != set(FROZEN):
        raise ProtocolError('The frozen file list changed')
    for rel, digest in p['code_sha256'].items():
        if sha(Path(code_root) / rel) != digest:
            raise ProtocolError(f'Frozen file changed: {rel}')
    if versions() != p['package_versions']:
        raise ProtocolError(f'Package versions changed: {versions()} vs {p["package_versions"]}')
    return p


def preflight(root=None):
    """Before any measurement is read: each confirmation archive holds exactly one feeder_NNN.parquet per feeder
    (file names only)."""
    data = Path(root or recipe.data_root()) / 'hybrid' / CONFIRM_DIR
    for name, block in (('feeder_measurement_data_041-080.zip', range(41, 81)),
                        ('feeder_measurement_data_081-120.zip', range(81, 121))):
        with zipfile.ZipFile(data / name) as z:
            files = [n.rsplit('/', 1)[-1] for n in z.namelist()]
        bad = [f'{s:03}' for s in block if files.count(f'feeder_{s:03}.parquet') != 1]
        if bad:
            raise ProtocolError(f'{name}: feeders without exactly one file: {", ".join(bad)}')


def committed(path):
    """True when `path` is tracked by git and identical to HEAD (so protocol.json cannot be edited after freezing)."""
    import os
    import subprocess
    path = Path(path).resolve()
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    run = lambda *a: subprocess.run(['git', '-C', str(path.parent), *a], env=env, capture_output=True)
    return (run('ls-files', '--error-unmatch', path.name).returncode == 0
            and run('diff', '--quiet', 'HEAD', '--', path.name).returncode == 0)


def confirm(root=None, out=OUT, code_root=ROOT):
    """The single confirmation run on feeders 041-120 (§8.3). Refuses before any data access on any mismatch."""
    out = Path(out)
    p = verify(out / 'protocol.json', code_root)
    if (out / 'decision.json').exists():
        raise ProtocolError('decision.json exists: the first confirmation run is kept, never replaced')
    started = time.time()
    data = Path(root or recipe.data_root()) / 'hybrid' / CONFIRM_DIR
    for name, digest in p['data_md5'].items():
        if md5(data / name) != digest:
            raise ProtocolError(f'Data file changed: {name}')
    preflight(root)
    N, gamma = p['settings']['N'], p['settings']['gamma']
    df, excluded = collect(CONFIRM_SITES, lambda site: load_confirmation(site, root), (N,), (gamma,))
    df.to_csv(out / 'confirmation.csv', index=False)
    summarize(df).to_csv(out / 'confirmation_summary.csv', index=False)
    sub = substations(root)
    decision = decide(per_feeder(df, N, gamma), sub, shared_feeders(sub)) | dict(
        N=N, gamma=gamma, protocol_sha256=sha(out / 'protocol.json'),
        eligible_periods=int(df[['site', 'start']].drop_duplicates().shape[0]), excluded=excluded,
        runtime_s=round(time.time() - started, 1))
    (out / 'decision.json').write_text(json.dumps(decision, indent=2, default=plain))
    return decision


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['develop', 'freeze', 'confirm'])
    action = parser.parse_args().action
    if action == 'confirm' and not committed(OUT / 'protocol.json'):
        raise ProtocolError('protocol.json must be committed and unedited before confirm')
    result = develop() if action == 'develop' else freeze() if action == 'freeze' else confirm()
    print(json.dumps(result, indent=2, default=plain))
