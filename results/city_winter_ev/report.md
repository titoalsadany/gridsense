# GridSense study: city_winter_ev

Network: SimBench 1-LV-urban6--0-sw (111 homes, 630 kVA). EVs: 82. Full year, 15-minute steps. Runtime 40.6 s.

## Power flow check

Fast solver vs pandapower on 41 steps: max voltage difference 3.5e-09 p.u.

## Forecast (test: Nov-Dec, unseen)

| horizon | persistence MAE | weekly MAE | gradient boosting MAE | q95 coverage |
|---|---|---|---|---|
| 15min | 1.74 | 2.93 | 1.54 | 93.0% |
| 60min | 3.49 | 2.93 | 2.09 | 90.6% |

## Smart charging (verified by power flow)

| case | peak trafo % | min V p.u. | hours above alarm | hours with a violation | EV energy unmet kWh |
|---|---|---|---|---|---|
| today_no_ev | 30.6 | 0.9822 | 0.0 | 0.0 | 0.0 |
| uncontrolled | 58.9 | 0.9720 | 0.0 | 0.0 | 0.0 |
| smart_forecast | 30.6 | 0.9822 | 0.0 | 0.0 | 0.0 |
| smart_perfect_information | 30.6 | 0.9822 | 0.0 | 0.0 | 0.0 |

## Warnings 1 hour ahead (alarm level: transformer above the configured %)

| method | events | warned | precision | recall | median lead min |
|---|---|---|---|---|---|
| point_forecast | 0 | 0 | - | - | - |
| pseudo_worst_case_q95 | 0 | 0 | - | - | - |
| persistence | 0 | 0 | - | - | - |

## Anomaly detection (injected faults, test period)

| detector | precision | recall | F1 | false alarms |
|---|---|---|---|---|
| isolation_forest | 0.19 | 0.68 | 0.30 | 8.40% |
| rolling_zscore_baseline | 0.13 | 0.93 | 0.23 | 17.65% |

![forecast](forecast.png)

![charging](charging.png)
