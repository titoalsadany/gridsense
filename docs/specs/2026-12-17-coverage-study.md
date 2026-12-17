# Part 2 coverage study: can recalibration from completed observations reach 98 % coverage?

Status: **approved by Mohamed 2026-12-17** (loss margin 5 %; tree run as a secondary descriptive comparison) · design: docs/specs/2026-12-17-part2-coverage-design.md (approved) ·
branch `part2-coverage` · builds on `src/gridsense/independent_validation.py` and `phase9c.prepare`.

## 1. Why
Part 1's independent study (results/independent_validation) found the 90-day hybrid (PWCF + quantile tree) lowers
scaled pinball loss by 4.73 % against the 90-day tree, but its mean coverage is 97.01 % (target 98 %), 84.78 % in
the worst feeder-window, and 21 of 68 periods are below 97 %. For an upper bound used as a pseudo-worst case, the
share of readings at or under the bound is the first property an operator checks. In Dr. Balouchi Anaraki's work
this is the **success rate** of the upper boundary; for an upper bound it is the same quantity as our coverage,
so we report it under both names rather than as a separate metric.

Today each period gets one additive offset from the last 7 days before the test (about 670 residuals; at q = 0.98
only about 13 exceed it, a noisy estimate), then the offset stays fixed for 14 days. If demand shifts (January;
feeder 016 in July, feeder 035 in January), the bound cannot follow. Online recalibration from completed
observations is the standard remedy under non-exchangeable data (Gibbs & Candès 2021, adaptive conformal
inference). This study tests whether it works here, on feeders nobody has looked at.

## 2. Question and hypothesis
- **Primary question:** for the 90-day hybrid, does an online recalibration method reach mean coverage ≥ 98 %
  across fresh feeders without a material increase in scaled loss over the fixed 7-day offset?
- **H1:** at least one pre-specified method meets the decision rule (§7). **H0:** none does. Both outcomes are
  reported.
- Secondary (descriptive): the same methods on the 90-day tree; worst-period coverage; share of periods < 97 %.

## 3. Data
- FeederBW v1.1 (Zenodo 10.5281/zenodo.19550073, CC BY 4.0; Treutlein et al., Scientific Data 13, 1283, 2026).
- **Development set:** feeders 001-040 (`bw40.zip`, already evaluated in Part 1; tuning allowed here only).
- **Confirmation set:** feeders 041-120 (`feeder_measurement_data_041-080.zip`, `..._081-120.zip`, downloaded
  2026-12-17 to `GRIDSENSE_DATA/phase9/feederbw_041-120/` (local path redacted; `hybrid/` in the public layout), md5 equal to the Zenodo record). No
  file of the confirmation set is opened before `protocol.json` (§8) is committed.
- Preparation identical to Part 1: complete 15-min means of 1-min data (`independent_validation.quarter_hours`),
  duplicate timestamps rejected, no gap filling; windows of 14 days starting 2024-04-01, 2024-07-01, 2024-10-01,
  2025-01-01 (UTC); 90 days of history; same eligibility rules (≥ 1000 matched targets, ≥ 250 fitting and ≥ 80
  calibration examples). Excluded periods are reported, never replaced.

## 4. Forecast (unchanged from Part 1)
Target: q = 0.98 of signed active power, H = 4 (45 min after the latest completed interval). Hybrid: PWCF (28-day
context, gap rule) + `HistGradientBoostingRegressor(quantile, 0.98, max_iter=80, max_leaf_nodes=15,
early_stopping=False, random_state=0)` on the residual with PWCF as an input. The fitted model, its inputs and the
fitting/calibration split are exactly Part 1's; **only the offset added to the forecast changes.**

## 5. Calibration methods
Let r_k = y_k − p_k be the residual of origin k (truth minus uncalibrated forecast). r_k becomes known only when
target interval k + H is complete, i.e. it may be used at origins j ≥ k + H + 1. The initial state of every
method comes from the 7-day calibration residuals of Part 1.
1. **fixed7 (control):** Part 1's offset, `quantile(r_cal, 0.98, method="higher")`, fixed for the window.
2. **rolling(N):** at origin j, the 0.98 "higher" quantile of the last N known residuals (calibration then test).
   N chosen on development from {672, 1344, 2688} (7, 14, 28 days; values beyond the available calibration +
   completed test residuals use what exists).
3. **aci(γ):** adaptive conformal inference: α_{j+1} = α_j + γ (α* − err_j), α* = 0.02, err_j = 1 if the
   newly known residual of origin j − H − 1 exceeded its offset; offset = quantile of the rolling-N residual set
   at level 1 − α_j (clipped to [0, 1]). γ chosen on development from {0.002, 0.005, 0.01, 0.02}; N = the
   rolling(N) choice.
4. **mondrian:** fixed7, but a separate 0.98 offset for each of four 6-hour target blocks (00-06, 06-12, 12-18,
   18-24 UTC) from calibration residuals, updated like rolling(N) within each block.
Hyper-parameters are frozen after development (§8). No method sees a residual before it is known.

