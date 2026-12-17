# GridSense dashboard

Double-click GridSense.cmd in the repository root. Keep its window open while you use the dashboard. Open http://127.0.0.1:8731/ in a desktop browser for the side-by-side layout. On narrow screens the warning appears below the chart.

## A two-minute walkthrough

1. Open Monitor. At 16:30 UTC on 8 December 2020, the upper forecast crossed the warning line for 17:15. Choose Reveal measured outcome to see the actual 159.6 kW. The example was chosen after the fact. Use the date and time controls to try another interval.
2. Open Anomalies. Amber squares are flagged home-days. Click one to compare the meter with its previous 28 days. Grey means missing readings. Blind review draws from the full archive and hides detector flags and home IDs. Decisions save immediately under GRIDSENSE_REVIEWER (default local) in the external detection ledger. Reset adds a correction. Export CSV contains the latest choices.
3. Open Scenarios. Compare rural and urban grids. The slider adds devices on the 2024 network. The charging table compares schedules over the same evaluation period. The 2× stress case affects only that table and its summary. Replay standard grid opens Monitor. Check with power flow reveals the stored simulation at the target interval.
4. Open Evidence for the model comparisons, checks and report downloads.

## Interpretation

The measured transformer covers more than the selected homes. Its verified rating is unknown. A high-import warning alone cannot establish overload. The measured warning uses a calibrated gradient boosting upper bound. The simulated warning uses the adapted model. Each point is aligned to the start of its target interval, 45 minutes after the latest complete reading became available. All data are historical or simulated. No live grid or vehicle is controlled.

## Run locally

From the repository in PowerShell, run `.venv\Scripts\python.exe -m gridsense.dashboard --open` with the project installed in editable mode, or use GridSense.cmd. An alternate port can be passed with --port. The server binds to 127.0.0.1 only. Use one instance for reviews on a trusted laptop. Stop a foreground instance with Ctrl+C.

Requires the original results for the calibration, transfer, monitoring and flexibility studies, the external WPuQ parquet, transfer forecast archive, detection days.json, six SimBench datasets and flexibility model outputs under GRIDSENSE_DATA (default ~/gridsense-data). No downloads are made. The demo fonts and licensing text are in src/gridsense/web.

## Research view

Open http://127.0.0.1:8731/#research after starting the dashboard. Select the history budget, feeder and window. The cards and loss bars use the selected budget. The table shows every budget for the selected feeder and dates. Inspect feeder 016 in July to reproduce the sensitivity analysis. Reset filters restores the 90-day comparison. [Report guide and calculation notes](../powerbi/README.md).

## Independent feeder study

Research opens the independent validation by default. Choose a feeder, season and history length. The coverage warning describes the full study, while the cards and bars follow filters. Inspect worst hybrid coverage selects feeder 035 in January. Excluded selections show no eligible results. The study selector also opens the earlier exploratory comparison. Scores average windows within feeders before giving feeders equal weight. The eligibility download lists all planned periods and exclusions.
