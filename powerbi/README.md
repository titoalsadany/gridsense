# Reading the independent FeederBW report

I tested the fixed forecasting procedure on 19 additional German feeders across four seasonal windows. I retained 68 of 76 feeder-season periods under the saved data requirements. Sixteen feeders contributed all four seasons. The report uses the verified score snapshot, with no raw measurements included.

## Open the project

Keep FeederBW.pbip and both adjacent folders together. Open the PBIP file in Microsoft Power BI Desktop and choose Home → Refresh on first open. Power Query reads 408 embedded score rows. Refresh requires no account, raw data or network connection. It does not retrain the models. The earlier exploratory scores remain in results/feeders and in the dashboard study selector.

## Read the three pages

1. History and forecast quality compares 90 and 365 days. At 90 days the tree has scaled loss 2.3429 and the hybrid 2.2322. Lower loss is better. The hybrid averages 97.01% coverage against a 98% target. The study-wide warning at the top stays visible when filters change.
2. Feeder comparison uses 90 days for the bar chart unless one history duration is selected. Choose 90 or 365 days explicitly to align the bar chart with the coverage table. The table retains both budgets until filtered and includes the worst feeder-window coverage. Averages across feeders can hide weak periods.
3. Evaluation records shows individual feeder-window results. Select January 2025, feeder 035 and PWCF + tree. The 90-day hybrid has 84.78% coverage and scaled loss 3.0753, compared with tree coverage 95.22% and loss 2.1113 in that same period. Scroll the window slicer if a season is not visible. The table contains both history budgets, with test counts, mean absolute power and unscaled loss.

## What changed in the evidence

The 90-day hybrid has 4.73% lower average loss than the 90-day tree. Its paired difference is -0.1107 with a 95% feeder bootstrap interval of [-0.1789, -0.0403]. It wins on 15 of 19 feeders after averaging their eligible seasons. The primary comparison supports lower average loss under the saved rule. Coverage remains inadequate in several periods, with 21 of 68 below 97%. The 97% threshold is descriptive and has no equipment safety meaning. The full-year tree has lower average loss than the 90-day hybrid. The secondary comparison does not establish equivalence or a minimum history requirement.

## Calculation and filters

Each score row represents a feeder, a 14-day window, a history budget and a method. Scaled loss is 100 times pinball loss divided by mean absolute target power. First average selected windows within each feeder, then give selected feeders equal weight. Coverage uses the same feeder weighting. This matters because some feeders have fewer eligible seasons. Worst coverage is the minimum across selected records. Filtering can change both the values and the set of feeders contributing.

There are 90,518 distinct matched target intervals in the study, repeated across six method/history combinations. Do not sum interval counts across methods or history budgets. The Test intervals measure only displays a sum when one method and one history are selected. Table totals that average unscaled kW values are descriptive and are not the scaled loss calculation.

The warning at the top is a fixed study-wide result for the 90-day hybrid. It does not describe the current filter selection. All comparisons use signed active power and cannot establish transformer or cable overload. A one-hour interval-start difference means 45 minutes after the latest input interval ends. These are retrospective forecasts from one operator across four short seasonal windows.

## Source and verification

The source is [FeederBW from Netze BW](https://zenodo.org/records/19550073). The independent study uses feeders 022–040. IDs 001–021 had informed earlier development. The public package includes derived scores and summaries, not source meter readings or individual forecast files.

Read [the study report](../results/independent_validation/README.md), [eligibility and exclusions](../results/independent_validation/eligibility.csv), and [the paired comparisons](../results/independent_validation/paired.csv). The [earlier study](../results/feeders/README.md) remains available as exploratory evidence.

The embedded score CSV was checked against scores.csv after normalizing line endings. In Desktop, all six loss, coverage, worst-coverage and below-97% measures matched the Python summaries within 1e-9. The default 90-day comparison and the feeder 035 January filter also matched. All three pages were visually inspected after refresh. Automated checks reject overlapping visuals and missing warnings.

To rebuild the snapshot, close Power BI, preserve custom edits separately and run `python scripts/build_powerbi.py` from the repository root. The generator rewrites the model and generated visuals. Reopen and refresh. Rebuilding the report does not run the study. Recomputing the research requires the external data and study environment described in the study report.
