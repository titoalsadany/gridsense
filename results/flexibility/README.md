# GridSense · Future grids and EV charging

All six standard grids stayed inside the study limits. The rural transformer had less spare capacity. Heat pumps made a bigger difference to its busiest quarter-hour than the additional chargers did.

In rural 2034, delaying evening charging lowered peak import from 251.8 to 228.7 kW. The cautious forecast reached 228.7 kW and moved 43.1% less charging energy. Every modelled overnight request received its scheduled energy by 07:00.

## What changed as demand grew?

| Scenario | Heat pumps | Home chargers | Transformer maximum | Line maximum | Voltage range (pu) | Steps outside limits |
|---|---:|---:|---:|---:|---:|---:|
| Rural | 0 | 0 | 37.53% | 25.05% | 0.970–1.010 | 0 |
| Rural 2024 | 15 | 10 | 56.05% | 41.08% | 0.991–1.038 | 0 |
| Rural 2034 | 18 | 14 | 64.77% | 53.04% | 0.986–1.039 | 0 |
| Urban | 0 | 0 | 30.62% | 27.53% | 0.982–1.000 | 0 |
| Urban 2024 | 1 | 0 | 30.44% | 26.83% | 0.982–1.006 | 0 |
| Urban 2034 | 14 | 8 | 36.13% | 32.94% | 1.000–1.033 | 0 |

![Transformer comparison](scenarios.png)

The 2024 network stays fixed in the next comparison. Only the extra devices change. The full 2034 case also changes solar generation and other network settings.

| Grid | 2024 | Only more heat pumps | Only more chargers | Both |
|---|---:|---:|---:|---:|
| Rural | 56.05% | 62.19% | 58.83% | 64.98% |
| Urban | 30.44% | 35.19% | 31.54% | 36.28% |

## Can the forecast travel to another grid?

Average absolute error in kW. Smaller is better. The model predicts a quarter-hour starting 45 minutes after the latest complete measurement arrives. Each case has 32,444 scored times.

| Scenario | Last reading | Last week | WPuQ weights | After four weeks |
|---|---:|---:|---:|---:|
| Rural | 10.50 | 14.30 | 11.40 | 14.86 |
| Rural 2024 | 18.94 | 21.61 | 20.16 | 27.01 |
| Rural 2034 | 22.82 | 24.62 | 24.14 | 32.16 |
| Urban | 11.00 | 12.03 | 12.26 | 15.53 |
| Urban 2024 | 11.70 | 14.25 | 12.23 | 16.91 |
| Urban 2034 | 15.59 | 17.88 | 15.69 | 24.18 |

The last reading gave the best average point estimate in all six cases. The upper forecast asks a different question about how high demand might go. Its warning threshold is the first four weeks’ 95th percentile of power. Crossing this threshold alone says nothing about whether an actual limit was exceeded.

| Scenario | Upper forecast | q98 loss (kW) | Coverage | Warning intervals | Early events | Unmatched alerts | AC violations during warnings |
|---|---|---:|---:|---:|---:|---:|---:|
| Rural | persistence | 0.912 | 99.32% | 4891 | 62 | 842 | 0 |
| Rural | weekly | 1.322 | 98.07% | 6951 | 69 | 1016 | 0 |
| Rural | frozen | 1.308 | 90.94% | 1817 | 44 | 141 | 0 |
| Rural | recalibrated | 0.927 | 99.24% | 4750 | 56 | 189 | 0 |
| Rural | adapted | 0.824 | 99.16% | 5206 | 62 | 291 | 0 |
| Rural 2024 | persistence | 1.578 | 99.11% | 4966 | 76 | 933 | 0 |
| Rural 2024 | weekly | 1.816 | 98.75% | 5993 | 85 | 988 | 0 |
| Rural 2024 | frozen | 2.809 | 87.33% | 1154 | 27 | 187 | 0 |
| Rural 2024 | recalibrated | 1.522 | 99.00% | 4303 | 63 | 282 | 0 |
| Rural 2024 | adapted | 1.521 | 99.41% | 5322 | 64 | 350 | 0 |
| Rural 2034 | persistence | 2.015 | 99.12% | 5569 | 72 | 1058 | 0 |
| Rural 2034 | weekly | 2.130 | 99.12% | 6191 | 84 | 1071 | 0 |
| Rural 2034 | frozen | 4.037 | 86.36% | 948 | 19 | 186 | 0 |
| Rural 2034 | recalibrated | 1.920 | 98.96% | 4634 | 64 | 353 | 0 |
| Rural 2034 | adapted | 1.903 | 99.47% | 6082 | 65 | 426 | 0 |
| Urban | persistence | 1.009 | 98.93% | 4631 | 66 | 780 | 0 |
| Urban | weekly | 1.134 | 99.37% | 5985 | 72 | 876 | 0 |
| Urban | frozen | 1.697 | 92.75% | 3332 | 55 | 156 | 0 |
| Urban | recalibrated | 1.245 | 98.85% | 7790 | 58 | 275 | 0 |
| Urban | adapted | 0.969 | 98.85% | 8146 | 59 | 389 | 0 |
| Urban 2024 | persistence | 1.012 | 98.83% | 4198 | 66 | 683 | 0 |
| Urban 2024 | weekly | 1.233 | 98.75% | 5559 | 66 | 776 | 0 |
| Urban 2024 | frozen | 1.620 | 92.82% | 3002 | 45 | 153 | 0 |
| Urban 2024 | recalibrated | 1.216 | 98.92% | 6290 | 55 | 219 | 0 |
| Urban 2024 | adapted | 0.991 | 98.91% | 6112 | 58 | 372 | 0 |
| Urban 2034 | persistence | 1.253 | 99.02% | 4181 | 72 | 638 | 0 |
| Urban 2034 | weekly | 1.452 | 98.46% | 4775 | 86 | 658 | 0 |
| Urban 2034 | frozen | 1.753 | 92.41% | 2523 | 56 | 175 | 0 |
| Urban 2034 | recalibrated | 1.375 | 99.14% | 5519 | 63 | 218 | 0 |
| Urban 2034 | adapted | 1.315 | 99.33% | 6227 | 58 | 342 | 0 |

