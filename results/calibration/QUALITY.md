# Deployment checks

Frozen training cohorts. Missing counts cover all test slots before feature masks.

- main · 25 selected, 0 with no test data, 94,341 missing of 660,000 home intervals.
- precovid · 27 selected, 2 with no test data, 32,352 missing of 313,632 home intervals.

## Heat-pump comparison

Calibrated GBM q98, paired medians on shared forecast times. Normalized loss divides each home’s pinball loss by its positive training mean. Other losses are in kW. Exploratory only.

| split | h min | season | metric | homes | total | household | paired difference |
|---|---|---|---|---|---|---|---|
| main | 15 | all | pinball | 25 | 0.04635 | 0.02752 | 0.01623 |
| main | 15 | all | persistence_pinball | 25 | 0.1946 | 0.067 | 0.1032 |
| main | 15 | all | normalized_pinball | 25 | 0.06803 | 0.09119 | -0.02635 |
| main | 15 | winter | pinball | 22 | 0.05026 | 0.0286 | 0.01757 |
| main | 15 | winter | persistence_pinball | 22 | 0.3756 | 0.067 | 0.2918 |
| main | 15 | winter | normalized_pinball | 22 | 0.07778 | 0.1032 | -0.03105 |
| main | 15 | rest | pinball | 25 | 0.04539 | 0.02686 | 0.0157 |
| main | 15 | rest | persistence_pinball | 25 | 0.1592 | 0.06474 | 0.08018 |
| main | 15 | rest | normalized_pinball | 25 | 0.06623 | 0.09022 | -0.02635 |
| precovid | 15 | all | pinball | 25 | 0.04911 | 0.02869 | 0.01903 |
| precovid | 15 | all | persistence_pinball | 25 | 0.3168 | 0.06747 | 0.2478 |
| precovid | 15 | all | normalized_pinball | 25 | 0.07964 | 0.09666 | -0.02112 |
| precovid | 15 | winter | pinball | 24 | 0.04902 | 0.02864 | 0.01867 |
| precovid | 15 | winter | persistence_pinball | 24 | 0.3435 | 0.06483 | 0.2583 |
| precovid | 15 | winter | normalized_pinball | 24 | 0.07882 | 0.09693 | -0.02347 |
| precovid | 15 | rest | pinball | 25 | 0.04911 | 0.0282 | 0.01807 |
| precovid | 15 | rest | persistence_pinball | 25 | 0.3159 | 0.06881 | 0.2382 |
| precovid | 15 | rest | normalized_pinball | 25 | 0.08241 | 0.09604 | -0.01342 |
| main | 60 | all | pinball | 25 | 0.05504 | 0.0335 | 0.01661 |
| main | 60 | all | persistence_pinball | 25 | 0.2152 | 0.1022 | 0.115 |
| main | 60 | all | normalized_pinball | 25 | 0.07929 | 0.1138 | -0.04057 |
| main | 60 | winter | pinball | 22 | 0.0555 | 0.03582 | 0.01735 |
| main | 60 | winter | persistence_pinball | 22 | 0.397 | 0.11 | 0.3017 |
| main | 60 | winter | normalized_pinball | 22 | 0.08672 | 0.127 | -0.04826 |
| main | 60 | rest | pinball | 25 | 0.0532 | 0.03327 | 0.01616 |
| main | 60 | rest | persistence_pinball | 25 | 0.1932 | 0.09976 | 0.09328 |
| main | 60 | rest | normalized_pinball | 25 | 0.07768 | 0.1132 | -0.03863 |
| precovid | 60 | all | pinball | 25 | 0.05615 | 0.03622 | 0.02206 |
| precovid | 60 | all | persistence_pinball | 25 | 0.381 | 0.1083 | 0.2614 |
| precovid | 60 | all | normalized_pinball | 25 | 0.09059 | 0.1153 | -0.0202 |
| precovid | 60 | winter | pinball | 24 | 0.05604 | 0.03525 | 0.0208 |
| precovid | 60 | winter | persistence_pinball | 24 | 0.377 | 0.105 | 0.2816 |
| precovid | 60 | winter | normalized_pinball | 24 | 0.09009 | 0.1167 | -0.03406 |
| precovid | 60 | rest | pinball | 25 | 0.0552 | 0.03386 | 0.01902 |
| precovid | 60 | rest | persistence_pinball | 25 | 0.3821 | 0.1068 | 0.2568 |
| precovid | 60 | rest | normalized_pinball | 25 | 0.09456 | 0.1189 | -0.02248 |
| main | 1440 | all | pinball | 25 | 0.05708 | 0.03414 | 0.01698 |
| main | 1440 | all | persistence_pinball | 25 | 0.2261 | 0.1046 | 0.1187 |
| main | 1440 | all | normalized_pinball | 25 | 0.08157 | 0.1188 | -0.04011 |
| main | 1440 | winter | pinball | 22 | 0.05727 | 0.03689 | 0.01711 |
| main | 1440 | winter | persistence_pinball | 22 | 0.4147 | 0.1142 | 0.285 |
| main | 1440 | winter | normalized_pinball | 22 | 0.09018 | 0.1324 | -0.05092 |
| main | 1440 | rest | pinball | 25 | 0.05537 | 0.03397 | 0.01698 |
| main | 1440 | rest | persistence_pinball | 25 | 0.1979 | 0.1044 | 0.0935 |
| main | 1440 | rest | normalized_pinball | 25 | 0.07972 | 0.1145 | -0.04011 |
| precovid | 1440 | all | pinball | 25 | 0.06111 | 0.03705 | 0.02187 |
| precovid | 1440 | all | persistence_pinball | 25 | 0.3886 | 0.1123 | 0.254 |
| precovid | 1440 | all | normalized_pinball | 25 | 0.09209 | 0.1234 | -0.02058 |
| precovid | 1440 | winter | pinball | 24 | 0.05872 | 0.03686 | 0.02062 |
| precovid | 1440 | winter | persistence_pinball | 24 | 0.3696 | 0.109 | 0.2491 |
| precovid | 1440 | winter | normalized_pinball | 24 | 0.09359 | 0.1256 | -0.03567 |
| precovid | 1440 | rest | pinball | 25 | 0.06111 | 0.03549 | 0.02037 |
| precovid | 1440 | rest | persistence_pinball | 25 | 0.3589 | 0.1201 | 0.2503 |
| precovid | 1440 | rest | normalized_pinball | 25 | 0.1085 | 0.1277 | -0.02488 |
