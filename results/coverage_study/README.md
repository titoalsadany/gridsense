# Part 2: can online recalibration bring the 90-day hybrid to 98 % coverage?

**Answer on 80 fresh feeders: yes, under the rule fixed before the run.** Adaptive conformal inference (ACI) raised
the feeder-weighted mean coverage of the 90-day hybrid upper bound from 97.53 % (Part 1's fixed 7-day
offset) to 98.056 %, with a 95 % substation-bootstrap interval of
[98.028 %, 98.085 %], and its scaled loss was 1.26 %
lower, not higher. The worst feeder-season rose from 86.57 % to 97.31 %. This is one
pre-specified comparison on 80 feeders of one operator; it shows the target was met here, not that true
coverage is proven to be at least 98 %.

## Question

Part 1's independent validation found the 90-day hybrid (PWCF plus a quantile tree on its residual) lowered loss, but
its mean coverage was 97.01 % against a 98 % target, 84.78 % in the worst
feeder-season, and 30.88 % of periods were below 97 % (`results/independent_validation/summary.csv`). For a
pseudo-worst-case upper bound, coverage (her "success rate": the share of readings at or under the bound) is the first
thing an operator checks. Part 2 asks: does recalibrating the offset online, from residuals that are already observed,
reach mean coverage of at least 98 % on fresh feeders without a material loss increase? The fitted model, its inputs
and the fitting and calibration split are Part 1's; only the offset added to the forecast changes.

## Data

- FeederBW v1.1 (Zenodo 10.5281/zenodo.19550073, CC BY 4.0). Feeders 001-040: development (tuning allowed).
  Feeders 041-120: confirmation, read once.
- Four 14-day windows from 2024-04-01, 2024-07-01, 2024-10-01 and 2025-01-01; 90 days of history; target q = 0.98 of
  signed active power, H = 4 quarter-hours.
- Confirmation: 80 feeders in 62 substations, 299 eligible
  feeder-seasons, 397,932 matched targets per method. 21 feeder-seasons on 14 feeders
  were excluded by Part 1's unchanged eligibility rules: 19 had fewer than 1000 matched targets and 16 had too
  few fitting or calibration examples (some both). Every excluded period and its reason is listed in
  [decision.json](decision.json). No feeder lost all four seasons.

## Design: how it was protected against tuning on the test data

1. **Development only on 001-040.** N (the residual window) was picked on rolling(N) from
   {672, 1344, 2688}, then γ on aci(γ, N) from {0.002, 0.005, 0.01, 0.02},
   hybrid only: the lowest loss among settings with mean coverage of at least 98 %, otherwise the highest coverage.
   Result: N = 1344, γ = 0.002 ([development_choice.json](development_choice.json),
   [development_summary.csv](development_summary.csv)). On development, rolling did not reach 98 %
   and ACI did (98.021 %).
