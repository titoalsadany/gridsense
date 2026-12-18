# GridSense engineering audit

16 December 2026

I checked the saved studies against their assumptions before comparing the results. The dashboard replays historical data.

## Rechecked results

I ran the Python suite with the optional Anschlussplaner data source configured. SimBench raised pandas compatibility warnings during conversion. I kept the recorded dependency versions for comparison.

The four verification scripts ran against copies of the result folders. The data quality summary, transfer results and engineering verification JSON matched the originals after parsing. The checks reused existing predictions and schedules. They did not retrain the networks.

| Check | Evidence | What it establishes |
|---|---|---|
| Measured demand | 25 homes, 275 days, 660,000 possible household intervals | The cohort came from the training period. Combined household and heat-pump coverage differs from household-only coverage. |
| Peak warnings | Validation threshold 150.576 kW, four test intervals above it | Too few examples to claim reliable peak recall. The earlier seasonal split gives 5,542 crossings and is unsuitable for a direct peak comparison. |
| Forecast timing | 16:15 interval start, 16:30 issue, 17:15 target on 8 December 2020 UTC | The example has 45 minutes of lead before additional communication delay. The example uses a retrospectively selected peak. |
| Pretraining | One fitting month, 60-minute index horizon, 98th-percentile loss 1.243 versus 0.866 kW | A 30.3% improvement over training from scratch. The statistical PWCF comparator reached 0.707 kW. Full-history evidence was inconclusive. |
| Meter monitoring | 6,875 meter-days, 6,106 paired injections, 72 score rows checked | 3,695 detections, including 3,674 where the control did not trigger. The 22 controls that triggered show why paired analysis matters. |
| Forecast replay | 194,664 forecast times across six simulations | Last-value persistence had the lowest mean absolute error in all six. This metric measures point accuracy. |
| Electrical checks | 77 distinct annual runs and 296 stored pandapower cross-checks | Maximum voltage discrepancy 1.19 × 10⁻⁸ pu or less. Line and transformer discrepancies each stayed below 0.000008 percentage points at sampled times. |
| Energy balance | Maximum absolute overnight discrepancy 8.68 × 10⁻¹⁵ kWh or less | The tested schedules preserved energy within floating-point precision under the assumed overnight availability. |

## Repairs

- Replay now rejects mismatched household and date order before joining meter flags to forecasts. The outcome API returns only the target measurements needed on screen.
- The warning uses a strict threshold comparison and retains numerical precision until display. A missing outcome no longer reads as below threshold.
- Review identity comes from a validated local setting. The original launcher keeps the original reviewer identity for continuity. The distribution defaults to local. Selection highlighting follows the active trace.
- The monitor describes the residual as a net balance including generation and gaps. It cannot isolate unmetered gross load.
- Packaging declares h5py and threadpoolctl directly. The public snapshot includes the linked figures and excludes the private history, labels and model files.

## Remaining limits

The main WPuQ test period had already informed exploratory work. A separate district or untouched time period would give stronger evidence. Human review remains necessary to estimate real fault accuracy. The replay shows archived data and permits retrospective navigation. Blind review hides detector labels visually and is not an access-control boundary.

The standard SimBench cases had zero breaches of the study limits (transformer and line above 100%, bus voltage outside 0.90 to 1.10 pu). A separate artificial doubled rural case reached 123.7% transformer loading. Treat it as a stress test. The balanced model and sampled solver comparisons do not represent every distribution feeder.

For a field trial, first confirm equipment ratings, network topology and actual charging windows. Run in observation mode with a frozen baseline and record missed deadlines, false alerts and peak reductions before considering any control.

## Independent feeder validation

The fixed procedure was evaluated on 19 reserved feeders across four seasonal windows. Eight of 76 periods failed the saved data requirements, leaving 68 periods and 90,518 matched targets. The hybrid improved average loss at 90 days, with a paired feeder interval below zero. Coverage averaged 97.01% and fell to 84.78% in the worst period. The dashboard and Power BI include that limitation. Original per-target checks and the study report are in results/independent_validation. No model was retrained for this presentation update.
