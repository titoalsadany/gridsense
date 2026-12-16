# GridSense · What transfers from simulation?

With one fitting month, the fine-tuned network reduced 60-minute q98 pinball loss by 30.3% against a network trained from scratch. The extended PWCF bound performed better on this comparison. The full-history effect was uncertain and the earlier split favored scratch.

## calibration · How much time was available?

The main training cohort retained 25 homes. The validation p99 threshold was 150.58 kW. Only 4 measured intervals exceeded it. These statistical peaks cannot establish a thermal overload or a reliable recall rate.

One-to-one alarms, main split. Forecasts use completed measurements. Extra latency is in minutes.

| Horizon | Model | Level | Early +0 | Early +5 | Early +15 | Late +0 | Missed | Unmatched alerts |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 15 | persistence | point | 0 | 0 | 0 | 0 | 4 | 4 |
| 15 | pwcf | matched | 0 | 0 | 0 | 3 | 1 | 50 |
| 15 | gbm_point | point | 0 | 0 | 0 | 0 | 4 | 0 |
| 15 | gbm_conformal | 0.98 | 0 | 0 | 0 | 3 | 1 | 37 |
| 15 | gbm_conformal | 0.95 | 0 | 0 | 0 | 3 | 1 | 11 |
| 15 | gbm_conformal | matched | 0 | 0 | 0 | 3 | 1 | 102 |
| 60 | persistence | point | 0 | 0 | 0 | 0 | 4 | 4 |
| 60 | pwcf | matched | 3 | 3 | 3 | 0 | 1 | 42 |
| 60 | gbm_point | point | 0 | 0 | 0 | 0 | 4 | 0 |
| 60 | gbm_conformal | 0.98 | 3 | 3 | 3 | 0 | 1 | 28 |
| 60 | gbm_conformal | 0.95 | 3 | 3 | 3 | 0 | 1 | 6 |
| 60 | gbm_conformal | matched | 3 | 3 | 3 | 0 | 1 | 105 |

## transfer · Transformer upper bounds

Test losses in kW at q98. Lower is better. The last column resamples paired weeks. Three seeds per condition. A 60-minute index forecast leaves up to 45 minutes until onset.

| History | Scratch | Tuned | GBM | PWCF extension | Tuned minus scratch, 95% interval |
|---|---:|---:|---:|---:|---|
| main_1 | 1.2428 | 0.8658 | 1.1174 | 0.7074 | -0.3770 [-0.4397, -0.3055] |
| main_3 | 0.8893 | 0.5989 | 0.6113 | 0.7074 | -0.2904 [-0.3476, -0.2295] |
| main_6 | 0.5629 | 0.5391 | 0.5381 | 0.7074 | -0.0238 [-0.0431, -0.0072] |
| main_all | 0.6121 | 0.6070 | 0.5295 | 0.7074 | -0.0051 [-0.0297, +0.0175] |
| main_28d | 1.1224 | 0.8042 | 1.0051 | 0.7810 | -0.3182 [-0.3907, -0.2469] |
| precovid_all | 0.6624 | 0.7540 | 0.6279 | 0.9086 | +0.0916 [+0.0734, +0.1099] |

![Training and data efficiency](transfer.png)

Main fitting budgets use one selection month and two calibration months in addition to the stated history. The 28d check starts testing in January, without those additional months. PWCF beyond one step is an extension. GBM here uses lags and calendar, while calibration also uses weather.

Primary raw tuned coverage was 99.72%. The median head had 14.76 kW MAE versus 8.95 kW for persistence. A better upper bound does not imply a better point forecast.

## Secondary checks

All comparisons below are mean q98 losses across three seeds at the 60-minute index horizon.

- 28-day rolling fit before April 2020, next 28 days · scratch 0.6440, tuned 0.5250 kW.
- 28-day rolling fit before July 2020, next 28 days · scratch 0.6027, tuned 0.5833 kW.
- 28-day rolling fit before October 2020, next 28 days · scratch 1.3136, tuned 1.6705 kW.
- Homes, 1 fitting month(s), 32 homes and 30,942 sampled origins per seed · scratch 0.0752, tuned 0.0762 kW. The two budgets use different cohorts.
- Homes, 20 fitting month(s), 25 homes and 23,427 sampled origins per seed · scratch 0.0608, tuned 0.0609 kW. The two budgets use different cohorts.
- Temperature adjustment, 25,424 common origins · constant 0.7759, past temperature 0.7587 kW.

Household scores use four rotating slots per day. Weather is an adjustment fitted on calibration residuals. These comparisons are exploratory. Use independent measured feeders before claiming generalization. Keep persistence for point forecasts and compare bound policies at a preselected alarm budget before deployment.
