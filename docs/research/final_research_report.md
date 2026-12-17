# GridSense research report

Mohamed Khaled

Electrical Engineering and Information Technology

17 December 2026

## Overview

I built GridSense to investigate forecasting and monitoring for low-voltage electricity networks. The project includes measured-data preparation, statistical and machine-learning forecasts, meter monitoring, simulated charging studies, a dashboard and a Power BI report. This report centres on the independent German feeder study because it provides the clearest evidence for the current forecasting claim.

With 90 days of local history, a hybrid of PWCF and a tree achieved scaled loss 2.2322 against 2.3429 for a direct tree on 19 additional FeederBW feeders. This is a 4.73% reduction in average loss. The paired feeder interval supported that average improvement under the saved decision rule. Average coverage was 97.01% against a 98% target and fell to 84.78% in the weakest period. I therefore treat the method as a research candidate with a clear coverage problem.

## 1. Research question and contribution

A newly monitored feeder has limited local history. I wanted to know whether a statistical forecast can provide useful structure for a tree model when estimating high demand. My primary comparison asks whether the hybrid has lower upper-forecast loss than a direct tree when both use 90 days of that feeder's readings.

PWCF and its combination with neural networks are established research directions [2,3]. I do not claim that combining statistical forecasts and machine learning is a new idea. My contribution is a documented implementation and a fixed comparison using additional German feeder measurements, including exclusions, paired uncertainty estimates and local failures.

I also investigate how much local history affects the results. The 90-day versus 365-day comparison is secondary. I did not set an equivalence margin or establish a minimum necessary history, so a close average result cannot prove either claim.

## How the experiments connect

I developed several model families across the project. The final independent study is one part of that work. I did not fit one 365-day model once and reuse the same weights throughout every later experiment.

First, I compared statistical baselines and gradient boosting in the forecasting harness. The measured WPuQ work then led to an LSTM experiment. I pretrained that neural network on simulated profiles and compared frozen weights, local fine-tuning and training from scratch on measured data. In that experiment, transferring and adapting trained weights was the research question.

I later implemented an additive neural hybrid. A small feedforward network learned a correction to PWCF. It was compared with direct neural forecasts and trees on WPuQ and a separate exploratory Slovenian station dataset. Locally fitted neural hybrids performed well on the Slovenian stations, while transferring frozen German weights was less successful. The German comparisons motivated a closer look at trees. These are separate datasets and protocols, so their score levels cannot be read as a single progression of accuracy.

The subsequent German hybrid uses PWCF with histogram gradient boosting. The tree learns the residual from PWCF and also receives the PWCF estimate as an input. I first checked it on WPuQ and feeder 001, then explored 20 feeders at history budgets of 7, 14, 30, 45, 90, 180 and 365 days. Hybrid fitting began at 45 days because PWCF context and calibration consume part of the budget. The independent study retained the 90- and 365-day cases and evaluated the fixed procedure on 19 additional feeders across four seasons.

For each seasonal feeder test, fitting uses only the history before that test window. The fitted weights and calibration are then fixed for the following 14 days. Newly completed observations update the lag inputs and PWCF during that window. A different feeder, season or history budget gets a separate local fit. The independent experiment therefore tests a fixed fitting procedure at additional sites. It does not show that one set of trained weights generalizes everywhere.

The independent benchmark archives per-target forecasts, scores, settings and input identities. It does not export a single universal trained tree for deployment. Earlier neural checkpoints remain part of the separate transfer-learning and neural-model experiments.

## 2. Data and their roles

FeederBW provides measured German feeder demand [1]. I used feeders 002-021 for the earlier exploratory comparison. Feeder 001 had already been used during initial work. Before fitting the independent study, I reserved feeders 022-040 and saved the comparison rules. The independent set therefore contains 19 additional feeders from the same operator. IDs were selected numerically. They are not a random sample of all German feeders or a national benchmark result.

The source measurements are at one-minute resolution. I averaged a quarter-hour only when all 15 minute readings were finite and timestamps were unique. I rejected duplicate timestamps rather than averaging them silently. I did not fill gaps with zero demand or interpolate across missing readings. Source schemas, feeder IDs and archive integrity were checked, and file hashes identify the inputs.

The broader project uses WPuQ household, heat-pump and transformer measurements for earlier forecasting and monitoring work [4]. SimBench supplies networks and profiles for simulated electrical and charging studies [5]. I report those experiments separately. No FeederBW trace is assumed to represent a particular SimBench network.

