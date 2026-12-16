# GridSense study: village_high_ev

Network: SimBench 1-LV-rural3--0-sw (118 homes, 400 kVA). EVs: 113. Full year, 15-minute steps. Runtime 69.2 s.

## Power flow check

Fast solver vs pandapower on 41 steps: max voltage difference 5.3e-09 p.u.

## Forecast (test: Nov-Dec, unseen)

| horizon | persistence MAE | weekly MAE | gradient boosting MAE | q95 coverage |
|---|---|---|---|---|
| 15min | 4.04 | 5.79 | 3.41 | 92.5% |
| 60min | 6.82 | 5.80 | 4.03 | 91.3% |

## Smart charging (verified by power flow)

| case | peak trafo % | min V p.u. | hours above alarm | hours with a violation | EV energy unmet kWh |
|---|---|---|---|---|---|
| today_no_ev | 37.5 | 0.9702 | 0.0 | 0.0 | 0.0 |
| uncontrolled | 111.6 | 0.9192 | 36.5 | 44.5 | 0.0 |
| smart_forecast | 41.3 | 0.9659 | 0.0 | 0.0 | 0.0 |
| smart_perfect_information | 37.5 | 0.9702 | 0.0 | 0.0 | 0.0 |

## Warnings 1 hour ahead (alarm level: transformer above the configured %)

| method | events | warned | precision | recall | median lead min |
|---|---|---|---|---|---|
| point_forecast | 33 | 0 | - | 0.00 | - |
| pseudo_worst_case_q95 | 33 | 10 | 0.12 | 0.29 | 60.00 |
| persistence | 33 | 2 | 0.05 | 0.05 | 60.00 |

## Anomaly detection (injected faults, test period)

| detector | precision | recall | F1 | false alarms |
|---|---|---|---|---|
| isolation_forest | 0.21 | 0.55 | 0.30 | 6.09% |
| rolling_zscore_baseline | 0.10 | 0.88 | 0.17 | 24.07% |

![forecast](forecast.png)

![charging](charging.png)
