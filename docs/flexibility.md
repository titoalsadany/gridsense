# Future grids and charging flexibility

## Question

How does a forecaster trained on one measured transformer respond to other grids, and can moving home EV charging reduce peak demand without breaking deadlines or creating new electrical violations?

This is a retrospective, balanced AC simulation. The study uses no external charging fleet. The original measurements, Anschlussplaner and transfer checkpoints remain unchanged. The six [SimBench](https://simbench.de/en/) networks in the existing data engine use the same 2016 quarter-hour profile year. The 2024 and 2034 labels identify SimBench scenarios. These results cannot predict the condition of a specific utility grid in those years.

## Reproduce from the repository root

Use the locked environment with torch, the six existing SimBench datasets, the WPuQ build, detection metrics and all three WPuQ-only transfer full-history checkpoints. The commands regenerate flexibility artifacts. For the optional Anschlussplaner integration tests, configure GRIDFORM_DATA as in the repository setup. Leave GRIDSENSE_SOURCE at its independent SimBench default.

```powershell
$env:PYTHONPATH = "src"
$env:OMP_NUM_THREADS = "2"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$p = ".venv/Scripts/python.exe"
& $p -m gridsense.future_forecast
& $p -m gridsense.future_grid
& $p -m gridsense.flexibility
& $p scripts/flexibility_monitor.py
& $p scripts/verify_flexibility.py
& $p scripts/flexibility_report.py
& $p -m pytest -q
```

Open [the report](../results/flexibility/README.md) or the offline file `results/flexibility/explore.html`. The six forecast traces, AC traces and transferred weights are under `GRIDSENSE_DATA/models/flexibility`. The explorer contains aggregate results and simulated peak-day excerpts. No real household traces are embedded.

## Methods and decisions

### Forecasting and anomaly monitoring

- Each WPuQ-only LSTM trained in transfer on the full main fitting window is applied to every transformer. No SimBench-pretrained weights enter this comparison. Both frozen and adapted networks use the target grid's first 28 days for scaling by mean absolute power. Frozen refers to unchanged weights. Predictions are the mean of three seed outputs. Fitting uses five fixed epochs, 24 sampled batches of 128 per epoch and a learning rate of 0.0005. All fitting labels end within the first 28 days.
- Compare the latest available reading, the same quarter last week, frozen weights, frozen weights with an additive upper-quantile correction and updated weights. The correction and baseline bounds use first-month residuals. The same 32,444 target slots per grid start after 28 days plus four slots. Issue follows completion of the origin interval, leaving 45 minutes until the target starts. No new data from the future enter the rolling history. Prior studies already inspected these grids, so conclusions are exploratory.
- Warnings are triggered when the upper estimate exceeds the first four weeks’ 95th percentile of simulated active power. Every predicted interval is compared with the realized AC trajectory, including voltage, line and transformer current loading. A high statistical value alone is not an overload. The standard six cases contain no physical violations, so physical-violation recall is undefined.
- The detection household detector is refitted from its original measured training partition. Its validation limits must match the saved detection limits exactly. Twelve residential H0 load profiles per grid are matched by original bus and profile across the three scenarios. The first 28 days provide history. The same deterministic synthetic patterns and matched times are replayed across versions, using seeds 60–62. Unchanged injections are excluded. This checks household-channel behavior. Separate charger and heat-pump loads, repeated profiles and a shared simulation year limit what the comparison shows about future anomalies.

### Adoption and electrical verification

- Start on each 2024 grid. Match existing devices by original bus name and profile, preserving multiplicity. A rating change alone is not a new device. Add only the extra 2034 devices at their original buses. Keep existing loads, ratings, solar generation and topology fixed. Heat pumps and chargers are separately shuffled with seeds 0, 1 and 2. At 0–100% in 10% steps, round each group count to the nearest integer, with ties rounded up. Repeated subsets share their AC solve. Also test heat pumps alone and charging alone. The 100% step differs from the full 2034 network.
- The HLS category is treated as controllable home charging. APLS remains a fixed load and is counted in the charging adoption group as a modeling assumption. SimBench home batteries are excluded by the current bridge. Flexible home chargers have zero reactive power in these profiles. All other reactive loads and solar output are held fixed within the charging comparisons.
- Check voltage below 0.90 or above 1.10 per unit, transformer current loading above 100% and line loading above 100%. These are study screens, not a safety certification. A step with several violations counts once. Apparent power is computed from transformer active and reactive power. Loading uses the larger current ratio across the two winding sides. Energy losses integrate transformer import minus net demand.
- Every run covers 35,136 quarter-hours. The fast solver must converge throughout. Recheck maximum transformer current, maximum line current, voltage extrema and minimum active import with pandapower Newton–Raphson, deduplicating repeated snapshots. The maximum differences must stay under 0.000001 pu and 0.001 percentage points. The verification script checks all six original AC traces against the stored grid data to packing precision, re-evaluates forecast errors and warning overlaps, and checks schedule constraints and power balance. It reuses the scheduling code to reconstruct each car's dispatch, then checks the results separately.

### Charging flexibility

- Assume a submitted charging plan and continuous availability from 18:00 to 07:00 for each complete night after the initial four weeks. A profile represents one controllable charging point, with its own rating and deadline. Actual plug times and battery states are unavailable. Daytime demand and incomplete boundary nights stay fixed. Only positive charging can move. Tiny negative source residuals stay fixed at their original times.
- Each quarter, the controller can postpone already released energy. It cannot charge ahead of the submitted plan. When the trigger clears, it adds deferred energy gradually, respecting charger capacity and enforcing a minimum rate if the remaining time is tight. No terminal shortfall is allowed. The schedule is a replay against the original unmodified demand history. It is not a live feedback controller.
- The evening policy delays during 18:00–22:00. Other policies use the latest reading, the adapted neural median, or its upper estimate compared with the 28-day p95 threshold. The upper policy was added after the initial median policy triggered no meaningful shifts. Its advantage needs confirmation on independent scenarios. The telemetry experiment removes four hours of readings every 28 days beginning at 16:00. The detection gap, flat and zero rules block new upper-forecast deferrals while a seven-day context is invalid. Existing obligations remain in force.
- The separate ×2 stress sensitivity doubles active and reactive consumption of all non-charger loads in the two 2034 networks. It leaves charging, PV and ratings unchanged. Compare unchanged, fixed evening and last-reading control. If constraints persist, study targeted feeder reinforcement, transformer capacity and other flexible loads separately. The test supplies no basis for a real equipment purchase.