| Source | Role in GridSense | Main boundary |
| --- | --- | --- |
| FeederBW | Measured feeder forecasting | One operator in the independent study |
| WPuQ | Earlier measured forecasting and monitoring | Previously explored district and household data |
| SimBench | Network scenarios and power-flow studies | Simulated networks and device assumptions |

## 3. Forecast target and methods

The target is the upper 98th percentile of signed active power. The latest input is a completed quarter-hour measurement. H=4 means an hour between the starts of the input and target intervals, equivalent to 45 minutes after the input interval ends. These forecasts are retrospective replays, with measurements made available according to their historical times.

I use three methods. PWCF supplies a statistical upper estimate based on recent daily patterns and measurements. The direct tree learns the upper quantile from local historical and calendar features. The hybrid learns a quantile correction to PWCF and includes the PWCF estimate as an additional input. The original PWCF literature motivates the baseline [2,3]. Applying it at the longer horizon used here is an extension and should not be described as exact reproduction of the original one-step experiment.

The tree inputs include the latest observed power, short lags, lags aligned with the previous day and week, recent mean and variability, time of day and weekend information at the target. Feature construction uses observations available at the forecast origin. The existing PWCF implementation uses a 28-day context window with its saved gap rule. That context consumes part of the local history budget.

Both tree methods use quantile loss at 0.98, 80 boosting iterations, at most 15 leaves per tree, no early stopping and seed 0. I retained the existing feature construction and package versions recorded in the manifest. No parameter search was performed on the independent results.

For each history budget, I used the final seven pre-evaluation days for calibration. I calculated an additive correction from the 98th percentile of calibration residuals using the higher quantile rule. Fitting and calibration targets crossing their respective boundaries were excluded. Weights and calibration stayed fixed during each test window. Newly completed observations continued to update lag features and PWCF.

## 4. Saved evaluation design

I planned four 14-day UTC windows beginning on 1 April, 1 July and 1 October 2024 and 1 January 2025. Each feeder was assessed with 90 and 365 days of local history. All three methods were evaluated at both budgets. The primary hypothesis concerned only hybrid versus tree at 90 days. Comparisons with PWCF and the full-year tree were secondary.

I required at least 1,000 common test origins, 250 fitting examples and 80 calibration examples for every compared method and budget in a feeder-window period. I constructed matched test targets across all six combinations. If a period failed the saved requirements, it was excluded for the whole comparison and reported. I did not replace excluded periods based on model performance.

All 19 feeders contributed at least one eligible period. Eight of 76 planned periods failed the requirements, leaving 68 periods and 90,518 distinct matched targets. Sixteen feeders contributed all four seasons. Across six method/history combinations, the saved individual forecast archive contains 543,108 rows and the score table contains 408 rows. Repeated predictions for the same target are not additional independent observations.

| Window start | Eligible feeders | Excluded feeders |
| --- | ---: | --- |
| 1 April 2024 | 17 | 034, 038 |
| 1 July 2024 | 16 | 024, 034, 038 |
| 1 October 2024 | 16 | 024, 034, 038 |
| 1 January 2025 | 19 | None |

These rules address comparability, but missingness can still affect representativeness. For example, some sites contribute only winter observations. I therefore average eligible seasons within each feeder before giving feeders equal weight.

## 5. Loss, coverage and uncertainty

Pinball loss measures the quality of a quantile forecast. At quantile 0.98, an underestimate receives weight 0.98 and an overestimate receives weight 0.02. For an equally sized error, underestimation is penalized 49 times as strongly. Overly high forecasts still receive a penalty. A constant very high bound can have excellent coverage and poor loss.

For each feeder-window period, I divide mean pinball loss in kW by mean absolute measured target power and multiply by 100. This produces the scaled loss. It is dimensionless and is not a percentage error. I average period scores within each feeder, then average the feeder means equally.

Coverage is the fraction of target readings at or below the upper forecast. I use the same feeder weighting for mean coverage. Median coverage, worst coverage and the fraction of periods below 97% describe the retained feeder-window periods directly. The 97% threshold is a reporting choice from the saved plan and has no equipment safety meaning. The intended quantile remains 98%.

For the primary comparison, I first average paired hybrid-minus-tree score differences across the eligible seasons of each feeder. I then draw 5,000 bootstrap samples of feeders, retaining the paired seasons within each sampled feeder, using seed 42. A negative difference favours the hybrid. The saved rule calls an average improvement supported when the upper endpoint of the 95% interval is below zero.

This resampling recognises repeated measurements within a feeder. It does not remove all dependence between feeders caused by shared weather or local conditions. The interval describes the comparison under these assumptions and cannot establish generalization across operators.

## 6. Independent results

