# GridSense

[![tests](https://github.com/titoalsadany/gridsense/actions/workflows/tests.yml/badge.svg)](https://github.com/titoalsadany/gridsense/actions/workflows/tests.yml)

Mohamed Khaled, Electrical Engineering and Information Technology. Forecasting, meter monitoring and EV-charging studies for low-voltage grids, built on open German data.

**Question.** With 90 days of local history, does a hybrid of a statistical forecast and a tree give a better upper forecast of feeder demand than the tree alone, on feeders I had not used to choose the method?

![Independent seasonal comparison and coverage failures](results/independent_validation/seasonal_validation.png)

- **4.73%** lower average loss than the direct tree, on 19 additional [FeederBW](https://zenodo.org/records/19550073) feeders across four seasons.
- **97.01%** mean coverage against a 98% target.
- **84.78%** coverage in the worst period.

The improvement is real on average, but coverage missed its target. [Part 2](#part-2-coverage-recalibration) took that up: on 80 fresh feeders, online recalibration brought mean coverage to 98.06% without higher loss. Read the [two-page summary](docs/research/research_summary.pdf) or the [full report](docs/research/final_research_report.pdf). The [independent study](results/independent_validation/README.md) holds the tables.

## Research history

The work, in the order I did it (Part 1, then Part 2), is written up in [docs/research/HISTORY.md](docs/research/HISTORY.md).

## Earlier studies

I started with a practical question about shifting EV charging. When I compared simulated loads with metered demand, the forecasting method that worked best depended on the site. That led me to test how much history a new meter needs.

| Study | What I checked |
|---|---|
| [Forecast benchmarks](results/benchmarks_leaderboard/report.md) | How simple forecasts compare on simulated grids |
| [Transfer learning](results/transfer_sim2real/REVIEW.md) | How simulation helps with a short measured history |
| [Meter monitoring](results/detection/README.md) | Which injected faults the detector misses |
| [Flexible charging](results/flexibility/README.md) | Whether charging schedules meet deadlines and network limits |
| [Neural corrections](results/hybrid/README.md) | How local fitting changes the upper forecast |
| [German field measurements](results/validation/README.md) | Active and apparent power at two locations |
| [Feeder comparison](results/feeders/README.md) | Why feeder 016 changes the interpretation |

In the independent study I average eligible windows within each feeder, then give feeders equal weight. A lower score means a better upper forecast. Coverage measures how often the reading stays under that forecast. Neither measure shows that a cable or transformer exceeded its rating.

| Question | Result | Interpretation |
|---|---|---|
| Does the hybrid help on additional feeders? | 4.73% lower mean loss than the tree at 90 days. | The primary paired interval supports an average improvement on these feeders. Coverage averaged 97.01%, with a worst period of 84.78%. |
| Can charging reduce the simulated peak? | Rural 2034 fell from 251.8 to 228.7 kW. | Two schedules achieved a 9.2% reduction. The upper forecast shifted 43.1% less energy than a fixed evening delay. |
| Did the trained model beat a simple baseline? | The last reading had the lowest mean absolute error in all six standard cases. | Compare point accuracy separately from the value of an upper estimate for scheduling. |
| Can simulation help with little measured history? | Fine-tuning reduced 98th-percentile forecast loss by 30.3% against training from scratch with one fitting month. | A statistical benchmark scored better. The effect with full history was uncertain. |
| How well did meter monitoring work? | The detector flagged 3,695 of 6,106 injected events. | The 60.5% detection rate describes controlled tests. Real events need independent labels. |

The network scenarios share a 2016 simulation calendar. The 2024 and 2034 labels describe device and network assumptions. The WPuQ evaluation is retrospective.

To see the charging results without installing anything, open [the offline scenario explorer](results/flexibility/explore.html) in a browser. It contains study results and simulated excerpts only. The [Power BI guide](powerbi/README.md) covers the dashboard snapshot, and the [German transformer validation](results/validation/README.md) covers the field data.

![Simulated transformer loading by scenario](results/flexibility/scenarios.png)

## Part 2: coverage recalibration

The independent validation left coverage below the 98% target. Part 2 kept the 90-day hybrid unchanged and only recalibrated its offset online from residuals already observed, with adaptive conformal inference (ACI) tuned on feeders 001-040 and a decision rule frozen before 80 fresh FeederBW feeders (041-120) were read. On those feeders ACI reached 98.056% mean coverage (95% substation-bootstrap interval 98.028-98.085%) against 97.53% for the fixed offset, with 1.26% lower loss, and lifted the worst feeder-season from 86.57% to 97.31%. Passing the rule means the target was met here, not that true coverage is proven. See [the coverage study report](results/coverage_study/README.md) for the design, the three protocol freezes and the limits.

## Run locally

Use Python 3.12 and a fresh virtual environment. From the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
$p = ".venv/Scripts/python.exe"
& $p -m pip install -e ".[dev,deep]"
& $p -m pytest -q
& $p -m gridsense data list
```

The deep extra installs PyTorch. My Windows environment used the versions in [requirements-lock.txt](requirements-lock.txt), including a CUDA build, so pick a PyTorch build that fits your machine. Optional Anschlussplaner integration tests skip without that separate source. For the full dashboard, follow [the dashboard guide](docs/dashboard.md) and select Research.

## Reproduce the research

Keep data in a local directory outside the repository and OneDrive. The default is `~/gridsense-data`; set `GRIDSENSE_DATA` to change it. The public package leaves out meter files, checkpoints and private reviews, so reproduction needs the source datasets and training time.

1. Run `python -m gridsense data build --default` for the six SimBench grids.
2. Obtain the [WPuQ v2.0 data](https://doi.org/10.5281/zenodo.5642902). Under `raw/wpuq` in the data root, place datapackage.json and the three pairs of YYYY_data_15min.hdf5 and YYYY_weather.hdf5 for 2018 through 2020. Keep raw inputs read-only. Run `python -m gridsense wpuq build`.
3. Follow [forecast training](docs/calibration-transfer.md), [monitoring](docs/detection.md) and [future grid simulation](docs/flexibility.md) in order. Use a separate working copy to keep a reference run.

## Code map

- `src/gridsense/wpuq.py` and `datasets.py` build and validate time series.
- `src/gridsense/suite/` holds forecasting, calibration and scoring.
- `monitoring.py` and `detection.py` detect anomalies and manage review decisions.
- `future_grid.py`, `powerflow.py` and `flexibility.py` evaluate grid conditions and scheduling.
- `scripts/verify_*.py` check stored results independently.

## Sources and scope

Feeder data: Treutlein et al., FeederBW, Scientific Data 13, 1283 (2026), [doi:10.1038/s41597-026-08152-9](https://doi.org/10.1038/s41597-026-08152-9), data v1.1 [doi:10.5281/zenodo.19550073](https://doi.org/10.5281/zenodo.19550073). Household and heat-pump data: Schlemminger et al., Scientific Data 9, 56 (2022), [WPuQ v2.0](https://doi.org/10.5281/zenodo.5642902), CC BY 4.0. [SimBench](https://simbench.de/en/) supplies simulated grids and profiles, and [pandapower](https://www.pandapower.org/) the reference power flow. PWCF is from R. Balouchi, U. Häger and W. H. Wellßow. The bundled fonts keep their [licenses](src/gridsense/web/font-licenses.txt).

The code is MIT-licensed ([LICENSE](LICENSE)); cite it with [CITATION.cff](CITATION.cff). This research prototype issues no commands to physical equipment.
