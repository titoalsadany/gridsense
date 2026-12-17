# GridSense research history

I started with a broad question: can open data and simple, checkable models tell a low-voltage grid operator
early that a feeder or transformer is heading for stress? Over a week of work it narrowed to one forecasting
question: how good is a pseudo-worst-case upper bound for a newly monitored feeder, and does a learned
correction to PWCF make it better? Part 1 is that week in order. Part 2 starts from the weakness Part 1 left open.

Every number below is copied from a committed file, named in brackets right after it.
Paths marked † are in the private research archive.

## How the question narrowed

| Stage | Question | Answer in one line | Source |
|---|---|---|---|
| Phase 0 | Can a simulated LV grid show stress, charging relief and warnings end to end? | Yes on SimBench; warnings and anomaly detection were the weak parts. | (`results/village_high_ev/report.md`) |
| Phase 1 | Is the simulated data honest? | Only after refusing extra EV fleets on grids that already contain chargers. | (`docs/data_card_simbench.md`) |
| Phase 2a | Do ML bounds beat PWCF on simulated targets? | Sometimes; often no model beats it, especially in winter. | (`results/benchmarks_leaderboard/report.md`) |
| Phase 2 | Is the measured WPuQ district usable? | Yes, with a coverage rule and the PV sign handled. | (`docs/data_card_wpuq.md`) |
| Phase 3 | Do bounds catch real peaks; are heat pumps harder? | Bounds caught the few peaks; the heat-pump hypothesis was not supported. | (`results/district_wpuq/README.md`) |
| Phase 3b / 4 | Does pretraining on simulation help an LSTM on measured data? | Only with little data; the benefit vanishes with full history, and PWCF beat it at one month. | (`results/transfer_sim2real/REVIEW.md`) |
| Phase 5 | Can meter monitoring find injected faults? | The full monitor found most injections; real-fault accuracy is unknown. | (`results/detection/README.md`) |
| Phase 6 | What do future grids and charging schedules do? | Limits held; delayed charging cut the rural 2034 peak. | (`results/flexibility/README.md`) |
| Phase 9 / 9b | Can a learned correction improve PWCF? | Yes on Slovenian stations; on German data the tree was the one to beat. | (`results/validation/README.md`) |
| Phase 9c | How much local history does a feeder need? | 90 days was selected for confirmation. A minimum was not established. Feeder 016 showed how fragile the average is. | (`results/feeders/README.md`) |
| Independent validation | Does the fixed procedure hold on 19 reserved feeders? | Lower loss than the tree, but coverage below the 98% target. | (`docs/research/final_research_report.md`) |
| Part 2 | Can recalibration fix the coverage? | Yes on 80 fresh feeders: ACI reached 98.056 % mean coverage, with lower loss than the fixed offset. | (`results/coverage_study/README.md`) |

# Part 1 (11-17 Dec 2026)

## Phase 0: GridSense v0.1 on SimBench (11-14 Dec)

**Question.** Can one pipeline go from a simulated LV grid to a forecast, a warning, a smart-charging schedule
and an anomaly flag, with every action checked by power flow?

**What I did.** I built a fast year-long power flow, validated it against pandapower in every run, added an EV
fleet, gradient-boosting forecasts with a q95 bound, valley-filling smart charging and Isolation Forest on
injected faults (`results/village_high_ev/report.md`). Three studies ran on two SimBench base grids. Later I split
warnings into early, late, missed and onset unknown.

**Result.**
- Fast solver vs pandapower: largest voltage difference 5.3e-09 p.u. (`results/village_high_ev/report.md`).
- Uncontrolled charging pushed the rural transformer to 111.6 %; forecast-based smart charging kept it at 41.3 % with 0.0 kWh unmet (`results/village_high_ev/report.md`).
- One hour ahead, the q95 bound warned with recall 0.29 where the point forecast had 0.00 (`results/village_high_ev/report.md`).
- Isolation Forest on injected faults: F1 0.30 (`results/village_high_ev/report.md`).

**What it changed next.** Point forecasts do not warn; bounds do. That moved the project towards upper bounds
and towards PWCF, the pseudo-worst-case forecast from Dr. Balouchi Anaraki's work.

**Limits.** Simulated profiles, one EV assumption, and anomaly detection was weak from the start.

## Phase 1: data engine and SimBench loader (11 and 14 Dec)

**Question.** Is the simulated data I build on honest and reproducible?