## Moving EV charging

These rows use the common post-training period. Moved kWh is energy charged later. Rebound is the largest increase in import at any single time after moving charging.

| Grid | Rule | Peak kW | Max transformer | Hours outside limits | Moved kWh | Rebound kW | Energy losses kWh | New breach steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Rural 2024 | original | 218.56 | 56.05% | 0.00 | 0.0 | 0.00 | 12099.6 | 0 |
| Rural 2024 | evening | 205.95 | 53.40% | 0.00 | 2315.2 | 21.50 | 12090.2 | 0 |
| Rural 2024 | persistence | 218.56 | 56.05% | 0.00 | 74.2 | 7.36 | 12099.1 | 0 |
| Rural 2024 | adapted | 218.56 | 56.05% | 0.00 | 0.0 | 0.00 | 12099.6 | 0 |
| Rural 2024 | upper | 205.95 | 53.40% | 0.00 | 1147.2 | 20.84 | 12093.1 | 0 |
| Rural 2024 | telemetry_gaps | 205.95 | 53.40% | 0.00 | 749.0 | 20.84 | 12094.9 | 0 |
| Rural 2034 | original | 251.80 | 64.77% | 0.00 | 0.0 | 0.00 | 12544.4 | 0 |
| Rural 2034 | evening | 228.66 | 60.89% | 0.00 | 3093.9 | 32.21 | 12530.9 | 0 |
| Rural 2034 | persistence | 251.80 | 64.77% | 0.00 | 146.7 | 15.92 | 12543.4 | 0 |
| Rural 2034 | adapted | 251.80 | 64.77% | 0.00 | 0.0 | 0.00 | 12544.4 | 0 |
| Rural 2034 | upper | 228.66 | 60.89% | 0.00 | 1761.3 | 30.84 | 12534.0 | 0 |
| Rural 2034 | telemetry_gaps | 228.66 | 60.89% | 0.00 | 1161.2 | 27.96 | 12537.3 | 0 |
| Rural 2034 ×2 | original | 469.02 | 123.68% | 13.75 | 0.0 | 0.00 | 19104.3 | 0 |
| Rural 2034 ×2 | evening | 463.41 | 123.68% | 13.50 | 3093.9 | 32.37 | 19079.4 | 0 |
| Rural 2034 ×2 | persistence | 469.02 | 123.68% | 13.75 | 88.7 | 13.03 | 19102.8 | 0 |
| Urban 2034 | original | 223.70 | 36.13% | 0.00 | 0.0 | 0.00 | 15359.1 | 0 |
| Urban 2034 | evening | 208.57 | 33.88% | 0.00 | 2170.9 | 37.96 | 15353.3 | 0 |
| Urban 2034 | persistence | 223.70 | 36.13% | 0.00 | 72.2 | 10.78 | 15358.9 | 0 |
| Urban 2034 | adapted | 223.70 | 36.13% | 0.00 | 0.0 | 0.00 | 15359.1 | 0 |
| Urban 2034 | upper | 208.57 | 33.88% | 0.00 | 573.4 | 37.97 | 15357.3 | 0 |
| Urban 2034 | telemetry_gaps | 208.57 | 33.88% | 0.00 | 396.4 | 37.97 | 15357.7 | 0 |
| Urban 2034 ×2 | original | 422.35 | 69.29% | 0.00 | 0.0 | 0.00 | 19590.6 | 0 |
| Urban 2034 ×2 | evening | 421.59 | 69.29% | 0.00 | 2170.9 | 38.31 | 19580.5 | 0 |
| Urban 2034 ×2 | persistence | 422.35 | 69.29% | 0.00 | 47.0 | 5.42 | 19590.4 | 0 |

Evening delays charging from 18:00 to 22:00. Persistence acts on the last reading. Adapted acts on the neural median. Upper uses its more cautious q98 prediction. Telemetry gaps suspend new forecast-driven deferrals after simulated data loss. The upper rule was tested after inspecting the median result, so treat it as exploratory.

The ×2 cases are separate artificial stress tests. Doubling non-charging consumption in the rural 2034 case caused 55 quarter-hours outside limits. The evening rule left 54. Both the transformer and lines need further study under that assumption. The ordinary 2034 scenario stayed within limits.

## Does the anomaly detector still work?

Twelve matched residential profiles per grid. Each original day has an injected copy. Recall measures how many injected patterns were caught. Flags on unchanged days are review workload.

| Grid | Days flagged before injection | Injected recall |
|---|---:|---:|
| Rural | 4.98% | 61.81% |
| Rural 2024 | 5.23% | 60.65% |
| Rural 2034 | 5.23% | 60.65% |
| Urban | 1.11% | 60.13% |
| Urban 2024 | 1.11% | 60.13% |
| Urban 2034 | 1.11% | 60.16% |

Household channels can repeat across scenarios. EVs and heat pumps are separate simulated loads. Similar household results cannot establish robustness to an entire feeder changing.

## Verification

Rechecked 194,664 forecast times and 77 distinct annual AC runs. Compared 296 selected snapshots with pandapower. Maximum per-charger overnight energy mismatch was 8.67e-15 kWh.

The grid and the availability of the cars are simulated. No live charging was controlled.
