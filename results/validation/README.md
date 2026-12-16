# German transformer and feeder validation

Keep the direct quantile tree. On WPuQ the hybrid lowered rolling loss by 13.5% against PWCF and increased it by 7.2% against the tree. FeederBW shows a small, uncertain advantage for the hybrid. This is a retrospective comparison and one fresh site check. The dashboard still uses its existing models.

| Rolling upper forecast | Tested slots | PWCF | Tree | PWCF + tree | Hybrid minus tree, 95% interval |
|---|---:|---:|---:|---:|---:|
| WPuQ kW | 26396 | .6430 | .5186 | .5559 | +.0085 to +.0681 |
| WPuQ kVA | 26396 | .5837 | .4710 | .5031 | +.0047 to +.0618 |
| FeederBW 001 kW | 17463 | .4487 | .4251 | .4225 | −.0213 to +.0153 |
| FeederBW 001 kVA | 17463 | .4235 | .3929 | .3905 | −.0185 to +.0128 |

Lower 98th percentile pinball loss is better. Coverage on WPuQ active power was 97.95% for the tree and 97.59% for the hybrid. Matched rolling neural results from saved forecasts were .5887 direct, .5590 with PWCF and .5748 for the prior LSTM with its own training protocol. Only four WPuQ slots exceeded the calibration 99th percentile. The tree warned on four with 205 additional warning slots. FeederBW had 5,135 additional tree warnings against a seasonally sensitive threshold. These counts cannot establish overload performance. Equipment ratings, cable currents and local voltages require separate validation.

## Method and interpretation

The last completed quarter-hour predicts the quarter starting 45 minutes later. Both trees use the same 80 rounds and 15 leaves. The hybrid includes PWCF and learns a correction to its historical upper bound. Calibration adds the 98th percentile residual. Rolling updates use the prior 28 days of matured errors after 672 observations. Paired circular seven-day bootstrap intervals use 2,000 draws on mean daily loss differences. They describe within-site uncertainty and exclude model selection uncertainty. The primary scores weight slots equally. Separate comparisons share observations.

[WPuQ](https://doi.org/10.5281/zenodo.5642902), Schlemminger et al., uses the ES1 transformer. Fit from May 2018 through 2019, calibrate January through March 2020, evaluate April through December. Archived origins, truth and direct tree predictions were checked. Separate calendar-quarter replays refit with 28 days reserved for calibration. The hybrid won only Q4 for both targets. With 7, 14 or 30 fitting days it beat the tree on kW. At 90, 180 and full history the tree won. All history comparisons retain earlier feature context and 91 calibration days. They measure fitting budgets, and cannot determine performance at a newly installed meter with zero history.

[FeederBW](https://zenodo.org/records/19550073), Netze BW measurements, first feeder by ID, April 2023 through March 2025 local time. Models fit locally with the same settings. The last 25% of elapsed slots form the test after 28 calibration days. Require 15 minute readings per UTC quarter-hour and leave gaps empty. WPuQ kVA uses the magnitude of interval mean P and Q. FeederBW uses the mean recorded apparent power. Neither measures instantaneous thermal stress. Compare methods within rows only.

## Reproduction

From the repository root use the project environment and python -m gridsense.validation. Use the existing WPuQ build and transfer and 9 prediction archives. Extract feeder_001.parquet from feeder_measurement_data_001-040.zip to the external data root under hybrid/bw.parquet. The module checks SHA-256. No raw measurements are included here. See [scores.csv](scores.csv) for all fixed and rolling scores, counts and intervals. The archive label means the original WPuQ split, and fit_days of all means all eligible history. All results are exploratory. Use additional untouched feeders before choosing a rule by season or fitting budget.
