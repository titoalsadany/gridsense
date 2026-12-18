# Measured forecasting and transfer study

I used the WPuQ transformer to check whether a model fitted to simulated grids could learn from a short period of measured demand. I had already inspected the 2020 observations during the district study, so I treat that comparison as exploratory.

## Reproduction on Windows

From the repository root with its locked Python environment, the optional torch dependency, and the original derived data already present, run the following in PowerShell. These commands refresh the named study outputs. Archive earlier runs before rerunning if needed.

```powershell
$env:PYTHONPATH = "src"
$env:OMP_NUM_THREADS = "2"
$p = ".venv/Scripts/python.exe"
& $p -m pytest -q
& $p -m gridsense forecast run configs/forecast/calibration.toml
& $p scripts/verify_calibration.py
& $p -m gridsense.suite.transfer
& $p -m gridsense.suite.transfer --full
& $p scripts/verify_transfer.py
& $p scripts/transfer_secondary.py
& $p scripts/transfer_rolling.py
& $p scripts/transfer_review.py
```

Set `GRIDFORM_DATA` only for optional integration tests using the Anschlussplaner data source. The setting keeps its historical name for compatibility. Use the independent SimBench source for transfer. Keep the two base grids rural3-ev00-s0 and urban6-ev00-s0 built. Data, predictions and model weights belong under GRIDSENSE_DATA outside git and OneDrive. The default is the user's gridsense-data directory. No raw-data write is required. The transfer entry point is separate because a global network must be fitted once across horizons. It shares the split, data loaders, PWCF and scoring functions with the earlier runner.

## Deployment clock

The [WPuQ processing implementation](https://github.com/ISFH/WPuQ/blob/master/WPuQ/dataprocessor.py#L251-L261) resamples profiles by mean and records the resulting timestamp. Use left-labelled 15-minute bins as in the local build card. This is a timing convention, not a measured communications delay. A row at t becomes usable at t + 15 min plus extra latency. The target begins at t + h. At the first overlapping warned target s of an event beginning at a, lead = h − 15 − (s − a) − latency, in minutes. Strictly positive lead counts as early. At 0, 5 and 15 minutes extra latency, a +60 min forecast hitting onset has 45, 40 and 30 minutes available.

calibration retains historical index scores for comparison. Use the deployment table for operational interpretation. Each contiguous alert run can claim one overlapping event, in chronological order. A long unbroken warning incurs minutes outside the event. Gaps split runs, with unknown onsets recorded separately. A statistical high-load threshold is not a transformer rating. Validation p95, p98 and p99 differ by split. Never pool their absolute event rates. The oracle weather rows are sensitivities only. Cohorts use paired household and heat-pump coverage over training-year portions only. The quality report counts later missingness. Relative heat-pump losses divide by the positive training mean of the corresponding load.

## Transfer protocol

Primary outcome is raw q98 pinball loss in kW, one training month, 60-minute index horizon, main transformer. Delta = fine-tuned minus scratch. January 2020 selects epochs, February–March calibrates offsets and April–December scores forecasts. The one-month label refers only to the fitting window. The separate 28-day variant has fixed epochs with no WPuQ validation or calibration and begins scoring in January. Rolling checks use 28 days immediately before each April, July and October 2020 start, then score 28 days. Pre-COVID uses its own earlier split. Seasons and exposure differ.

Pretraining uses two base transformer profiles only, with the final four weeks for selection. SimBench follows its native 2016 calendar and uses weekend flags. WPuQ uses Berlin local calendar and Lower Saxony holidays. No future variant is used. Each series is scaled by its allowed history's mean absolute power, floored at 0.01 kW. Skip unusable histories. Inputs span 672 complete intervals. Labels are masked separately at 1, 4 and 96 steps. The six features are scaled active power, daily and weekly sine/cosine, and off-day. Two LSTM layers produce a median and two positive increments for q95 and q98. The optimization budget is a fixed number of minibatch draws per epoch with replacement, not a full traversal. Both target fits receive identical draw streams. Frozen transfer still uses target scaling.

GBMs and ridge use the same fitting budget with calendar and lag features, without weather. PWCF and weekly persistence consume observed history as time advances. All comparisons within each row use common available forecasts. Each extra horizon is scored separately. Read raw q98 for the primary comparison, the median for point errors and the calibrated and coverage-matched rows for upper bounds. The single q98 comparison gives no guarantee of target coverage. No full-distribution CRPS is inferred from three heads. The check script compares every saved prediction file with the reported losses. Bootstrap intervals use non-overlapping calendar blocks of 3, 7 and 14 days with 3,000 draws and seed 42. Data variation and seed spread are reported separately.

## Secondary evidence and limits

Household pretraining uses deduplicated base H0 profiles and a separate global model for measured home totals. Home totals include heat pumps and can include net PV. A simulated residential load is a proxy. The secondary analysis compares scratch versus residential transfer for 1 and 20 months at +60 minutes. It evaluates four rotating origin slots per day, offset by one quarter-hour each day, where a full context and target are available. Every eligible home is counted before later dropout. Household q98 loss is averaged equally over homes with scores. These are sampled secondary outcomes, separate from the transformer results.

The temperature sensitivity fits quantile residual adjustments on identical available February–March origins, using either a constant or temperature at the end of the completed origin interval. It does not retrain the recurrent network or use realized target weather. Grid and weather relationships are observational. No result validates a new real substation, guarantees reliable alarms, or demonstrates physically safe control. The next independent evaluation requires held-out measured sites.
