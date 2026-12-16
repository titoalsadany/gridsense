# GridSense study: village_winter_ev

Network: SimBench 1-LV-rural3--0-sw (118 homes, 400 kVA). EVs: 68. Full year, 15-minute steps. Runtime 50.3 s.

## Power flow check

Fast solver vs pandapower on 41 steps: max voltage difference 5.3e-09 p.u.

## Forecast (test: Nov-Dec, unseen)

| horizon | persistence MAE | weekly MAE | gradient boosting MAE | q95 coverage |
|---|---|---|---|---|
| 15min | 2.58 | 4.66 | 2.30 | 92.1% |
| 60min | 4.97 | 4.66 | 3.14 | 89.6% |

## Smart charging (verified by power flow)

| case | peak trafo % | min V p.u. | hours above alarm | hours with a violation | EV energy unmet kWh |
|---|---|---|---|---|---|
| today_no_ev | 37.5 | 0.9702 | 0.0 | 0.0 | 0.0 |
| uncontrolled | 77.9 | 0.9569 | 0.0 | 0.0 | 0.0 |
| smart_forecast | 37.5 | 0.9702 | 0.0 | 0.0 | 0.0 |
| smart_perfect_information | 37.5 | 0.9702 | 0.0 | 0.0 | 0.0 |

## Warnings 1 hour ahead (alarm level: transformer above the configured %)

| method | events | warned | precision | recall | median lead min |
|---|---|---|---|---|---|
| point_forecast | 0 | 0 | - | - | - |
| pseudo_worst_case_q95 | 0 | 0 | - | - | - |
| persistence | 0 | 0 | - | - | - |

## Anomaly detection (injected faults, test period)

| detector | precision | recall | F1 | false alarms |
|---|---|---|---|---|
| isolation_forest | 0.22 | 0.69 | 0.34 | 7.16% |
| rolling_zscore_baseline | 0.14 | 0.88 | 0.24 | 16.36% |

![forecast](forecast.png)

![charging](charging.png)