| History | Method | Scaled loss | Mean coverage | Worst coverage | Periods below 97% |
| --- | --- | ---: | ---: | ---: | ---: |
| 90 days | PWCF | 2.6819 | 96.60% | 77.24% | 23 / 68 |
| 90 days | Tree | 2.3429 | 96.98% | 92.46% | 29 / 68 |
| 90 days | Hybrid | 2.2322 | 97.01% | 84.78% | 21 / 68 |
| 365 days | PWCF | 2.6819 | 96.60% | 77.24% | 23 / 68 |
| 365 days | Tree | 2.1913 | 97.19% | 93.43% | 20 / 68 |
| 365 days | Hybrid | 2.1697 | 97.18% | 83.81% | 19 / 68 |

The 90-day hybrid reduced average loss by 4.73% against the 90-day tree. The paired difference was -0.1107 with a 95% interval of [-0.1789, -0.0403]. This met the saved decision rule. The hybrid had lower season-averaged loss on 15 of 19 feeders.

![Seasonal paired differences and local coverage](seasonal_results.png)

Figure 1. Negative differences in the left panel favour the 90-day hybrid. Error bars show the feeder bootstrap intervals within each season. The right panel shows individual feeder-window coverage values at 90 days. The dashed line marks 98%. Seasonal comparisons are descriptive secondary views of the primary all-season comparison.

| Season | Hybrid-minus-tree difference | 95% interval |
| --- | ---: | --- |
| April | -0.0636 | [-0.1559, 0.0203] |
| July | -0.0134 | [-0.0649, 0.0418] |
| October | -0.2210 | [-0.3417, -0.0979] |
| January | -0.1463 | [-0.3605, 0.0460] |

The mean difference favoured the hybrid in each seasonal view, but three seasonal intervals included zero. October showed the clearest average difference under this resampling procedure. I do not treat four seasonal checks as four independent confirmations.

PWCF alone had the same score at 90 and 365 days because its recent context and calibration were the same at matched test times. A larger nominal history budget does not make PWCF use that whole year. The full-year tree scored 2.1913 against 2.2322 for the 90-day hybrid. Their paired interval included zero, and this secondary result does not establish equivalence.

## 7. Failures and sensitivity

Coverage is the clearest remaining weakness. The 90-day hybrid averaged 97.01% coverage, and 21 of 68 periods were below 97%. On feeder 035 in January it reached only 84.78%, compared with 95.22% for the tree in the same period. Its scaled loss there was 3.0753 against 2.1113 for the tree. The hybrid can fail materially even while improving the overall average.

The weakest 90-day tree period had 92.46% coverage. This minimum occurs across the tree's full set of periods and should not be confused with the tree result on feeder 035. I have not established the physical cause of the feeder 035 failure. Aggregate scores alone cannot identify changes in connected devices, weather, customer behaviour or sensor conditions.

Earlier, feeder 016 had strongly affected the exploratory result. Removing it changed the 90-day average hybrid-minus-tree difference from -0.1285 to +0.0206. I retained that feeder in the main exploratory analysis. Its July calibration-week 98th percentile was 24.95 kW, compared with 49.55 kW in the following test period. Complete bins in those periods support investigating a distribution change, while the physical explanation remains unverified.

After the independent primary analysis, I added descriptive sensitivity checks. Removing any one reserved feeder left the average difference negative, ranging from -0.1289 to -0.0949. Restricting the analysis to the 16 feeders with all four eligible seasons gave -0.1135. These checks reduce concern about one site dominating the average. They were not extra prespecified primary tests.

## 8. Supporting experiments in the wider project

The earlier experiments helped develop the software and research questions. They have different datasets, targets and evaluation periods, so their numbers should not be compared directly with the scaled FeederBW scores.

| Experiment | Recorded finding | Interpretation |
| --- | --- | --- |
| WPuQ transfer learning | Fine-tuning reduced q98 loss by 30.3% against training from scratch with one fitting month | PWCF performed better in that comparison and the full-history effect was uncertain |
| Meter monitoring | 3,695 detections among 6,106 injected events, or 60.5% | Controlled injections do not establish accuracy on real faults |
| Simulated charging | Rural 2034 peak import fell from 251.8 to 228.7 kW under two schedules | Approximately 9.2% reduction under assumed availability and network conditions |
| Standard future-grid cases | All six standard scenarios stayed within the study's electrical limits | Peak reduction is not evidence that an actual overload was removed |

The monitoring workflow supports review of meter flags. It still needs independently adjudicated field events before real-event detection accuracy can be claimed. The charging studies use simulated networks and stated availability assumptions. They do not prove that the FeederBW forecasts have already produced operational benefits on the measured feeders.

