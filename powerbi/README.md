# GridSense | Reading the FeederBW report

I wanted to know how long a newly monitored feeder needs to accumulate measurements before I can estimate unusually high demand. I tested 20 German feeders on the same July and January dates. I counted calibration time and the readings used to construct historical features against each budget.

## Open the project

Keep the PBIP file and both folders together. Open FeederBW.pbip with Microsoft Power BI Desktop. Choose Home → Refresh on first open to populate the model. The report imports a snapshot of 600 score rows through Power Query. Refresh reads this embedded snapshot. It needs no raw files, account or network connection.

1. On History and forecast quality, compare the curves at 90 days. The tree scores 1.8170 and the hybrid 1.6884. Lower loss is better. Check coverage alongside it. An overly high bound can cover almost everything while providing little information.
2. On Feeder comparison, select a single history length such as 90 days. The bar chart averages across selected rows. With multiple durations selected, the chart restricts comparisons to the shared budgets of 45 days or more. Selecting one shorter duration shows only the tree. The table retains individual durations.
3. On Evaluation records, choose feeder 016 and July 2024. The table also shows test counts, mean absolute power and unscaled loss. At 90 days the tree covered 87.84% and the hybrid covered 96.87%. The target was 98%. This case strongly influenced the overall result.

## How I calculated the figures

Each row identifies one feeder, 14-day test window, history budget and method. The same test times repeat across methods. Adding the interval column across rows would count the same observations many times. There were 53,590 distinct feeder intervals. Each forecast has a 45-minute lead after the last quarter-hour reading completes.

I divide each row's 98th percentile pinball loss by its mean absolute test power and multiply by 100. I average these scores equally across selected feeder windows. The score is dimensionless. Coverage is the average fraction of measurements at or below the predicted upper bound. Gap to target subtracts 98% from coverage.

The 90-day hybrid scored 0.83% worse on average than the 365-day tree. This comparison does not establish equivalence. Excluding feeder 016 reverses the hybrid advantage over the 90-day tree. I retained it in the main analysis. These two weeks in each season support further testing across more dates. I cannot infer equipment overload from an upper active-power forecast.

## Source and maintenance

The source is [FeederBW, Netze BW measurements](https://zenodo.org/records/19550073). I used feeders 002–021. I kept feeder 001 out because I had already used it for initial validation. The project includes derived scores only.

In the GridSense repository see results/feeders/README.md for the experimental protocol and results/feeders/scores.csv for individual records. The dashboard reads that CSV when Research opens. Power BI uses the copy embedded by scripts/build_powerbi.py.

To update the snapshot, close Power BI, preserve any custom visual edits separately, and run these commands from the GridSense root in the project environment. The generator rewrites the report definitions and model. Reopen the project and refresh.

    python scripts/verify_feeders.py
    python scripts/build_powerbi.py

I checked all 15 combinations of method and history in Desktop's local DAX engine against the Python summary. Both loss and coverage agreed within 1e-9. The report definitions passed the Microsoft JSON schema checks. I reviewed all three pages in Desktop after refreshing the data.
