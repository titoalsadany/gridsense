# How much local history does GridSense need?

Start comparing models after 90 days. Check coverage locally before using any bound. The 90-day hybrid scored 1.6884 against 1.6746 for a full-year tree, a 0.83% disadvantage. This is a practical candidate for further testing. No equivalence margin or minimum history was established.

![History versus score and coverage](history.png)

## Evidence

[FeederBW](https://zenodo.org/records/19550073) from Netze BW provides German low-voltage feeder measurements. IDs 002 through 021 were selected in numerical order before scoring. Feeder 001 was used earlier. All 20 completed both windows. These are local fits on individual feeders from one operator. Other feeders remain available for independent testing.

The study uses 53,590 matched quarter-hour targets across 40 feeder periods. Test windows begin at midnight UTC on July 1, 2024 and January 1, 2025 and span 14 days each. The final four origins are omitted to keep targets inside each period. Forecasts use the latest completed interval to estimate the 98th percentile of signed active power 45 minutes before the target begins. This measures upper demand, with no claim about reverse flow, equipment loading or faults.

Each run starts with an empty meter history. Only complete 15-minute bins are retained. The final min(7, floor(days / 4)) days before evaluation calibrate the bound. Earlier observations fit the model. The latest actual measurements continue to update lags and PWCF throughout evaluation. Weights and calibration stay fixed. The 7-day tree handles an unavailable weekly lag as missing. PWCF requires 28 days of context. I first fit the hybrid at 45 days, leaving about 10 days for eligible training examples before 7 calibration days. Both tree variants share eligible examples, quantile loss, 80 iterations and 15 leaves. The hybrid learns the residual from PWCF and includes that bound as an input.

Loss is 100 times mean pinball loss divided by mean absolute test power per feeder period. Average the 40 scores equally. Lower is better. Coverage is the share below or equal to the bound. A constant high bound can have excellent coverage and poor loss. The 90-day hybrid averaged 97.58% coverage and fell to 93.58% in one feeder period. The 7-day tree averaged 98.15% but its loss exceeded the year tree by 26.25%.

The 90-day hybrid beat the 90-day tree at 12 of 20 feeders, including 16 of 20 in January and 10 of 20 in July when scored separately. The pooled difference was −0.1285 with a 95% resampling interval of −0.4584 to +0.0710. Resample feeders 5,000 times keeping dates paired. Common weather, two short windows and multiple exploratory comparisons limit generalization. All four pooled hybrid versus tree intervals include zero.

Feeder 016 in July had 87.84% tree coverage versus 96.87% hybrid coverage at 90 days. Omitting that feeder as a sensitivity check reverses the mean difference to about +0.021. Retain all feeders in the main result. Comparing the 90-day hybrid with the 365-day tree, 15 of 20 feeders had at most 5% extra loss including improvements. Worst deterioration was 24.35%. These are descriptive checks selected after evaluation.

## Reproduce

Extract feeder_002.parquet through feeder_021.parquet from feeder_measurement_data_001-040.zip into the external GridSense data root under hybrid. Compare SHA-256 values with [audit.csv](audit.csv). From the repository root in the project environment run

    python -m gridsense.feeders
    python scripts/verify_feeders.py
    python scripts/plot_feeders.py

[All scores](scores.csv) include counts and offsets. [History comparison](summary.csv) gives scaled loss and intervals for absolute differences from the year tree. [Paired comparisons](paired.csv) compare like durations. The verifier recomputes summaries from scores. Each forecast loss was also checked against scikit-learn during fitting.