## 6. Scores (all per feeder-window period, then averaged within feeder, then feeders weighted equally)
- Coverage = success rate = mean(y ≤ bound). Also worst period and share of periods < 97 %.
- Scaled loss = 100 × mean pinball(0.98) / mean |y| (Part 1's score).
- Mean bound width above the uncalibrated forecast (kW, and scaled by mean |y|): what the coverage costs.
- Uncertainty: paired feeder bootstrap, 5,000 resamples, seed 42, seasons kept together within a feeder.

## 7. Decision rule (fixed before the confirmation run)
A method is **supported** on the confirmation set if all hold:
(a) feeder-weighted mean coverage ≥ 0.98;
(b) the lower end of its 95 % bootstrap interval for mean coverage ≥ 0.975;
(c) its paired scaled-loss increase over fixed7 has a 95 % interval upper end ≤ 5 % of fixed7's mean loss.
If several are supported, the one with the lower mean loss is named best; all are reported. If none is supported,
the result is "not supported" and the README says so. Four methods are compared, so intervals are read as
descriptive beyond the decision rule; no further hypothesis tests are added after the run.

## 8. Protocol and order of work
1. Build and test the methods (TDD) on synthetic series; tune N and γ on feeders 001-040 only; write
   `results/coverage_study/development.csv`.
2. Write `results/coverage_study/protocol.json`: chosen N and γ, decision rule, feeders, windows, code file
   hashes, package versions, data file md5s. Commit it. Its commit hash is the pre-registration.
3. Only then extract and read feeders 041-120 and run once. The run refuses to start if any frozen file hash
   differs from the protocol.
4. Report `results/coverage_study/README.md` + figure (coverage vs loss per method with intervals; per-period
   coverage strip), numbers only from the result files. Add the outcome to docs/research/HISTORY.md (Part 2).

## 9. Tests (each pinning a rule; negative gate for each)
- No residual is used before it is known (origin j uses only r_k with k ≤ j − H − 1).
- rolling(N) with N ≥ all residuals equals the fixed quantile of everything known (sanity).
- aci with γ = 0 equals the fixed-level rolling method.
- Mondrian blocks use only their own block's residuals.
- The confirmation runner refuses to run when a frozen hash differs, and when protocol.json is absent.
- Feeders 041-120 are never read by the development command.

## 10. Not in scope
New models or features, a different horizon or quantile, tuning on 041-120, physical overload claims.

## 11. Calls for Mohamed
1. **Loss margin 5 %** in (c) — recommended; stricter (3 %) makes "supported" harder, looser (10 %) easier.
2. **Run the tree too** as a secondary, descriptive comparison (recommended: shows whether the fix is hybrid-specific).

## 12. Amendment before freezing (2026-12-17, decided by Mohamed after the development run and the external handoff review; confirmation data still unopened)
Formalised after development began; recorded here before any feeder 041-120 measurement is read.
1. **Selection rule (approved):** sequential tuning on 001-040, hybrid only: first N on rolling(N), then γ on
   aci(γ, N*); among settings with feeder-weighted mean coverage ≥ 0.98 take the lowest scaled loss, otherwise
   the highest coverage; ties → lower loss, then smaller N, then smaller γ. Result: N* = 1344, γ* = 0.002. A
   fallback winner (rolling) is a candidate, not a method that met the target.
2. **One primary challenger:** aci(γ = 0.002, N = 1344) vs fixed7, hybrid, 90 days. rolling, mondrian and all tree
   rows are secondary and descriptive (individual intervals, no success claim). This removes the multiplicity of
   "any method wins".
3. **Decision rule (option A, approved):** aci is supported iff (a) feeder-weighted mean coverage ≥ 0.98, (b) the
   lower end of its 95 % cluster-bootstrap interval ≥ 0.975, and (c) the upper end of the 95 % interval of
   L_aci − 1.05 · L_fixed7 ≤ 0 (paired, per draw; L = feeder-weighted scaled loss). Passing means the observed
   target and the agreed tolerance were met, not that true coverage is proven ≥ 0.98. Near misses are reported
   with their estimates and intervals; "compatible with 98 %" is used only descriptively.
4. **Inference unit:** feeders are nested in substations (metadata v1.1: the 80 confirmation feeders lie in 62
   substations; 11 of them also hold 15 development feeders). Primary bootstrap resamples **substations**, keeping
   each substation's feeders and their seasons together; 5,000 draws, seed 42. Sensitivity (pre-specified):
   (i) feeder-level resampling as in Part 1; (ii) excluding the 15 confirmation feeders whose substation also has a
   development feeder.
5. **Timing convention:** an origin j has data through completed interval j; the residual of origin k is complete
   at k + H but is used from origin k + H + 1 (one quarter-hour publication delay, conservative, identical for
   every method; fixed7 is unaffected).
6. **Available history:** 7 calibration days + 14 test days give at most 2,016 residuals per period, so N is a cap
   on what exists; a 6-hour block holds at most 504, so mondrian results are identical for every N (verified on
   development: max difference 0). Reported as expanding within-block history.
7. **Eligibility:** inherited unchanged from Part 1 (both 90- and 365-day cases must be eligible, which needs a
   one-year archive). Kept for exact comparability; disclosed as a limit: a meter with only 90 days of archive would
   not pass this screen.
8. **Metrics wording:** `width` is renamed "mean signed adjustment above the raw forecast" (it can be negative).
   Also reported: paired mean change of the issued bound vs fixed7 (kW and scaled), mean miss size (kW) when
   y > bound, ACI saturation share (α clipped at 0 or 1) and longest miss streak.
9. **Freeze and recovery:** protocol.json hashes coverage.py, independent_validation.py, phase9c.py, phase9.py,
   suite/pwcf.py, tests/test_coverage.py, settings, decision rule, data md5s and package versions; the confirm
   command refuses on any mismatch. If a serious bug appears after unblinding, the first run is kept and any
   amended run is disclosed beside it. A local git commit is a versioned protocol, weaker evidence of timing than
   an external registration; stated as such.