**What I did.** I built validated datasets with data cards and a pinned environment, then made the `simbench`
package the default source. The SimBench 2024 and 2034 grids already contain home chargers and heat pumps, so I
refuse an external EV fleet on them; a fleet is allowed only on base grids as a labelled sensitivity
(`docs/data_card_simbench.md`).

**Result.**
- Build benchmark: largest fast-solver voltage difference on rural3 9.9e-09 p.u. (`results/networks_benchmark/report.md`).
- Rural 2034 already holds 18 heat pumps and 14 home chargers (`results/flexibility/README.md`), which an added fleet would have counted twice.

**What it changed next.** All studies moved to base grids, and the leaderboard ran on six datasets without
extra EVs.

**Limits.** The benchmark still records the older build source; `APLS` is classed as a charger without a
confirmed definition.

## Phase 2a: forecasting harness with her exact PWCF (11 Dec)

**Question.** On simulated feeder and transformer targets, does gradient boosting give a tighter bound than PWCF
at the same success rate?

**What I did.** One runner with persistence, weekly and slot baselines, quantile and conformal gradient boosting,
and PWCF rebuilt from her thesis, §4.2.1, Eqs. 4.1-4.17 (`results/benchmarks_leaderboard/report.md`). A model beats PWCF only if, shifted to PWCF's
validation success, its test success is at least PWCF's and its margin smaller.

**Result.**
- 15-min transformer loading, winter: PWCF success 0.9922 and no model beats it (`results/benchmarks_leaderboard/report.md`).
- 15-min lower voltage, winter: PWCF success 0.9851, again no model beats it (`results/benchmarks_leaderboard/report.md`).
- In summer the quantile tree beat PWCF on transformer loading at the same horizon (`results/benchmarks_leaderboard/report.md`).

**What it changed next.** PWCF is a strong reference, not a straw man. I needed measured data to say anything
useful.

**Limits.** Simulated 15-min data, while her reported results are on measured 10-min data
(`docs/specs/2026-12-11-phase2a-forecasting-harness.md`†); above one step PWCF is applied beyond its definition.

## Phase 2: WPuQ measured district audit (14 Dec)

**Question.** Can the WPuQ households, heat pumps and transformer be trusted as a measured test bed?

**What I did.** A loader to tidy 15-min Parquet, a consistency check of transformer against metered homes with PV
added back, and an 80 % coverage rule for meters (`docs/data_card_wpuq.md`).

**Result.**
- In 2019 the metered homes left 66.5 % of transformer energy unexplained with PV added back, as expected from the unmetered homes (`docs/data_card_wpuq.md`).
- The 2019 transformer maximum of 261.7 kW is plausible load during a cold spell, not a data error (`docs/data_card_wpuq.md`).

**What it changed next.** WPuQ became the measured target for the phases that followed.

**Limits.** One district; meters below the coverage rule are left out, so homes differ per year.

## Phase 3: forecasting on WPuQ (14-15 Dec)

**Question.** Do upper bounds catch real transformer peaks, and are homes with heat pumps harder to bound?

**What I did.** I ran the harness on WPuQ with peaks defined as the transformer above its validation p99
(`results/district_wpuq/README.md`).
For the heat-pump question I compared each home's total with its household-only load on the same steps.

**Result.**
- The main test window had 4 peak events above 150.6 kW; the point forecast missed all 4 and the q98 tree bound caught all 4 early, with 27 false alarms (`results/district_wpuq/README.md`).
- Heat pumps widened the kW margin by a median 0.8473 kW (p 1.907e-06) (`results/district_wpuq/README.md`).
- Relative to each home's mean load the difference was 0.05463 with p 0.498 (`results/district_wpuq/README.md`).

**What it changed next.** The heat-pump hypothesis was **not supported**: heat pumps make the load bigger, not
harder to bound. I dropped it and focused on the transformer.

**Limits.** Four peaks is a tiny sample; the pre-COVID split is not comparable for peaks.

## Phase 3b and Phase 4: deployment clock and sim-to-real LSTM (15-17 Dec)

**Question.** How much warning time is really available, and does pretraining an LSTM on SimBench help on the
measured transformer?

**What I did.** Phase 3b re-scored alarms with a deployment clock: a reading is usable only after its interval
ends. Phase 4 pretrained a two-layer LSTM on SimBench transformers, then compared frozen, fine-tuned and
from-scratch training at several fitting budgets, three seeds each (`docs/calibration-transfer.md`).