## 9. Evidence and reproduction

The repository includes model code, score tables, eligibility records, figures, configuration and verification scripts. Raw meter measurements and individual forecast files remain outside git. The local manifest records the input identities, protocol, implementation and package versions. The public package adapts names and line-ending checks for distribution and records that packaging provenance.

Before fitting the independent study, a development smoke check reproduced six saved score rows on feeder 002. Tests check duplicate timestamps, infinity masking, matched targets, boundary purging and isolation from future feature values. Independent verification recomputed all 408 score rows from the saved predictions and checked the 90,518 target observations against source measurements.

I inspected all three Power BI pages after refresh. Their six method/history groups matched the Python score and coverage summaries, including worst coverage and counts below 97%. The dashboard defaults to the independent study and permits inspection of the weakest case, exclusions and the earlier exploratory comparison. Its averages give equal weight to feeders with unequal seasonal availability.

For inspection without refitting, start with the saved study report, scores.csv, summary.csv, paired.csv and eligibility.csv in results/independent_validation. The original project uses src/gridsense/independent_validation.py and scripts/verify_independent_validation.py. The main dashboard entry point is python -m gridsense.dashboard. Power BI uses the embedded score snapshot and needs Home > Refresh on first open.

A new training reproduction should preserve the reference outputs and use the recorded environment and matching source files. The run command writes scores and forecast files. The already evaluated feeders must not be presented as untouched validation if they later inform tuning.

## 10. Limits and conclusion

The study has one operator, a numerically chosen subset of feeders and four short evaluation windows. Missingness affects which site-seasons remain. Feeder bootstrap intervals do not account for every shared influence. The protocol was saved locally before fitting but was not externally registered. The measured target is signed active power, with no established equipment ratings or network topology for these forecast tests.

I have evidence of a modest average loss benefit from the hybrid under this design. I also have evidence of unacceptable coverage in some periods. I have not established reliable coverage everywhere, national generalization, a minimum required history or readiness for automatic control.

The next focused forecasting question is whether calibration based on recently completed observations can improve local coverage when demand changes. That work should compare loss and coverage together, use only completed outcomes, and reserve fresh evaluation data before choosing the method. Increasing every upper estimate could raise coverage while reducing its practical usefulness.

GridSense demonstrates data preparation, chronological evaluation, machine learning, electrical simulation and reporting of negative results. GridAsset is the next asset-data and GIS project. A later connection to GridForm should define the network baseline, units, timing, forecast target, uncertainty and scenario assumptions before using forecasts in planning.

## References and evidence

[1] Treutlein, M., Bothe, P., Schmidt, M., et al. Real-world energy data of 200 feeders from low-voltage grids with metadata in Germany over two years. Scientific Data 13, 1283 (2026). https://doi.org/10.1038/s41597-026-08152-9. The cited dataset record is https://zenodo.org/records/19550073.

[2] Balouchi, R., Häger, U., and Wellßow, W. H. Pseudo-Worst-Case Forecast with Neural Networks in Low Voltage Grids. IEEE Belgrade PowerTech (2023). https://doi.org/10.1109/PowerTech55446.2023.10202768.

[3] Balouchi Anaraki, R. Enhancing situational awareness in low-voltage grids through digital process twins and data-driven methods. Dissertation, TU Dortmund, 2025. PWCF implementation reference, section 4.2.1. https://eldorado.tu-dortmund.de/items/e795375a-4378-4a8e-90d4-e9a854746a55.

[4] Schlemminger, M., Ohrdes, T., Schneider, E., and Knoop, M. Dataset on electrical single-family house and heat pump load profiles in Germany. Scientific Data 9, 56 (2022). https://doi.org/10.1038/s41597-022-01156-1. WPuQ version 2.0 is archived at https://doi.org/10.5281/zenodo.5642902.

[5] Meinecke, S., et al. SimBench - A Benchmark Dataset of Electric Power Systems to Compare Innovative Solutions Based on Power Flow Analysis. Energies 13, 3290 (2020). https://doi.org/10.3390/en13123290.

[6] GridSense public evidence snapshot, commit 38c7388640da8b17d56651f37d338382e5fba6dc. https://github.com/titoalsadany/gridsense/tree/38c7388640da8b17d56651f37d338382e5fba6dc. Independent study files are under results/independent_validation. The public supporting reports are results/benchmarks_leaderboard/report.md, results/transfer_sim2real/REVIEW.md, results/hybrid/README.md, results/validation/README.md, results/feeders/README.md, results/detection/README.md and results/flexibility/README.md.
