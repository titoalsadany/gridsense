# GridSense

Mohamed Khaled · Electrical Engineering and Information Technology

How much local history do I need to forecast high demand on a low-voltage feeder? Can flexible charging reduce the evening peak in a simulated grid?

I compared forecasts on 20 German feeders, then tested the fixed methods on 19 additional [FeederBW](https://zenodo.org/records/19550073) feeders across four seasons. With 90 days of local history, the hybrid had 4.73% lower average loss than the tree in the independent study. Coverage remained below the 98% target on average and fell to 84.78% in the worst period. I report those failures alongside the improvement.

Read the [two-page research summary](docs/research/research_summary.pdf) and [full research report](docs/research/final_research_report.pdf). The report explains how the earlier model experiments connect to the independent feeder study.

[Open the Power BI guide](powerbi/README.md) · [Independent study and limits](results/independent_validation/README.md) · [German transformer validation](results/validation/README.md)

![Independent seasonal comparison and coverage failures](results/independent_validation/seasonal_validation.png)

The Power BI project works with the included score snapshot. For the full dashboard, follow the local setup below and select Research. The Monitor tab uses earlier replay models. The feeder comparison is retrospective.

GridSense pairs **measured district demand** with **simulated distribution networks**. It compares forecasting methods, flags meter problems and checks EV charging schedules against balanced AC power flow.

## Reading the results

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

In the independent study I average eligible windows within each feeder, then give feeders equal weight. A lower score means a better upper forecast. Coverage measures how often the reading stays under that forecast. Neither measure establishes whether a cable or transformer exceeded its rating.

## Try it without private data

Download the repository and open [the offline scenario explorer](results/flexibility/explore.html) in a browser. Choose rural or urban, compare the base grid with the future scenarios, and inspect the charging schedules. The file contains study results and simulated excerpts. No Python installation or connection to a utility is required.



![Simulated transformer loading by scenario](results/flexibility/scenarios.png)

## Findings

| Question | Result | Interpretation |
|---|---|---|
| Does the hybrid help on additional feeders? | 4.73% lower mean loss than the tree at 90 days. | The primary paired interval supports an average improvement on these feeders. Coverage averaged 97.01%, with a worst period of 84.78%. |
| Can charging reduce the simulated peak? | Rural 2034 fell from 251.8 to 228.7 kW. | Two schedules achieved a 9.2% reduction. The upper forecast shifted 43.1% less energy than a fixed evening delay. |
| Did the trained model beat a simple baseline? | The last reading had the lowest mean absolute error in all six standard cases. | Compare point accuracy separately from the value of an upper estimate for scheduling. |
| Can simulation help with little measured history? | Fine-tuning reduced 98th-percentile forecast loss by 30.3% against training from scratch with one fitting month. | A statistical benchmark scored better. The effect with full history was uncertain. |
| How well did meter monitoring work? | The detector flagged 3,695 of 6,106 injected events. | The 60.5% detection rate describes controlled tests. Real events require independent labels. |

The network scenarios share a 2016 simulation calendar. The 2024 and 2034 labels describe device and network assumptions. The WPuQ evaluation is retrospective. A statistical peak alone cannot establish electrical overload.

## Run locally

Use Python 3.12 and a fresh virtual environment. From the repository root in PowerShell, run

```powershell
py -3.12 -m venv .venv
$p = ".venv/Scripts/python.exe"
& $p -m pip install -e ".[dev,deep]"
& $p -m pytest -q
& $p -m gridsense data list
```

The deep extra installs PyTorch. The Windows research environment used the versions in [requirements-lock.txt](requirements-lock.txt), including a hardware-specific CUDA build. Use a compatible PyTorch build for your machine. The package installation above is the portable starting point. Optional GRIDFORM tests skip without that separate source.

## Reproduce the research

Keep data in a local directory outside the repository and OneDrive. The default is `~/gridsense-data`. Set `GRIDSENSE_DATA` to change it. The public source package omits meter files, checkpoints and private reviews. Reproduction requires the source datasets and training time.

1. Run `python -m gridsense data build --default` in the activated environment for the six SimBench grids.
2. Obtain the [WPuQ v2.0 data](https://doi.org/10.5281/zenodo.5642902). Under `raw/wpuq` in the data root, place datapackage.json and the three pairs of YYYY_data_15min.hdf5 and YYYY_weather.hdf5 for 2018 through 2020. Keep raw inputs read-only. Run `python -m gridsense wpuq build`.
3. Follow [forecast training](docs/calibration-transfer.md), [monitoring](docs/detection.md) and [future grid simulation](docs/flexibility.md) in order. These commands regenerate results. Use a separate working copy to preserve a reference run.
4. Launch [the full local dashboard](docs/dashboard.md) after those stages. The offline explorer above works immediately.

## Code map

- `src/gridsense/wpuq.py` and `datasets.py` build and validate time series.
- `src/gridsense/suite/` contains forecasting, calibration and scoring.
- `monitoring.py` and `detection.py` detect anomalies and manage review decisions.
- `future_grid.py`, `powerflow.py` and `flexibility.py` evaluate grid conditions and scheduling.
- `scripts/verify_*.py` independently check stored results. [Study reports](results/flexibility/README.md) include model comparisons and stress cases.

## Sources and scope

Schlemminger et al., Scientific Data 9, 56 (2022), [WPuQ v2.0](https://doi.org/10.5281/zenodo.5642902), CC BY 4.0. GridSense aligns measurements, selects cohorts and produces aggregate statistics. [SimBench](https://simbench.de/en/) supplies simulated grids and profiles. [pandapower](https://www.pandapower.org/) provides reference power-flow calculations. The bundled fonts retain their [licenses](src/gridsense/web/font-licenses.txt).

This research prototype issues no commands to physical equipment. No software license has been selected for the project code.
