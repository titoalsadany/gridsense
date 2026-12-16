# Household anomaly monitoring

**What the system does.** GridSense replays 15-minute household active power from the measured WPuQ district. It records when a meter goes silent, when its output stops changing and when its demand departs from recent behavior. It creates a review queue and a separate, controlled evaluation using synthetic changes. The screen runs locally and shows complete historical days. It does not connect to a live meter or operate grid equipment.

## Findings

Across 25 homes and 6,875 meter-days from April through December 2020, the monitor flagged 791 days. Of those, 727 included missing data. The remaining 64 had complete readings. Missing data accounted for 69,414 of 660,000 quarter-hours. Seven gaps on seven meters explain all missing readings, and two gaps were still open when the test ended. There were 717 completely empty days.

The incident log groups consecutive flagged intervals across midnight separately for each meter and reason. It records seven missing-data episodes, six flat-reading episodes on five meters and 59 statistical episodes on 13 meters. Reasons may overlap. The first flag time for a flat run comes after the required evidence accumulates. A flat trace alone cannot identify a faulty device. These counts describe workload and data quality.

The controlled experiment detected 3,695 of 6,106 injected events, including 3,674 whose original matched window had no alert. The original monitor caught 3,027. The revised monitor flagged 22 original control windows versus 20 for the original monitor. The median time to detection among detected synthetic events was 60 minutes. This delay includes the first complete reading and excludes communication latency.

| Injected pattern | Original recall | Revised recall | Interpretation |
|---|---:|---:|---|
| Gap | 100% | 100% | A missing sample is directly observable |
| Zero readings | 100% | 100% | The zero rule requires four readings |
| Stuck reading | 99.9% | 99.9% | Repetition is strong evidence for review |
| Solar-like export | 87.2% | 87.2% | Known PV and low generation reduce detectability |
| Load step | 6.4% | 65.0% | Persistent excess helps |
| Gradual drift | 1.6% | 31.2% | Short ramps remain challenging |
| Clock shift | 0.4% | 0.5% | Demand alone rarely identifies a timestamp error |
| Single spike | 1.0% | 0.3% | The revised statistical threshold misses more short peaks |

The original event F1 was 0.661. The exploratory revision reached 0.752. Its 99.4% precision applies only to the 1:1 paired experiment. The real prevalence and precision are unknown. Omitting each household from scoring in turn left the recall gain between 10.75 and 11.08 percentage points. No refitting took place in that check. Drift recall ranged from 2.0% for two-hour ramps to 52.3% for eight-hour ramps.

## Experimental design

- Source is the local WPuQ version 2.0 build, [Schlemminger et al.](https://doi.org/10.5281/zenodo.5642902). Household active power in kW includes net export where applicable. The heat pump is metered separately. Long idle periods on that channel would have another interpretation. Household-only monitoring also avoids masking stuck readings with heat-pump cycles.
- Training spans May 2018 through December 2019. Household and paired heat-pump coverage determine eligibility using training only. Known PV status is frozen from training metadata. Validation spans January–March 2020. Test runs from April through December 2020. All clock slots are UTC. The calendar treatment is sensitive to daylight saving.
- Seasonal deviation uses the median and median absolute deviation of the same slot over the preceding 28 days, requiring 14 observed values. The scaled MAD has a 0.10 kW floor. Forecast residual measures departure from the median of the previous four intervals, with a 0.15 kW scale floor. This is a causal short-term forecast baseline independent of the transfer transformer network.
- Isolation Forest uses 80 trees, 256 samples per tree, seed 51 and 50,000 complete training examples sampled across homes. Inputs include signed and absolute seasonal deviation, change, forecast residual, rolling range and measured power. Normal consumption can be unusual. The unsupervised model sees historical data without certified clean labels.
- Each score uses a threshold at the higher empirical 98th percentile of fully scoreable validation-day maxima. Combined monitoring takes the largest validation percentile rank across available detector families, requiring all its component scores. It calibrates that maximum again. The 2% budget is a validation target for statistical reviews only. Direct telemetry rules can produce additional alerts. Test workload was 1.00 monitored days per 100 fully scoreable days. An alert on an unlabelled day is not automatically false.
- Rules flag a gap, four exact zeros, eight effectively equal nonzero readings, or export below −0.10 kW during 08:00–16:00 UTC where training metadata indicate no PV. Surplus power is a review candidate. The revised monitor also measures the minimum excess above seasonal median over eight consecutive observations. That revision followed inspection of the original results. It remains exploratory and needs prospective evaluation.
- One corruption is assigned per fully scoreable day using a shuffled balanced design. Each replay uses an independent copy with original prior-day context. Synthetic events do not contaminate the next day. Strengths are 0.5, 1.5 or 3 kW where applicable, with 2, 4, 6 or 8 hours for sustained faults. Spikes last a quarter-hour. Solar-like generation follows an eight-hour sine curve. Clock shifts replay a one-hour lag. The comparison uses the identical span on the untouched day. Alerts are counted once per window. Detection concerns the presence of a flag, not correct diagnosis. Original windows may contain actual anomalies. Multiple days on a meter are dependent.
- No autoencoder was trained. The first priority was measuring what simple rules and causal baselines detect under a fixed alert budget. Additional telemetry such as device timestamps, voltage or independent feeder measurements is needed to distinguish some fault mechanisms. The next comparison should freeze this revision and use unseen sites or time periods.

## Reproduce

From the repository root in PowerShell, with the existing environment and derived WPuQ data available, run the following. All outputs except aggregate scores and figures stay under the configured data root. Rerunning the same study refreshes the generated artifacts and preserves the review ledger.

```powershell
$env:PYTHONPATH = "src"
$p = ".venv/Scripts/python.exe"
& $p -m gridsense monitor run
& $p scripts/verify_detection.py
& $p scripts/detection_incidents.py
& $p scripts/detection_sensitivity.py
& $p -m pytest -q
```

The first command prints the local replay path. The default directory is `%USERPROFILE%\gridsense-data\monitoring\detection\<run>\`. The folder holds the offline HTML, daily index, compressed flags and incident log. It contains household-level data. Keep it private. The public summary, metrics, sensitivity and episode counts are under `results/detection`.

## Review a real day

1. Open the generated index.html locally. Choose **Blind review** before examining the monitor to reduce expectation bias. This hides scores, home IDs and alerts. The independently shuffled queue includes 50 flagged and 50 unflagged days with at least one observation. Entirely missing days remain visible in the monitor.
2. Compare measured power against the historical median. Choose **Confirm unusual**, **Normal** or **Uncertain**. Use **Reset** to retract a decision. The chart shows complete days. The displayed alert time uses the end of the triggering interval. No human labels have been supplied with this run.
3. Choose **Export labels** before leaving. Browser storage varies for local files. Import the exported CSV from the project root using the following command. Adjust the path if the browser used another download name.

```powershell
& .venv/Scripts/python.exe -m gridsense monitor review "$env:USERPROFILE\Downloads\labels.csv" --reviewer Mohamed
```

The importer checks the run ID, record index and decision. It appends changes with UTC time and reviewer ID to a private labels.csv. The per-reviewer summary uses the latest decision, reports uncertain cases separately, and excludes them from the confirmed fraction. Only the sampled queue contributes to this summary. Avoid interpreting partially completed or selectively reviewed labels as a representative precision estimate. Use a second independent reviewer where possible.
