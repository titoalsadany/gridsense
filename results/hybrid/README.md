# Historical bounds and neural corrections
## Can a neural network improve a transparent upper forecast?

**Yes on the 12 Slovenian stations in this test.** Local training mattered. The strongest German result came from gradient boosted trees. Keep the existing dashboard model until another site and season confirm the choice.

The three terms of each hybrid forecast are available separately in the external station parquet. Add the historical upper bound (pwcf_raw), the learned adjustment (neural_delta) and the calibration offset (models.hybrid.bias in forecast.json). A negative adjustment lowers the bound. The split shows the size of the change. It cannot explain every internal neural weight or establish why demand changed.

![Station and district comparisons](comparison.png)

## What changed from the research

I read the forecasting and detection sections of [R. Balouchi Anaraki's TU Dortmund dissertation](https://eldorado.tu-dortmund.de/items/e795375a-4378-4a8e-90d4-e9a854746a55) and its [case studies](https://eldorado.tu-dortmund.de/server/api/core/bitstreams/ce0fcbf4-0eec-498d-a31f-e72df026125d/content#page=90). The 2023 [PowerTech paper](https://doi.org/10.1109/PowerTech55446.2023.10202768) establishes prior work on this combination. The [2024 anomaly paper](https://doi.org/10.1109/ISGTEUROPE62998.2024.10863001) covers LV net power. Detailed method comparisons below use the dissertation. The paper references are bibliographic leads. No claim of novelty or exact replication follows.

| Source location | Research method | GridSense implementation and limit |
|---|---|---|
| §4.2.1, equations 4.1–4.17 and §5.2 forecasting case | Historical upper and lower boundaries using recent measurements, with 28 days of history in the case study | The existing suite/pwcf.py implements the basic rule. I extend it to an upper active-power target four intervals ahead, with at least 14 valid days per slot. |
| §§4.2.2–4.2.3, Fig. 4.8 | Studies different input and target representations including deviations. The hybrid refines bounds using node information and deviation-dependent adjustments. | I fit an additive neural correction directly against upper quantile loss for one aggregate series. Inputs include the bound. No claim of reproducing the voltage adjustment equations. |
| Chapter 5, Fig. 5.2 and preceding discussion | Voltage and current extremes depend on grid state, including upstream tap changes. | A power forecast cannot identify the worst bus. Four extra SimBench grids received annual balanced AC checks and selected pandapower cross-checks. The Slovenian ratings check is a separate apparent-power sensitivity. |
| §§4.3.6 and 5.2.2, Figs. 5.13–5.14 | LSTM reconstruction on a rural station using 2017–20 history and a changed 2021 scenario. | I trained on 50,000 sampled WPuQ household windows of eight slots, six epochs, one seed. I score the last reconstruction error. These tasks have different aggregation, training budgets and labels. |
| Chapter 5, Fig. 5.1 | A digital process twin covers operator activities as well as measurements. | An inspectable forecast and rating join could support review. No automatic network action or Anschlussplaner integration was added. |

I did not obtain the dissertation's underlying utility station records or trained weights. The [WPuQ study](https://doi.org/10.5281/zenodo.5642902), public Slovenian data and simulated grids provide distinct experiments. I used the local PowerLit index as a discovery aid and checked the institutional source directly. This was a targeted search, not an exhaustive systematic review.

## Benchmark design

The main comparison predicted the 98th percentile of active power. Pinball loss charges 0.98 times each unit of underprediction and 0.02 times each unit of overprediction. Lower is better. Coverage is the share of readings at or below the upper estimate. Crossing a statistical threshold does not prove overload.

- At interval start t, the latest reading becomes available at t + 15 min under the GridSense convention. Target start is t + 60 min. This allows 45 minutes before communication delay. External timestamp conventions require confirmation for field use.
- Direct and residual models use 32 and 16 hidden units, 12 epochs, three seeds, averaged predictions. Predictors use the current and lagged power, same target slot yesterday and last week, two-hour statistics and calendar terms. The hybrid also observes PWCF and predicts the residual from that bound. The comparator tree fits the same quantile. All fixed calibrated models use a site-specific upper residual quantile from validation. The raw PWCF row retains the original bound.
- The [German WPuQ district](https://doi.org/10.5281/zenodo.5642902) uses May 2018–December 2019 fitting, January–March 2020 calibration and April–December 2020 evaluation. Earlier work examined this period. I checked archived full-history transfer forecasts on identical origins and actual measurements. The earlier LSTM used its own training and calibration protocol.
- [Golja, STREAM 2025, CC BY 4.0](https://doi.org/10.5281/zenodo.20927130) supplies 12 stations in one Slovenian network. Fit January–June, calibrate July–September, score available October–December. Of 35,040 expected timestamps, 34,932 were present. I restored the time grid and left gaps missing. Each station contributed 8,720 of 8,828 possible test origins. Forecast weights trained locally see that station's earlier history. Transfer rows freeze German weights and use local scaling and calibration. This tests transfer with local context. No retraining occurs during testing.
- Sites contribute equally after dividing loss by mean absolute training power and multiplying by 100. This score measures normalized loss and is distinct from percentage error. Rolling updates and architectural controls were exploratory follow-ups after the initial results. A separate GPU screen used one seed, eight epochs, a 96-step input buffer and a missingness channel. The dilated convolution uses the last 63 slots. The patch attention model uses twelve eight-slot patches. Their different inputs and budgets limit architectural claims.
- The follow-up rolling policy starts from the calibrated upper forecast, waits for 672 mature residuals, then uses a trailing 28-day residual quantile. Only outcomes observable at issue are admitted. A future-value mutation check verified this timing. This is empirical adaptation without a formal coverage guarantee under distribution shift.

## Measured results

| STREAM model | Mean normalized loss | Coverage |
|---|---:|---:|
| Historical PWCF without calibration | 1.444 | 99.52% |
| Calibrated PWCF | 1.314 | 97.91% |
| Last reading with upper correction | 1.515 | 97.72% |
| Direct neural | 1.012 | 96.76% |
| Average of direct and PWCF, calibrated | 1.037 | 97.43% |
| Tree | 1.040 | 95.89% |
| Hybrid with fixed calibration | **0.912** | 97.02% |
| Frozen German hybrid with local calibration | 1.500 | 98.40% |
| PWCF supplied only as an input | 1.017 | 96.63% |
| PWCF supplied only as an offset | 1.053 | 97.16% |
| Hybrid with rolling correction | **0.902** | 97.84% |
| Tree with rolling correction | 0.977 | 97.64% |

The fixed hybrid reduced mean scaled loss by 30.61% against calibrated PWCF and 9.86% against the matched direct neural model. Both comparisons favored it at all 12 stations. Paired 95% resampling intervals for hybrid minus comparator were [−0.436, −0.373] and [−0.133, −0.072] in normalized loss units. The verification script resamples shared circular seven-day blocks across all stations 2,000 times. These intervals describe variation within this season and network. Stations share weather and calendar effects. This experiment was exploratory and had no preregistered independent test of model selection.

The rolling hybrid covered 97.04–98.47% across individual sites. It warned on 16,068 of 16,155 slots above the calibration-period 99th percentile, versus 16,035 fixed. It also produced 18,432 warning slots below or equal to that threshold, versus 17,452 fixed. These are quarter-hours, not separate incidents. The unusually high frequency of test crossings shows that a summer threshold travels poorly into autumn and winter.

GPU screening gave 1.604 for the temporal convolution and 1.159 for patch attention on STREAM. Both trailed the simpler hybrid under this budget. The hybrid also beat the direct net and calibrated PWCF on four new SimBench configurations. These share a synthetic calendar. They add electrical diversity, not four independent real districts.

On WPuQ, calibrated tree loss was 0.532 kW, rolling tree 0.519, prior tuned LSTM 0.584, fixed hybrid 0.694 and rolling hybrid 0.559. Fixed hybrid coverage reached only 93.59%. Rolling hybrid reached 98.00%. Just four measured high intervals limit warning conclusions. Keep the tree and LSTM as serious benchmarks.

## Additional evidence

- The WPuQ detector replay retained the original 6,106 injection assignments and windows. At a nominal 2% validation-day alarm budget, the standalone autoencoder caught 77, one-sided cumulative deviation 513, short residual 33 and the calibrated maximum of those scores 289. The original complete monitor caught 3,695 with additional missing-data rules. These are different detector scopes. The autoencoder caught 8 of 763 spikes versus 2 for the old monitor, too few to recommend deployment. The original-day alarm rates also differ. Keep detection in place.
- [Sørensen et al., Norwegian residential EV charging](https://doi.org/10.5281/zenodo.13896176), Dataset 1, provided 35,377 sessions. I excluded 38 missing unplug times. Of 35,339 complete sessions from 12 locations, 7,663 covered a full 18:00–07:00 window using recorded wall times. Median reported connection was 11.20 hours and energy was 9.03 kWh. This 21.7% share includes daytime sessions. It does not imply the remaining cars cannot shift charging. Replay each actual arrival and departure before generalizing the earlier 9.2% peak reduction.
- [Open Power System Data, household package](https://data.open-power-system-data.org/household_data/2020-04-15/) supplies six German import channels. I differenced cumulative energy and multiplied by four, excluded flagged interpolation endpoints and negative increments, then used chronological 60/20/20 splits per household. Residential 3 contains an implausible 803.94 kWh increment. Residential 5 retained only 3,928 of 24,638 possible test slots. All household scores are diagnostics only. No household enters the transformer ranking.
- [STREAM equipment table](https://doi.org/10.5281/zenodo.20927801) contained 16 IDs. Twelve matched the P and Q tables. TR5, TR7, TR10 and TR13 lacked paired measurements. Assuming kW and kvar, the ratio of apparent power to rated kVA crossed 100% in ten records at TR6. Nine occurred in the test window. The simple active-power hybrid warning caught six with 116 unmatched warning slots there. The CSV headers do not establish P/Q units. Confirm units, direction, rating history and data quality before interpreting the result. It cannot establish thermal overload or validate a reinforcement.

## Research choices and next decision

The next experiment should freeze the rolling hybrid and tree before testing another district through a full seasonal cycle. Set an acceptable warning workload in advance. Evaluate both tails, active and reactive power, voltage and current before using a forecast for a grid action. Require actual charging windows and matched service in flexibility tests.

The [Caltech ACN sessions](https://ev.caltech.edu/dataset.html) and [ElaadNL](https://elaad.nl/en/data/) remain potential transportability checks. Norwegian residential sessions directly address the assumed home charging window. Historical model runs need issue times and availability before the decision. The [Open-Meteo run archive](https://open-meteo.com/en/docs/single-runs-api) did not establish matched historical coverage for these studies. Observed future weather would leak information. Equipment cost optimization requires comparable local installed costs and service terms. A graph model needs mapped network edges and node measurements. The STREAM station table alone cannot supply those inputs.

Additional method sources and their roles:

- [Additive ensemble neural network for probabilistic load forecasting](https://doi.org/10.3390/s21092979), abstract and method overview. Supports testing quantile neural ensembles. my additive correction has a different baseline and objective.
- [Romano, Patterson and Candès, Conformalized Quantile Regression](https://arxiv.org/abs/1905.03222), abstract and split calibration discussion. Motivates separate calibration. my one-sided rolling adjustment has different assumptions.
- [Malhotra et al., LSTM encoder-decoder](https://arxiv.org/abs/1607.00148), abstract. Reconstruction-error baseline for anomaly detection.
- [Bai et al., convolutional sequence models](https://arxiv.org/abs/1803.01271) and [Nie et al., PatchTST](https://arxiv.org/abs/2211.14730), abstracts. Inspired compact controls. No exact paper replication.

## Reproduction

Use the original editable GridSense environment with WPuQ built and the previous transfer full-history predictions present. Under GRIDSENSE_DATA/hybrid store the following original files using the local names. Keep the external predictions and weights out of git. Re-running overwrites hybrid outputs.

| Source file | Local name |
|---|---|
| STREAM control_measurements_P_2025.csv | stream.csv |
| STREAM control_measurements_Q_2025.csv | reactive.csv |
| STREAM transformer_parameters_anon.csv | ratings.csv |
| Norwegian Dataset1_charging_reports.csv | sessions.csv |
| OPSD household_data_15min_singleindex.csv | opsd.csv |

Use Python 3.12 from the repository root with PYTHONPATH set to src. Run in order.

```powershell
python -m gridsense.hybrid
python -m gridsense.hybrid_controls
python -m gridsense.hybrid_anomaly
python -m gridsense.hybrid_sequence
python scripts/verify_hybrid.py
python scripts/hybrid_ratings.py
python scripts/hybrid_plot.py
python -m pytest -q
```

The main test suite passed 325 tests with 108 existing SimBench warnings. Later supplemental scripts ran separately. The checks reconciled scores from saved forecasts and verified the decomposition, forecast clock, historical LSTM alignment and additional GPU predictions. The study is a research comparison.
