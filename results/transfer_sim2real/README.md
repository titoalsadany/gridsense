# SimBench to WPuQ · measured transformer

Primary comparison · 60-minute index horizon, one fitting month, raw q98 pinball loss in kW. Lower is better. Delta is tuned minus scratch. Intervals resample paired calendar weeks after averaging the three seeds. They describe this time series, not uncertainty across grids.

| Budget | min | steps | Scratch | Tuned | Frozen | GBM q98 | PWCF at q98 loss | Delta | 95% block interval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| main_1 | 15 | 26399 | 1.1693 | 0.7743 | 1.5018 | 0.9141 | 0.6856 | -0.3950 | [-0.4552, -0.3271] |
| main_1 | 60 | 26396 | 1.2428 | 0.8658 | 2.0748 | 1.1174 | 0.7074 | -0.3770 | [-0.4397, -0.3055] |
| main_1 | 1440 | 26304 | 1.5992 | 1.4710 | 2.5019 | 1.3100 | 0.8092 | -0.1282 | [-0.1409, -0.1145] |
| main_3 | 15 | 26399 | 0.8639 | 0.4971 | 1.1466 | 0.5298 | 0.6856 | -0.3668 | [-0.4252, -0.3031] |
| main_3 | 60 | 26396 | 0.8893 | 0.5989 | 1.5712 | 0.6113 | 0.7074 | -0.2904 | [-0.3476, -0.2295] |
| main_3 | 1440 | 26304 | 1.1339 | 0.8412 | 1.8930 | 0.8195 | 0.8092 | -0.2926 | [-0.3444, -0.2332] |
| main_6 | 15 | 26399 | 0.4718 | 0.4230 | 0.7568 | 0.4175 | 0.6856 | -0.0488 | [-0.0580, -0.0398] |
| main_6 | 60 | 26396 | 0.5629 | 0.5391 | 1.0090 | 0.5381 | 0.7074 | -0.0238 | [-0.0431, -0.0072] |
| main_6 | 1440 | 26304 | 0.7262 | 0.6859 | 1.2226 | 0.6626 | 0.8092 | -0.0403 | [-0.0507, -0.0290] |
| main_all | 15 | 26399 | 0.4782 | 0.4406 | 0.7949 | 0.4082 | 0.6856 | -0.0376 | [-0.0489, -0.0270] |
| main_all | 60 | 26396 | 0.6121 | 0.6070 | 1.0645 | 0.5295 | 0.7074 | -0.0051 | [-0.0297, 0.0175] |
| main_all | 1440 | 26304 | 0.7409 | 0.7332 | 1.2886 | 0.6496 | 0.8092 | -0.0077 | [-0.0232, 0.0077] |
| main_28d | 15 | 35135 | 1.0800 | 0.6838 | 1.4517 | 0.8079 | 0.7635 | -0.3963 | [-0.4709, -0.3253] |
| main_28d | 60 | 35132 | 1.1224 | 0.8042 | 1.9919 | 1.0051 | 0.7810 | -0.3182 | [-0.3907, -0.2469] |
| main_28d | 1440 | 35040 | 1.3570 | 1.4104 | 2.3893 | 1.2708 | 0.8680 | 0.0534 | [0.0365, 0.0717] |
| precovid_all | 15 | 11615 | 0.5702 | 0.5794 | 0.7677 | 0.5505 | 0.9079 | 0.0092 | [-0.0002, 0.0189] |
| precovid_all | 60 | 11612 | 0.6624 | 0.7540 | 0.8914 | 0.6279 | 0.9086 | 0.0916 | [0.0734, 0.1099] |
| precovid_all | 1440 | 11520 | 1.0525 | 1.1448 | 1.1054 | 0.9008 | 0.9753 | 0.0923 | [0.0473, 0.1419] |

## Interpretation

Base rural3 and urban6 transformer pretraining only. Frozen uses target-history scaling without target weight updates. PWCF above 15 minutes is an extrapolation. Its raw bound is scored at q98 for comparison. The GBM uses lag and calendar features without weather. It differs from calibration.

Main uses December 2019 or longer fitting histories, January selection, February–March calibration and April–December scoring. The 28d case starts scoring in January without target calibration or early stopping. Its events and errors cover a different season. Pre-COVID is a separate sensitivity.

A +60 minute index forecast affords at most 45 minutes until the target starts. Metrics include 0/5/15 minutes of extra delay. MAE belongs to point/median forecasts. Calibration and matched coverage are separate from raw q98. No three-head CRPS approximation.

See summary.json for seed differences and 3/7/14-day sensitivity, metrics.json for complete scores. This is exploratory, with previously examined 2020 observations.

## One-month alarm burden

Raw and adjusted 60-minute forecasts at the validation p99 load threshold. Each continuous alarm can claim one overlapping event. Early counts assume zero additional delay. The table is descriptive because only four high intervals occurred.

| Seed | Model | Coverage | Margin kW | Early | Late | Missed | Unmatched alerts | Minutes outside |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | pwcf | 0.9935 | 33.79 | 3 | 0 | 1 | 42 | 7245 |
| 0 | gbm_cal | 0.9972 | 57.91 | 3 | 0 | 1 | 71 | 3720 |
| 0 | scratch98 | 0.9995 | 65.33 | 3 | 0 | 1 | 21 | 4260 |
| 0 | tuned98 | 0.9989 | 44.95 | 3 | 0 | 1 | 57 | 5040 |
| 0 | tuned98_cal | 0.9956 | 37.02 | 3 | 0 | 1 | 19 | 1470 |
| 0 | tuned98_matched | 0.9998 | 53.47 | 3 | 0 | 1 | 113 | 13275 |
| 1 | pwcf | 0.9935 | 33.79 | 3 | 0 | 1 | 42 | 7245 |
| 1 | gbm_cal | 0.9972 | 57.91 | 3 | 0 | 1 | 71 | 3720 |
| 1 | scratch98 | 0.9989 | 60.37 | 3 | 0 | 1 | 7 | 1380 |
| 1 | tuned98 | 0.9975 | 44.23 | 3 | 0 | 1 | 35 | 4500 |
| 1 | tuned98_cal | 0.9951 | 39.82 | 3 | 0 | 1 | 32 | 2430 |
| 1 | tuned98_matched | 0.9998 | 56.69 | 3 | 0 | 1 | 97 | 14565 |
| 2 | pwcf | 0.9935 | 33.79 | 3 | 0 | 1 | 42 | 7245 |
| 2 | gbm_cal | 0.9972 | 57.91 | 3 | 0 | 1 | 71 | 3720 |
| 2 | scratch98 | 0.9994 | 60.31 | 3 | 0 | 1 | 22 | 3705 |
| 2 | tuned98 | 0.9950 | 37.99 | 3 | 0 | 1 | 42 | 4380 |
| 2 | tuned98_cal | 0.9922 | 34.39 | 3 | 0 | 1 | 24 | 2610 |
| 2 | tuned98_matched | 0.9991 | 50.39 | 3 | 0 | 1 | 101 | 15420 |

![Data efficiency and training curves](transfer.png)