2. **One primary challenger.** aci(γ = 0.002, N = 1344) against fixed7 (Part 1's offset), hybrid, 90 days.
   rolling, mondrian (one offset per 6-hour block) and every tree row are descriptive. This removes the
   "any of four methods wins" multiplicity.
3. **Decision rule, saved before the run.** ACI is supported only if (a) its feeder-weighted mean coverage is at least
   98 %, (b) the lower end of its 95 % bootstrap interval is at least 97.5 %, and (c) the upper end of the 95 %
   interval of L_aci − 1.05 · L_fixed7 is at most 0 (paired per draw; L is the feeder-weighted scaled loss), i.e.
   loss may rise by at most 5 %.
4. **Inference unit.** Feeders sit in substations, so the primary bootstrap resamples the 62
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

| Quantity | Value | 95 % interval (substations) | Rule | Result |
|---|---|---|---|---|
| aci mean coverage | 98.056 % | [98.028 %, 98.085 %] | (a) mean ≥ 98 % | met |
|  |  |  | (b) lower end ≥ 97.5 % | met |
| L_aci − 1.05 · L_fixed7 | -0.1325 | [-0.1570, -0.1114] | (c) upper end ≤ 0 | met |
| Scaled loss aci / fixed7 | 2.0885 / 2.1152 | change -1.26 % |  |  |
| **Verdict** | **supported** |  |  |  |

| Sensitivity (pre-specified, descriptive) | Feeders / clusters | aci coverage [95 %] | Margin [95 %] | Verdict |
|---|---|---|---|---|
| (i) feeders resampled | 80 / 80 | 98.056 % [98.026 %, 98.086 %] | -0.1325 [-0.1581, -0.1100] | supported |
| (ii) without feeders sharing a substation with 001-040 | 65 / 51 | 98.047 % [98.017 %, 98.079 %] | -0.1224 [-0.1436, -0.1036] | supported |

## Descriptive results (all methods, both models)

From [confirmation_summary.csv](confirmation_summary.csv); per feeder-season rows are in
[confirmation.csv](confirmation.csv). Loss change is the paired change against fixed7 of the same model. These rows are
descriptive; the intervals stored in that file resample feeders and are not the primary interval.

| Model | Method | Mean coverage | Worst period | Periods < 97 % | Scaled loss | Loss vs fixed7 | Mean adjustment (kW) | Bound change vs fixed7 (kW) | Mean miss (kW) | Longest miss streak |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fixed7 | 97.53 % | 86.57 % | 26.1 % | 2.1152 | 0.00 % | 2.31 | 0.00 | 3.30 | 15 |
| hybrid | rolling | 97.91 % | 94.78 % | 9.7 % | 2.0651 | -2.37 % | 2.57 | 0.26 | 3.27 | 9 |
| hybrid | mondrian | 97.58 % | 93.13 % | 24.1 % | 2.0436 | -3.39 % | 2.43 | 0.12 | 2.87 | 10 |
| hybrid | aci | 98.06 % | 97.31 % | 0.0 % | 2.0885 | -1.26 % | 3.02 | 0.71 | 3.30 | 9 |
| tree | fixed7 | 97.35 % | 88.27 % | 32.4 % | 2.1549 | 0.00 % | 2.70 | 0.00 | 3.30 | 27 |
| tree | rolling | 97.80 % | 94.40 % | 15.7 % | 2.0901 | -3.01 % | 3.05 | 0.35 | 3.28 | 15 |
| tree | mondrian | 97.45 % | 93.73 % | 32.1 % | 2.0536 | -4.70 % | 2.73 | 0.03 | 2.88 | 13 |
| tree | aci | 98.01 % | 97.24 % | 0.0 % | 2.1034 | -2.39 % | 3.66 | 0.96 | 3.28 | 17 |

![Coverage per feeder-season and the primary decision](coverage_confirmation.png)

Left: every hybrid feeder-season for the four calibration methods, with the feeder-weighted mean. Right: the two parts
of the primary decision with their substation-bootstrap intervals and the thresholds of the saved rule.

## What it means in grid terms

- The bound moves up only a little. ACI's issued bound is on average 0.71 kW above fixed7's
  (mean adjustment above the raw forecast 3.02 kW against 2.31 kW).
- The weak periods are lifted. Periods below 97 % fell from 78 of 299 to 0; the worst
  feeder-season went from 86.57 % (feeder 088, window 2024-10-01) to
  97.31 % (feeder 057, window 2025-01-01). The longest run of consecutive misses
  fell from 15 to 9 quarter-hours.
- Loss is not worse: 2.0885 against 2.1152 (-1.26 %). When the bound is
  exceeded, the mean miss is about the same (3.30 kW against 3.30 kW).
- The same holds descriptively for the tree: ACI coverage 98.01 %, worst period
  97.24 %, so the fix is not specific to the hybrid.

## Limits

- Passing the rule is not proof that true coverage is at least 98 %; the point estimate clears 98 % by
  0.06 percentage points.
- ACI steers each period's coverage towards the target by construction, so period coverages cluster near 98 % and the
  interval is narrow. The narrow interval reflects that steering on these feeders, not certainty about other
  operators, regions or years.
- Eligibility is inherited from Part 1: both the 90- and 365-day cases must be eligible, which needs a one-year
  archive. A meter with only 90 days of archive would not pass this screen.
- The protocol is a local git commit, weaker evidence of timing than an external registration. It was frozen three
  times (above); all three freezes precede the run, and the reasons are in the commit messages.
- 80 feeders of one operator, four 14-day windows: seasonal snapshots, not a full year. The target is signed active
  power, not equipment loading. ACI's level was clipped at 0 or 1 in 0.29 % of steps.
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
