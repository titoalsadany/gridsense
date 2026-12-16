# GridSense · Household monitoring

WPuQ main split · 25 training-selected households · 6,875 test meter-days. 69,414 readings absent. Household P only, excluding the separate heat pump.
Missing readings form 7 contiguous episodes within the test window. 717 days have no readings.

## Measured replay

These counts describe review workload. Field accuracy requires human adjudication. Rates use complete days with sufficient context. Counts use all days and include missing telemetry.

| Method | Days flagged | Per 100 complete days |
|---|---:|---:|
| seasonal | 65 | 1.06 |
| residual | 58 | 0.95 |
| forest | 62 | 1.02 |
| sustained | 136 | 2.21 |
| combined | 57 | 0.92 |
| rules | 735 | 0.08 |
| monitor_v1 | 780 | 0.82 |
| monitor | 791 | 1.00 |
| missing | 727 | — |
| zero_run | 0 | — |
| flat | 13 | — |
| daytime_export | 0 | — |

## Paired injection experiment

6,106 fully scoreable test days. 0 unchanged injections excluded. Each event has a control at the identical time on the original day. Precision and F1 use this 1:1 design. New hits exclude windows also flagged on the original trace. Median delay includes the first 15-minute measurement. All methods use the same event windows.

| Detector | Pattern | Events | Hits | New hits | Control alerts | Precision | Recall | F1 | Delay min |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| seasonal | all | 6106 | 111 | 100 | 27 | 0.804 | 0.018 | 0.036 | 120.000 |
| seasonal | gap | 764 | 0 | 0 | 3 | 0.000 | 0.000 | 0.000 | — |
| seasonal | stuck | 764 | 0 | 0 | 2 | 0.000 | 0.000 | 0.000 | — |
| seasonal | zero | 763 | 0 | 0 | 2 | 0.000 | 0.000 | 0.000 | — |
| seasonal | spike | 763 | 8 | 8 | 0 | 1.000 | 0.010 | 0.021 | 15.000 |
| seasonal | step | 763 | 72 | 71 | 1 | 0.986 | 0.094 | 0.172 | 105.000 |
| seasonal | drift | 763 | 21 | 18 | 3 | 0.875 | 0.028 | 0.053 | 255.000 |
| seasonal | solar | 763 | 5 | 0 | 12 | 0.294 | 0.007 | 0.013 | 225.000 |
| seasonal | clock_shift | 763 | 5 | 3 | 4 | 0.556 | 0.007 | 0.013 | 165.000 |
| residual | all | 6106 | 33 | 23 | 19 | 0.635 | 0.005 | 0.011 | 30.000 |
| residual | gap | 764 | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 | — |
| residual | stuck | 764 | 0 | 0 | 2 | 0.000 | 0.000 | 0.000 | — |
| residual | zero | 763 | 0 | 0 | 3 | 0.000 | 0.000 | 0.000 | — |
| residual | spike | 763 | 9 | 9 | 0 | 1.000 | 0.012 | 0.023 | 15.000 |
| residual | step | 763 | 10 | 10 | 0 | 1.000 | 0.013 | 0.026 | 30.000 |
| residual | drift | 763 | 2 | 1 | 1 | 0.667 | 0.003 | 0.005 | 105.000 |
| residual | solar | 763 | 9 | 1 | 10 | 0.474 | 0.012 | 0.023 | 285.000 |
| residual | clock_shift | 763 | 3 | 2 | 2 | 0.600 | 0.004 | 0.008 | 195.000 |
| forest | all | 6106 | 37 | 28 | 20 | 0.649 | 0.006 | 0.012 | 15.000 |
| forest | gap | 764 | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 | — |
| forest | stuck | 764 | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 | — |
| forest | zero | 763 | 0 | 0 | 5 | 0.000 | 0.000 | 0.000 | — |
| forest | spike | 763 | 15 | 15 | 0 | 1.000 | 0.020 | 0.039 | 15.000 |
| forest | step | 763 | 10 | 10 | 0 | 1.000 | 0.013 | 0.026 | 15.000 |
| forest | drift | 763 | 3 | 0 | 3 | 0.500 | 0.004 | 0.008 | 165.000 |
| forest | solar | 763 | 5 | 0 | 8 | 0.385 | 0.007 | 0.013 | 225.000 |
| forest | clock_shift | 763 | 4 | 3 | 2 | 0.667 | 0.005 | 0.010 | 172.500 |
| sustained | all | 6106 | 925 | 907 | 40 | 0.959 | 0.151 | 0.262 | 120.000 |
| sustained | gap | 764 | 0 | 0 | 8 | 0.000 | 0.000 | 0.000 | — |
| sustained | stuck | 764 | 45 | 37 | 12 | 0.789 | 0.059 | 0.110 | 105.000 |
| sustained | zero | 763 | 0 | 0 | 2 | 0.000 | 0.000 | 0.000 | — |
| sustained | spike | 763 | 2 | 1 | 1 | 0.667 | 0.003 | 0.005 | 15.000 |
| sustained | step | 763 | 510 | 507 | 3 | 0.994 | 0.668 | 0.799 | 120.000 |
| sustained | drift | 763 | 363 | 357 | 6 | 0.984 | 0.476 | 0.641 | 240.000 |
| sustained | solar | 763 | 0 | 0 | 7 | 0.000 | 0.000 | 0.000 | — |
| sustained | clock_shift | 763 | 5 | 5 | 1 | 0.833 | 0.007 | 0.013 | 60.000 |
| combined | all | 6106 | 770 | 762 | 18 | 0.977 | 0.126 | 0.223 | 120.000 |
| combined | gap | 764 | 0 | 0 | 4 | 0.000 | 0.000 | 0.000 | — |
| combined | stuck | 764 | 28 | 27 | 2 | 0.933 | 0.037 | 0.071 | 105.000 |
| combined | zero | 763 | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 | — |
| combined | spike | 763 | 2 | 2 | 0 | 1.000 | 0.003 | 0.005 | 15.000 |
| combined | step | 763 | 496 | 494 | 2 | 0.996 | 0.650 | 0.787 | 120.000 |
| combined | drift | 763 | 238 | 235 | 3 | 0.988 | 0.312 | 0.474 | 255.000 |
| combined | solar | 763 | 2 | 0 | 5 | 0.286 | 0.003 | 0.005 | 427.500 |
| combined | clock_shift | 763 | 4 | 4 | 1 | 0.800 | 0.005 | 0.010 | 112.500 |
| rules | all | 6106 | 2955 | 2951 | 4 | 0.999 | 0.484 | 0.652 | 60.000 |
| rules | gap | 764 | 764 | 762 | 2 | 0.997 | 1.000 | 0.999 | 15.000 |
| rules | stuck | 764 | 763 | 763 | 0 | 1.000 | 0.999 | 0.999 | 105.000 |
| rules | zero | 763 | 763 | 762 | 1 | 0.999 | 1.000 | 0.999 | 60.000 |
| rules | spike | 763 | 0 | 0 | 0 | — | 0.000 | 0.000 | — |
| rules | step | 763 | 0 | 0 | 0 | — | 0.000 | 0.000 | — |
| rules | drift | 763 | 0 | 0 | 0 | — | 0.000 | 0.000 | — |
| rules | solar | 763 | 665 | 664 | 1 | 0.998 | 0.872 | 0.931 | 60.000 |
| rules | clock_shift | 763 | 0 | 0 | 0 | — | 0.000 | 0.000 | — |
| monitor_v1 | all | 6106 | 3027 | 3008 | 20 | 0.993 | 0.496 | 0.661 | 60.000 |
| monitor_v1 | gap | 764 | 764 | 761 | 3 | 0.996 | 1.000 | 0.998 | 15.000 |
| monitor_v1 | stuck | 764 | 763 | 761 | 2 | 0.997 | 0.999 | 0.998 | 105.000 |
| monitor_v1 | zero | 763 | 763 | 762 | 1 | 0.999 | 1.000 | 0.999 | 60.000 |
| monitor_v1 | spike | 763 | 8 | 8 | 0 | 1.000 | 0.010 | 0.021 | 15.000 |
| monitor_v1 | step | 763 | 49 | 49 | 0 | 1.000 | 0.064 | 0.121 | 105.000 |
| monitor_v1 | drift | 763 | 12 | 10 | 2 | 0.857 | 0.016 | 0.031 | 217.500 |
| monitor_v1 | solar | 763 | 665 | 655 | 10 | 0.985 | 0.872 | 0.925 | 60.000 |
| monitor_v1 | clock_shift | 763 | 3 | 2 | 2 | 0.600 | 0.004 | 0.008 | 165.000 |
| monitor | all | 6106 | 3695 | 3674 | 22 | 0.994 | 0.605 | 0.752 | 60.000 |
| monitor | gap | 764 | 764 | 758 | 6 | 0.992 | 1.000 | 0.996 | 15.000 |
| monitor | stuck | 764 | 763 | 761 | 2 | 0.997 | 0.999 | 0.998 | 105.000 |
| monitor | zero | 763 | 763 | 761 | 2 | 0.997 | 1.000 | 0.999 | 60.000 |
| monitor | spike | 763 | 2 | 2 | 0 | 1.000 | 0.003 | 0.005 | 15.000 |
| monitor | step | 763 | 496 | 494 | 2 | 0.996 | 0.650 | 0.787 | 120.000 |
| monitor | drift | 763 | 238 | 235 | 3 | 0.988 | 0.312 | 0.474 | 255.000 |
| monitor | solar | 763 | 665 | 659 | 6 | 0.991 | 0.872 | 0.927 | 60.000 |
| monitor | clock_shift | 763 | 4 | 4 | 1 | 0.800 | 0.005 | 0.010 | 112.500 |

Monitor v1 uses the three statistical baselines and rules. The exploratory monitor adds sustained excess after seeing v1 results. Its thresholds use validation only. Matched controls are original observations and can contain real irregularities. A detector can flag an event without diagnosing the correct cause.