**Result.**
- With the deployment clock the validation p99 was 150.58 kW and only 4 intervals exceeded it; at 60 minutes PWCF warned 3 early and missed 1 (`results/transfer_sim2real/REVIEW.md`).
- With one fitting month, fine-tuning cut q98 loss by 30.3% against training from scratch (`results/transfer_sim2real/REVIEW.md`).
- At that budget PWCF scored 0.7074 against 0.8658 for the fine-tuned network (`results/transfer_sim2real/REVIEW.md`).
- With full history the tuned-minus-scratch difference was -0.0051 [-0.0297, +0.0175], and on the pre-COVID split +0.0916 (`results/transfer_sim2real/REVIEW.md`).

**What it changed next.** The transfer benefit vanishes once local data exists, and PWCF was hard to beat with
little data. That pointed to correcting PWCF rather than replacing it.

**Limits.** One transformer; WPuQ 2020 had already been examined in Phase 3, so this is exploratory
(`docs/calibration-transfer.md`).

## Phase 5: meter monitoring (15-17 Dec)

**Question.** Can I flag meter faults in household data?

**What I did.** A replay on the measured meters and a paired injection test: every injected fault has a control at
the same time on the original day.

**Result.**
- The full `monitor` detector caught 3695 of 6106 injected events, recall 0.605 and precision 0.994 (`results/detection/README.md`).
- Isolation Forest alone reached recall 0.006 on the same events (`results/detection/README.md`).

**What it changed next.** The learned detector on its own was far behind; monitoring stayed a support tool, not a
research claim.

**Limits.** Injected faults are not field faults; real accuracy needs adjudicated events.

## Phase 6: future grids and EV charging (15-17 Dec)

**Question.** What do the SimBench 2024 and 2034 grids do to the transformer, and can charging be moved
(`results/flexibility/README.md`)?

**What I did.** AC power flow over six standard scenarios, device-by-device comparisons, and delayed evening
charging checked by power flow.

**Result.**
- All six scenarios had 0 steps outside the study limits (`results/flexibility/README.md`).
- In rural 2034, delayed charging lowered peak import from 251.8 to 228.7 kW, and every overnight request was met (`results/flexibility/README.md`).
- For a point forecast, the last reading had the lowest error in all six cases (`results/flexibility/README.md`).

**What it changed next.** The simulated side was in good shape. The open question was the forecast on measured
feeders.

**Limits.** Simulated networks and assumed charging availability; a lower peak is not a removed overload.

## Phase 9 and 9b: learned correction to PWCF (15-17 Dec)

**Question.** Can a model that learns a correction to PWCF beat PWCF and a direct model?

**What I did.** A small neural hybrid that predicts the residual from PWCF, tested on 12 Slovenian stations
(STREAM) and on WPuQ (`results/hybrid/README.md`). In 9b I replaced the network with a quantile tree hybrid and
added FeederBW feeder 001 (`results/validation/README.md`).

**Result.**
- Slovenian stations: hybrid loss 0.912 against 1.040 for the tree and 1.314 for calibrated PWCF (`results/hybrid/README.md`).
- Frozen German weights with local calibration scored 1.500 there (`results/hybrid/README.md`).
- On WPuQ the tree hybrid lowered rolling loss by 13.5% against PWCF but raised it by 7.2% against the direct tree (`results/validation/README.md`).

**What it changed next.** Local fitting matters and the tree is the model to beat on German data. I needed more
German feeders, not more architectures.

**Limits.** One Slovenian network, one German district, one FeederBW feeder.

## Phase 9c: how much history does a feeder need? (15-17 Dec)

**Question.** How much local history does the hybrid need before it is useful?

**What I did.** FeederBW feeders 002-021, two 14-day windows, history budgets from 7 to 365 days, hybrid fitted
from 45 days (`results/feeders/README.md`).

**Result.**
- The 90-day hybrid scored 1.6884 against 1.6746 for the full-year tree, a 0.83% disadvantage (`results/feeders/README.md`).
- 90-day hybrid minus 90-day tree: -0.1285 with an interval from -0.4584 to +0.0710, so not supported (`results/feeders/README.md`).
- Removing feeder 016 turned that difference to +0.0206 (`docs/research/final_research_report.md`).
- In feeder 016's July calibration week the 98th percentile was 24.95 kW against 49.55 kW in the test period (`docs/research/final_research_report.md`).

