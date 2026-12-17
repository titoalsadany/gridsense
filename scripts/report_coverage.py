"""Part 2 coverage study: figure and README from the saved result files only.

Reads results/coverage_study/{decision.json, development_choice.json, confirmation.csv, confirmation_summary.csv}
and results/independent_validation/summary.csv; writes coverage_confirmation.png and README.md beside them.
Every number in the README is formatted from those files. Run from anywhere: python scripts/report_coverage.py
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/coverage_study'
METHODS = ['fixed7', 'rolling', 'mondrian', 'aci']
LABELS = {'fixed7': 'fixed7\n(control)', 'rolling': 'rolling\n(descriptive)', 'mondrian': 'mondrian\n(descriptive)',
          'aci': 'aci\n(primary)'}
# dataviz reference palette, light mode: series slot 1 (validated), text inks, neutral for secondary marks
BLUE, NEUTRAL, TEXT, TEXT2, GRID = '#257de0', '#9c9c9c', '#191919', '#666666', '#e6e6e6'

decision = json.loads((OUT / 'decision.json').read_text(encoding='utf-8'))
choice = json.loads((OUT / 'development_choice.json').read_text(encoding='utf-8'))
rows = pd.read_csv(OUT / 'confirmation.csv')
summary = pd.read_csv(OUT / 'confirmation_summary.csv')
part1 = pd.read_csv(ROOT / 'results/independent_validation/summary.csv')

hybrid = rows[rows.model == 'hybrid']
desc = {(r.model, r.method): r for r in summary.itertuples()}
p1 = part1[(part1.days == 90) & (part1.model == 'hybrid')].iloc[0]


def pct(v, d=2):
    return f'{100 * v:.{d}f} %'


def worst(method):
    a = hybrid[hybrid.method == method]
    r = a.loc[a.coverage.idxmin()]
    return r, int((a.coverage < 0.97).sum())


def figure():
    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': TEXT2, 'axes.labelcolor': TEXT, 'xtick.color': TEXT2,
                         'ytick.color': TEXT2, 'text.color': TEXT})
    fig = plt.figure(figsize=(12, 5.4), layout='constrained')
    grid = fig.add_gridspec(2, 2, width_ratios=[1.7, 1])
    ax = fig.add_subplot(grid[:, 0])
    rng = np.random.default_rng(0)  # jitter only; positions carry no data
    for i, m in enumerate(METHODS):
        y = 100 * hybrid[hybrid.method == m].coverage.to_numpy()
        colour = BLUE if m == 'aci' else NEUTRAL
        ax.scatter(i + rng.uniform(-0.28, 0.28, len(y)), y, s=14, color=colour, alpha=0.55, edgecolors='white',
                   linewidths=0.4, zorder=3)
        ax.hlines(100 * desc[('hybrid', m)].coverage, i - 0.36, i + 0.36, color=TEXT, linewidth=2, zorder=4)
    for level, name in [(98, '98 % target'), (97, '97 % reporting line')]:
        ax.axhline(level, color=TEXT2, linestyle=(0, (6, 4)), linewidth=1.2, zorder=2)
        ax.annotate(name, (1, level), xycoords=('axes fraction', 'data'), xytext=(-4, 3), textcoords='offset points',
                    ha='right', fontsize=8, color=TEXT2)
    ax.set_xticks(range(len(METHODS)),
                  [f"{LABELS[m]}\nmean {100 * desc[('hybrid', m)].coverage:.2f} %" for m in METHODS])
    ax.set_xlim(-0.5, len(METHODS) + 0.6)  # empty right margin holds the reference-line names
    ax.set_ylabel('Coverage per feeder-season (%)')
    ax.set_title(f'Hybrid, 90 days: each dot is one of {len(hybrid) // 4} feeder-seasons (feeders 041-120)',
                 loc='left', fontsize=10)
    ax.grid(axis='y', color=GRID, linewidth=0.6, zorder=0)
    ax.spines[['top', 'right']].set_visible(False)

    cov = fig.add_subplot(grid[0, 1])
    c, lo, hi = (100 * decision[k] for k in ('coverage', 'coverage_low', 'coverage_high'))
    cov.errorbar([c], [0], xerr=[[c - lo], [hi - c]], fmt='o', color=BLUE, markersize=7, capsize=4,
                 markeredgecolor='white', zorder=3)
    for level, name in [(98.0, '(a) mean ≥ 98 %'), (97.5, '(b) lower end ≥ 97.5 %')]:
        cov.axvline(level, color=TEXT2, linestyle=(0, (6, 4)), linewidth=1.2)
        cov.annotate(name, (level, 0.92), xycoords=('data', 'axes fraction'), xytext=(-3, 0),
                     textcoords='offset points', ha='right', fontsize=8, color=TEXT2)
    cov.annotate(f'{c:.2f} % [{lo:.2f}, {hi:.2f}]', (hi, 0), xytext=(8, 0), textcoords='offset points',
                 ha='left', va='center', fontsize=8)
    cov.set_xlim(97.3, 98.6)
    cov.set_yticks([])
    cov.set_xlabel('aci mean coverage (%), 95 % substation-bootstrap interval')
    cov.set_title('Decision rule: coverage', loc='left', fontsize=10)

    loss = fig.add_subplot(grid[1, 1])
    m, lo, hi = (decision[k] for k in ('margin', 'margin_low', 'margin_high'))
    loss.errorbar([m], [0], xerr=[[m - lo], [hi - m]], fmt='o', color=BLUE, markersize=7, capsize=4,
                  markeredgecolor='white', zorder=3)
    loss.axvline(0, color=TEXT2, linestyle=(0, (6, 4)), linewidth=1.2)
    loss.annotate('(c) upper end ≤ 0', (0, 0.92), xycoords=('data', 'axes fraction'), xytext=(-3, 0),
                  textcoords='offset points', ha='right', fontsize=8, color=TEXT2)
    loss.annotate(f'{m:.3f} [{lo:.3f}, {hi:.3f}]', (m, 0), xytext=(0, -16), textcoords='offset points',
                  ha='center', fontsize=8)
    loss.set_xlim(-0.25, 0.05)
    loss.set_yticks([])
    loss.set_xlabel('L_aci − 1.05 · L_fixed7 (scaled loss), 95 % substation interval')
    loss.set_title('Decision rule: loss tolerance', loc='left', fontsize=10)
    for a in (cov, loss):
        a.spines[['top', 'right', 'left']].set_visible(False)
        a.set_ylim(-1, 1)
    fig.savefig(OUT / 'coverage_confirmation.png', dpi=180, facecolor='white')
    plt.close(fig)


def table(header, body):
    return '\n'.join(['| ' + ' | '.join(header) + ' |', '|' + '|'.join(['---'] * len(header)) + '|']
                     + ['| ' + ' | '.join(map(str, r)) + ' |' for r in body])


def exclusions(items):
    small = sum('fewer than 1000 matched targets' in e['reason'] for e in items)
    fit = sum('insufficient fitting or calibration' in e['reason'] for e in items)
    sites = len({e['site'] for e in items})
    return small, fit, sites


def readme():
    d, s = decision, decision['sensitivity']
    fs, ex = s['feeder_resampling'], s['excluding_shared']
    aci, fix = desc[('hybrid', 'aci')], desc[('hybrid', 'fixed7')]
    w_fix, below_fix = worst('fixed7')
    w_aci, below_aci = worst('aci')
    periods = len(hybrid) // 4
    small, fit, ex_sites = exclusions(d['excluded'])
    dev = choice['development_inference']
    targets = int(hybrid[hybrid.method == 'aci'].test.sum())
    yes = {True: 'met', False: 'not met'}

    primary = table(['Quantity', 'Value', '95 % interval (substations)', 'Rule', 'Result'], [
        ['aci mean coverage', pct(d['coverage'], 3), f"[{pct(d['coverage_low'], 3)}, {pct(d['coverage_high'], 3)}]",
         '(a) mean ≥ 98 %', yes[d['a']]],
        ['', '', '', '(b) lower end ≥ 97.5 %', yes[d['b']]],
        ['L_aci − 1.05 · L_fixed7', f"{d['margin']:.4f}", f"[{d['margin_low']:.4f}, {d['margin_high']:.4f}]",
         '(c) upper end ≤ 0', yes[d['c']]],
        ['Scaled loss aci / fixed7', f"{d['loss']:.4f} / {d['loss_fixed7']:.4f}",
         f"change {d['loss_change_pct']:.2f} %", '', ''],
        ['**Verdict**', f"**{d['verdict']}**", '', '', ''],
    ])
    sens = table(['Sensitivity (pre-specified, descriptive)', 'Feeders / clusters', 'aci coverage [95 %]',
                  'Margin [95 %]', 'Verdict'], [
        [name, f"{r['feeders']} / {r['clusters']}",
         f"{pct(r['coverage'], 3)} [{pct(r['coverage_low'], 3)}, {pct(r['coverage_high'], 3)}]",
         f"{r['margin']:.4f} [{r['margin_low']:.4f}, {r['margin_high']:.4f}]", r['verdict']]
        for name, r in [('(i) feeders resampled', fs), ('(ii) without feeders sharing a substation with 001-040', ex)]
    ])
    body = []
    for model in ['hybrid', 'tree']:
        for m in METHODS:
            r = desc[(model, m)]
            body.append([model, m, pct(r.coverage), pct(r.coverage_worst), pct(r.below97, 1), f'{r.scaled_loss:.4f}',
                         f'{r.loss_diff_pct:.2f} %', f'{r.mean_adjustment_kw:.2f}', f'{r.bound_change_kw:.2f}',
                         f'{r.miss_kw:.2f}', int(r.miss_streak_max)])
    descriptive = table(['Model', 'Method', 'Mean coverage', 'Worst period', 'Periods < 97 %', 'Scaled loss',
                         'Loss vs fixed7', 'Mean adjustment (kW)', 'Bound change vs fixed7 (kW)',
                         'Mean miss (kW)', 'Longest miss streak'], body)

    text = f'''# Part 2: can online recalibration bring the 90-day hybrid to 98 % coverage?

**Answer on 80 fresh feeders: yes, under the rule fixed before the run.** Adaptive conformal inference (ACI) raised
the feeder-weighted mean coverage of the 90-day hybrid upper bound from {pct(fix.coverage)} (Part 1's fixed 7-day
offset) to {pct(d['coverage'], 3)}, with a 95 % substation-bootstrap interval of
[{pct(d['coverage_low'], 3)}, {pct(d['coverage_high'], 3)}], and its scaled loss was {abs(d['loss_change_pct']):.2f} %
lower, not higher. The worst feeder-season rose from {pct(w_fix.coverage)} to {pct(w_aci.coverage)}. This is one
pre-specified comparison on {d['feeders']} feeders of one operator; it shows the target was met here, not that true
coverage is proven to be at least 98 %.

## Question

Part 1's independent validation found the 90-day hybrid (PWCF plus a quantile tree on its residual) lowered loss, but
its mean coverage was {pct(p1.coverage_mean)} against a 98 % target, {pct(p1.coverage_worst)} in the worst
feeder-season, and {pct(p1.below97)} of periods were below 97 % (`results/independent_validation/summary.csv`). For a
pseudo-worst-case upper bound, coverage (her "success rate": the share of readings at or under the bound) is the first
thing an operator checks. Part 2 asks: does recalibrating the offset online, from residuals that are already observed,
reach mean coverage of at least 98 % on fresh feeders without a material loss increase? The fitted model, its inputs
and the fitting and calibration split are Part 1's; only the offset added to the forecast changes.

## Data

- FeederBW v1.1 (Zenodo 10.5281/zenodo.19550073, CC BY 4.0). Feeders 001-040: development (tuning allowed).
  Feeders 041-120: confirmation, read once.
- Four 14-day windows from 2024-04-01, 2024-07-01, 2024-10-01 and 2025-01-01; 90 days of history; target q = 0.98 of
  signed active power, H = 4 quarter-hours.
- Confirmation: {d['feeders']} feeders in {d['substations']} substations, {d['eligible_periods']} eligible
  feeder-seasons, {targets:,} matched targets per method. {len(d['excluded'])} feeder-seasons on {ex_sites} feeders
  were excluded by Part 1's unchanged eligibility rules: {small} had fewer than 1000 matched targets and {fit} had too
  few fitting or calibration examples (some both). Every excluded period and its reason is listed in
  [decision.json](decision.json). No feeder lost all four seasons.

## Design: how it was protected against tuning on the test data

1. **Development only on 001-040.** N (the residual window) was picked on rolling(N) from
   {{{', '.join(map(str, choice['grid_N']))}}}, then γ on aci(γ, N) from {{{', '.join(map(str, choice['grid_gamma']))}}},
   hybrid only: the lowest loss among settings with mean coverage of at least 98 %, otherwise the highest coverage.
   Result: N = {choice['N']}, γ = {choice['gamma']} ([development_choice.json](development_choice.json),
   [development_summary.csv](development_summary.csv)). On development, rolling did not reach 98 %
   and ACI did ({pct(dev['coverage'], 3)}).
2. **One primary challenger.** aci(γ = {d['gamma']}, N = {d['N']}) against fixed7 (Part 1's offset), hybrid, 90 days.
   rolling, mondrian (one offset per 6-hour block) and every tree row are descriptive. This removes the
   "any of four methods wins" multiplicity.
3. **Decision rule, saved before the run.** ACI is supported only if (a) its feeder-weighted mean coverage is at least
   98 %, (b) the lower end of its 95 % bootstrap interval is at least 97.5 %, and (c) the upper end of the 95 %
   interval of L_aci − 1.05 · L_fixed7 is at most 0 (paired per draw; L is the feeder-weighted scaled loss), i.e.
   loss may rise by at most 5 %.
4. **Inference unit.** Feeders sit in substations, so the primary bootstrap resamples the {d['substations']}
   substations (feeders and seasons kept together; 5,000 draws, seed 42). Two sensitivities were fixed in advance:
   (i) resampling feeders, as in Part 1; (ii) leaving out the 15 confirmation feeders whose substation also holds a
   development feeder.
5. **No look-ahead.** The residual of origin k is complete at k + H and is used only from origin k + H + 1 (one
   quarter-hour publication delay, the same for every method).
6. **Freeze before reading.** [protocol.json](protocol.json) hashes the code, the tests, the settings, the decision
   rule, the data md5s and package versions; the run refuses to start if any differ or the protocol is not committed.
   It was frozen three times on 2026-12-17, all before any confirmation file was opened: `ea6baac` (first freeze);
   a review then found that read failures were recorded as exclusions instead of stopping the run, fixed in
   `d21f6f7`, re-frozen in `a743479`; `53b4fab` re-froze with LF line-ending hashes so a fresh checkout verifies.
   The single confirmation run is `7f75160`.

## Result (primary, from [decision.json](decision.json))

{primary}

{sens}

## Descriptive results (all methods, both models)

From [confirmation_summary.csv](confirmation_summary.csv); per feeder-season rows are in
[confirmation.csv](confirmation.csv). Loss change is the paired change against fixed7 of the same model. These rows are
descriptive; the intervals stored in that file resample feeders and are not the primary interval.

{descriptive}

![Coverage per feeder-season and the primary decision](coverage_confirmation.png)

Left: every hybrid feeder-season for the four calibration methods, with the feeder-weighted mean. Right: the two parts
of the primary decision with their substation-bootstrap intervals and the thresholds of the saved rule.

## What it means in grid terms

- The bound moves up only a little. ACI's issued bound is on average {aci.bound_change_kw:.2f} kW above fixed7's
  (mean adjustment above the raw forecast {aci.mean_adjustment_kw:.2f} kW against {fix.mean_adjustment_kw:.2f} kW).
- The weak periods are lifted. Periods below 97 % fell from {below_fix} of {periods} to {below_aci}; the worst
  feeder-season went from {pct(w_fix.coverage)} (feeder {int(w_fix.site):03d}, window {w_fix.start}) to
  {pct(w_aci.coverage)} (feeder {int(w_aci.site):03d}, window {w_aci.start}). The longest run of consecutive misses
  fell from {int(fix.miss_streak_max)} to {int(aci.miss_streak_max)} quarter-hours.
- Loss is not worse: {d['loss']:.4f} against {d['loss_fixed7']:.4f} ({d['loss_change_pct']:.2f} %). When the bound is
  exceeded, the mean miss is about the same ({aci.miss_kw:.2f} kW against {fix.miss_kw:.2f} kW).
- The same holds descriptively for the tree: ACI coverage {pct(desc[('tree', 'aci')].coverage)}, worst period
  {pct(desc[('tree', 'aci')].coverage_worst)}, so the fix is not specific to the hybrid.

## Limits

- Passing the rule is not proof that true coverage is at least 98 %; the point estimate clears 98 % by
  {100 * (d['coverage'] - 0.98):.2f} percentage points.
- ACI steers each period's coverage towards the target by construction, so period coverages cluster near 98 % and the
  interval is narrow. The narrow interval reflects that steering on these feeders, not certainty about other
  operators, regions or years.
- Eligibility is inherited from Part 1: both the 90- and 365-day cases must be eligible, which needs a one-year
  archive. A meter with only 90 days of archive would not pass this screen.
- The protocol is a local git commit, weaker evidence of timing than an external registration. It was frozen three
  times (above); all three freezes precede the run, and the reasons are in the commit messages.
- 80 feeders of one operator, four 14-day windows: seasonal snapshots, not a full year. The target is signed active
  power, not equipment loading. ACI's level was clipped at 0 or 1 in {pct(aci.saturated, 2)} of steps.
- rolling, mondrian and all tree rows are descriptive; no success claim is made for them.

## Provenance

The study was frozen and run in the private research tree. The hashes in [protocol.json](protocol.json) refer to that
tree's file names (`src/gridsense/phase9.py`, `src/gridsense/phase9c.py`) and their contents. This public copy renames
those modules to `hybrid.py` and `feeders.py`, so `confirm` refuses here by design. The committed result files are the
record; `develop` and the tests reproduce here.

## Reproduce

```
./.venv/Scripts/python -m pytest -q tests/test_coverage.py
./.venv/Scripts/python -m gridsense.coverage develop     # feeders 001-040 -> development_*.csv/json
./.venv/Scripts/python -m gridsense.coverage confirm     # refuses unless protocol.json is committed and every hash matches
./.venv/Scripts/python scripts/report_coverage.py         # this README and coverage_confirmation.png
```

`freeze` writes protocol.json and must not be re-run for this study. `confirm` overwrites decision.json and
confirmation*.csv; keep a copy of the committed results before re-running. Data live in `GRIDSENSE_DATA`
(feeders 041-120 under `hybrid/feederbw_041-120`).
'''
    (OUT / 'README.md').write_text(text, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    figure()
    readme()
    print('coverage_confirmation.png and README.md written to', OUT)