**What it changed next.** The exploratory result rested on one feeder. Before claiming anything I reserved
feeders 022-040, saved the rules, and checked the feeder 016 case in a validation audit
(`docs/research/final_research_report.md`).

**Limits.** Two short windows, many exploratory comparisons, one operator.

## Independent validation on 19 reserved feeders (17 Dec)

**Question.** With the procedure fixed in advance, does the 90-day hybrid have lower loss than the 90-day tree on
feeders that informed nothing before (`results/independent_validation/README.md`)?

**What I did.** FeederBW 022-040, four 14-day windows (April, July, October 2024, January 2025), saved
eligibility rules, matched targets, and a paired feeder bootstrap with 5,000 draws
(`docs/research/final_research_report.md`).

**Result.**
- 68 of 76 periods were eligible, with 90,518 matched targets (`results/independent_validation/README.md`).
- 90-day scaled loss: hybrid 2.2322, tree 2.3429, PWCF 2.6819 (`results/independent_validation/README.md`).
- Paired difference -0.1107 [-0.1789, -0.0403]; the hybrid won on 15 of 19 feeders (`results/independent_validation/README.md`).
- That is 4.73% lower loss, but mean coverage was 97.01% against the 98% target and 84.78% in the worst period (`docs/research/final_research_report.md`).

**What it changed next.** The loss result held. The coverage result is the weakness, and coverage is what a
pseudo-worst-case bound is judged on.

**Limits.** One operator, numerically chosen feeders, four short windows; the full-year tree (2.1913) is not
shown to be worse than the 90-day hybrid (`results/independent_validation/README.md`).

# Part 2 (from 17 Dec 2026)

**Why it started.** Part 1 ended with a modest loss gain and a coverage gap. In her work a pseudo-worst-case
forecast is judged first by its success rate: does the measurement stay under the bound? A bound that misses in
some periods is the first thing her group would ask about.

**Question.** Can recalibration from completed observations bring the 90-day hybrid to the 98 % target coverage
without a material loss increase (`docs/specs/2026-12-17-part2-coverage-design.md`†)?

**Data.** FeederBW feeders 041-120 were downloaded on 17 Dec 2026 and md5-checked; they stay unopened until the
protocol is saved and hashed. Feeders 001-040 are the development set (`docs/specs/2026-12-17-part2-coverage-design.md`†).

**Plan.** Same fitted hybrid, same four windows and
eligibility rules; only the calibration changes. Candidates: the current fixed 7-day offset (control), a fixed
28-day offset, a rolling quantile of recent completed residuals, adaptive conformal inference, and a per
time-of-day offset. Only residuals already observed at the forecast origin may update a method. Scores: mean and
worst coverage, share of periods below 97 %, scaled loss and the PWCF success rate, with the same paired feeder
bootstrap. The decision rule is saved before the run, and a failure is reported as one
(`docs/specs/2026-12-17-part2-coverage-design.md`†).

**What changed before the run.** On 2026-12-17, after the development run on feeders 001-040 and before any
confirmation file was read, an amendment (§12) narrowed the plan. The fixed 28-day offset was not run. For an upper
bound the PWCF success rate is the same quantity as coverage, so it is not reported separately. One primary
challenger was chosen, aci(γ = 0.002, N = 1344) against the fixed 7-day offset, and the bootstrap resamples the 62
substations instead of feeders, because feeders share substations (`docs/specs/2026-12-17-coverage-study.md`).

**Results (2026-12-17).** The single confirmation run on feeders 041-120, commit 7f75160, supports ACI under the saved
rule. Mean coverage was 98.056 % with a 95 % substation-bootstrap interval of [98.028 %, 98.085 %], against 97.53 %
for the fixed 7-day offset; scaled loss was 1.26 % lower. Periods below 97 % fell from 78 of 299 to 0, and the worst
feeder-season rose from 86.57 % to 97.31 %, for a bound on average 0.71 kW higher (`results/coverage_study/README.md`).
Both pre-specified sensitivities, feeder resampling and leaving out the 15 feeders that share a substation with the
development set, are also supported (`results/coverage_study/README.md`). The protocol was frozen three times before
the run, each time before any confirmation data were opened, and that is disclosed in the study README. Passing the
rule means the target was met on these feeders, not that true coverage is proven at or above it; ACI steers coverage
towards the target, which is also why the interval is narrow.

## Sources

The committed result folders are under `results/`. The validation audit of feeder 016 lives in a local folder
that is not in the repository; its numbers here come from the committed final report
(`docs/research/final_research_report.md`).
