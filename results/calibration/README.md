# Forecast study: calibration (WPuQ, measured)

**Clock convention.** Legacy early and lead columns use index differences. Use the deployment table for advance warning. Interval means arrive at interval end under the start-label assumption. Equal issue and onset counts as late.

Config hash f8c035355e2ba51ed019a213f5995ca2a76f163f3593d7563543e48189672a05, runtime 1008.6 s, seed 0. WPuQ build p_kw hash e90a0196836fd613050945459b3cdaffcb9aff5f82b9ce1990cfb76fc28a1a20, weather hash 1ec6641a314cc1af1a89f9edd5d8da550655d15d05ca3c7ca7f9917fca02778e.

PWCF row: the published PWCF rule (thesis 2025, §4.2.1, Eqs. 4.1-4.17); rows at horizons above 1 step apply it beyond its 1-step definition

How to read this report:

- Windows are the splits of configs/wpuq/split.toml; main (test in the COVID-19 period) is the headline, precovid is reported beside it. Fits use train, offsets and the matched level use validation, scores use test only.
- Home eligibility and PV metadata frozen on train only.
- Missing values are never filled: a step whose target, a feature or a model's forecast is NaN is left out (counts in the last table).
- pwcf rows above 1 step are labelled "pwcf (beyond definition)": the published PWCF rule is defined for the next step only. Rows of *_perfect_weather models use the measured weather at the target time and are labelled "(upper bound)": a perfect weather forecast, never the headline.
- At most 200000 training rows per GBM fit (seeded subsample).
- Event columns show - on home-target rows: peak events are scored on the transformer only.

- Split main: homes SFH3, SFH4, SFH5, SFH8, SFH9, SFH10, SFH11, SFH12, SFH13, SFH14, SFH15, SFH16, SFH18, SFH19, SFH22, SFH26, SFH27, SFH28, SFH29, SFH30, SFH31, SFH32, SFH33, SFH34, SFH36; PV homes (household P net of PV) SFH13, SFH15, SFH26, SFH33; meters left out by coverage per year: 2018: SFH20, SFH20_HP, SFH21, SFH21_HP, SFH23, SFH23_HP, SFH24, SFH24_HP, SFH35, SFH35_HP, SFH38, SFH38_HP, SFH39, SFH39_HP, SFH40, SFH40_HP, SFH7, SFH7_HP; 2019: SFH17, SFH17_HP, SFH24, SFH24_HP, SFH25, SFH25_HP, SFH37, SFH37_HP, SFH40, SFH40_HP, SFH6, SFH6_HP.
- Split precovid: homes SFH3, SFH4, SFH5, SFH8, SFH9, SFH10, SFH11, SFH12, SFH13, SFH14, SFH15, SFH16, SFH17, SFH18, SFH19, SFH22, SFH25, SFH26, SFH27, SFH28, SFH29, SFH30, SFH31, SFH32, SFH33, SFH34, SFH36; PV homes (household P net of PV) SFH13, SFH15, SFH26, SFH33; meters left out by coverage per year: 2018: SFH20, SFH20_HP, SFH21, SFH21_HP, SFH23, SFH23_HP, SFH24, SFH24_HP, SFH35, SFH35_HP, SFH38, SFH38_HP, SFH39, SFH39_HP, SFH40, SFH40_HP, SFH7, SFH7_HP; 2019: SFH24, SFH24_HP, SFH37, SFH37_HP, SFH6, SFH6_HP.

## Verdict

A model beats pwcf only if, at the matched level, its test success is at least pwcf's and its mean margin is strictly smaller (pooled over the target's series).

| target | horizon min | interval min | window | pwcf success | pwcf margin | statement |
|---|---|---|---|---|---|---|
| transformer | 15 | 15 | main | 0.998 | 34.35 | pwcf_conformal beats pwcf |
| transformer | 15 | 15 | precovid | 0.9999 | 45.36 | no model beats pwcf |
| home_total | 15 | 15 | main | 0.986 | 1.766 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| home_total | 15 | 15 | precovid | 0.9883 | 2.474 | no model beats pwcf |
| home_household | 15 | 15 | main | 0.9826 | 0.9886 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| home_household | 15 | 15 | precovid | 0.984 | 1.043 | no model beats pwcf |
| heat_pump | 15 | 15 | main | 0.9849 | 1.246 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| heat_pump | 15 | 15 | precovid | 0.9854 | 2.142 | pwcf_conformal beats pwcf |
| transformer | 60 | 15 | main | 0.9937 | 34.32 | no model beats pwcf |
| transformer | 60 | 15 | precovid | 0.999 | 45.25 | no model beats pwcf |
| home_total | 60 | 15 | main | 0.9816 | 1.772 | no model beats pwcf |
| home_total | 60 | 15 | precovid | 0.9846 | 2.479 | pwcf_conformal beats pwcf |
| home_household | 60 | 15 | main | 0.9768 | 0.9936 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| home_household | 60 | 15 | precovid | 0.9782 | 1.048 | gbm_quantile beats pwcf |
| heat_pump | 60 | 15 | main | 0.9809 | 1.251 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| heat_pump | 60 | 15 | precovid | 0.9823 | 2.147 | pwcf_conformal beats pwcf |
| transformer | 1440 | 15 | main | 0.9799 | 34.29 | gbm_quantile_perfect_weather beats pwcf |
| transformer | 1440 | 15 | precovid | 0.9914 | 45.57 | pwcf_conformal beats pwcf |
| home_total | 1440 | 15 | main | 0.9803 | 1.769 | no model beats pwcf |
| home_total | 1440 | 15 | precovid | 0.9836 | 2.483 | gbm_quantile, gbm_quantile_perfect_weather, pwcf_conformal beat pwcf |
| home_household | 1440 | 15 | main | 0.975 | 0.9939 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| home_household | 1440 | 15 | precovid | 0.9749 | 1.048 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| heat_pump | 1440 | 15 | main | 0.9792 | 1.248 | no model beats pwcf |
| heat_pump | 1440 | 15 | precovid | 0.9835 | 2.151 | pwcf_conformal beats pwcf |

## Wins

Every win of the verdict. Series wins: series where the winner alone has success at least and margin below pwcf's. Marginal: fewer than half the series, or a margin gain under 1 % of pwcf's.

| target | window | horizon min | winner | series wins | success vs pwcf | margin vs pwcf | win |
|---|---|---|---|---|---|---|---|
| transformer | main | 15 | pwcf_conformal | 1 of 1 | 0.998 vs 0.998 | 34.33 vs 34.35 | marginal (small margin gain) |
| home_total | main | 15 | gbm_quantile | 12 of 25 | 0.9884 vs 0.986 | 1.586 vs 1.766 | marginal (few series) |
| home_total | main | 15 | gbm_quantile_perfect_weather (upper bound) | 13 of 25 | 0.9882 vs 0.986 | 1.571 vs 1.766 | clear |
| home_household | main | 15 | gbm_quantile | 17 of 25 | 0.9854 vs 0.9826 | 0.6936 vs 0.9886 | clear |
| home_household | main | 15 | gbm_quantile_perfect_weather (upper bound) | 16 of 25 | 0.9855 vs 0.9826 | 0.6945 vs 0.9886 | clear |
| heat_pump | main | 15 | gbm_quantile | 15 of 25 | 0.9886 vs 0.9849 | 0.9426 vs 1.246 | clear |
| heat_pump | main | 15 | gbm_quantile_perfect_weather (upper bound) | 13 of 25 | 0.9883 vs 0.9849 | 0.945 vs 1.246 | clear |
| heat_pump | precovid | 15 | pwcf_conformal | 25 of 25 | 0.9854 vs 0.9854 | 2.142 vs 2.142 | marginal (small margin gain) |
| home_total | precovid | 60 | pwcf_conformal | 25 of 25 | 0.9846 vs 0.9846 | 2.478 vs 2.479 | marginal (small margin gain) |
| home_household | main | 60 | gbm_quantile | 9 of 25 | 0.9788 vs 0.9768 | 0.8754 vs 0.9936 | marginal (few series) |
| home_household | main | 60 | gbm_quantile_perfect_weather (upper bound) | 11 of 25 | 0.9788 vs 0.9768 | 0.8516 vs 0.9936 | marginal (few series) |
| home_household | precovid | 60 | gbm_quantile | 9 of 25 | 0.9785 vs 0.9782 | 0.8792 vs 1.048 | marginal (few series) |
| heat_pump | main | 60 | gbm_quantile | 7 of 25 | 0.986 vs 0.9809 | 1.196 vs 1.251 | marginal (few series) |
| heat_pump | main | 60 | gbm_quantile_perfect_weather (upper bound) | 9 of 25 | 0.9852 vs 0.9809 | 1.167 vs 1.251 | marginal (few series) |
| heat_pump | precovid | 60 | pwcf_conformal | 25 of 25 | 0.9823 vs 0.9823 | 2.147 vs 2.147 | marginal (small margin gain) |
| transformer | main | 1440 | gbm_quantile_perfect_weather (upper bound) | 1 of 1 | 0.9988 vs 0.9799 | 33.81 vs 34.29 | clear |
| transformer | precovid | 1440 | pwcf_conformal | 1 of 1 | 0.9914 vs 0.9914 | 45.56 vs 45.57 | marginal (small margin gain) |
| home_total | precovid | 1440 | gbm_quantile | 3 of 25 | 0.9844 vs 0.9836 | 2.464 vs 2.483 | marginal (few series) |
| home_total | precovid | 1440 | gbm_quantile_perfect_weather (upper bound) | 2 of 25 | 0.984 vs 0.9836 | 2.465 vs 2.483 | marginal (few series) |
| home_total | precovid | 1440 | pwcf_conformal | 25 of 25 | 0.9836 vs 0.9836 | 2.482 vs 2.483 | marginal (small margin gain) |
| home_household | main | 1440 | gbm_quantile | 7 of 25 | 0.9756 vs 0.975 | 0.9182 vs 0.9939 | marginal (few series) |
| home_household | main | 1440 | gbm_quantile_perfect_weather (upper bound) | 8 of 25 | 0.975 vs 0.975 | 0.9223 vs 0.9939 | marginal (few series) |
| home_household | precovid | 1440 | gbm_quantile | 11 of 25 | 0.9766 vs 0.9749 | 0.9671 vs 1.048 | marginal (few series) |
| home_household | precovid | 1440 | gbm_quantile_perfect_weather (upper bound) | 10 of 25 | 0.9769 vs 0.9749 | 0.978 vs 1.048 | marginal (few series) |
| heat_pump | precovid | 1440 | pwcf_conformal | 25 of 25 | 0.9835 vs 0.9835 | 2.151 vs 2.151 | marginal (small margin gain) |

## Window main

| target | horizon min | interval min | model | level | success | margin | pinball | CRPS | offset | MAE | RMSE | events | recall | precision | early | late | missed | onset unknown | median lead min | false alarms per 30 d | feeder wins |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| heat_pump | 15 | 15 | persistence | point | - | - | - | - | - | 0.2551 | 0.6103 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.3047 | 0.728 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf | matched | 0.9849 | 1.246 | 0.02356 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | slot_extreme_28d | matched | 0.9587 | 1.143 | 0.0355 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| heat_pump | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.2094 | 0.4342 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.98 | 0.9792 | 0.8907 | 0.02359 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.95 | 0.9418 | 0.6156 | 0.04348 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | matched | 0.9886 | 0.9426 | 0.01745 | n/a | 0.05253 | - | - | - | - | - | - | - | - | - | - | - | 15 of 25 |
| heat_pump | 15 | 15 | gbm_conformal | 0.98 | 0.9899 | 1.621 | 0.03933 | 0.2151 | 1.603 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | 0.95 | 0.975 | 1.19 | 0.07317 | 0.2151 | 1.165 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | matched | 0.9935 | 1.828 | 0.02918 | 0.2151 | 1.811 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| heat_pump | 15 | 15 | pwcf_conformal | 0.98 | 0.8678 | 1.126 | 0.04352 | 0.7542 | -0.1342 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | 0.95 | 0.7363 | 0.8665 | 0.1278 | 0.7542 | -0.4616 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | matched | 0.9846 | 1.246 | 0.02356 | 0.7542 | -0.0002524 | - | - | - | - | - | - | - | - | - | - | - | 15 of 25 |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9786 | 0.8941 | 0.02375 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9464 | 0.6137 | 0.04341 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9883 | 0.945 | 0.01757 | n/a | 0.0516 | - | - | - | - | - | - | - | - | - | - | - | 13 of 25 |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9898 | 1.627 | 0.03929 | 0.2169 | 1.608 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9753 | 1.196 | 0.07329 | 0.2169 | 1.17 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9934 | 1.83 | 0.02906 | 0.2169 | 1.812 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| heat_pump | 60 | 15 | persistence | point | - | - | - | - | - | 0.2882 | 0.7125 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.3047 | 0.7278 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf (beyond definition) | matched | 0.9809 | 1.251 | 0.03132 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | slot_extreme_28d | matched | 0.9587 | 1.143 | 0.03836 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| heat_pump | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.2528 | 0.5075 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.98 | 0.9774 | 1.149 | 0.03401 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.95 | 0.9465 | 0.7039 | 0.05746 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | matched | 0.986 | 1.196 | 0.02905 | n/a | 0.04773 | - | - | - | - | - | - | - | - | - | - | - | 7 of 25 |
| heat_pump | 60 | 15 | gbm_conformal | 0.98 | 0.9871 | 1.87 | 0.04737 | 0.2534 | 1.851 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | 0.95 | 0.9737 | 1.434 | 0.08954 | 0.2534 | 1.406 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | matched | 0.9901 | 1.99 | 0.03976 | 0.2534 | 1.972 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| heat_pump | 60 | 15 | pwcf_conformal | 0.98 | 0.8736 | 1.168 | 0.04373 | 0.7624 | -0.09248 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | 0.95 | 0.7374 | 0.8742 | 0.1321 | 0.7624 | -0.4581 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | matched | 0.9809 | 1.251 | 0.03132 | 0.7624 | -1.108e-05 | - | - | - | - | - | - | - | - | - | - | - | 21 of 25 |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9771 | 1.122 | 0.03387 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9498 | 0.7094 | 0.0576 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9852 | 1.167 | 0.02899 | n/a | 0.04606 | - | - | - | - | - | - | - | - | - | - | - | 9 of 25 |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9871 | 1.877 | 0.04743 | 0.2524 | 1.856 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9738 | 1.433 | 0.08948 | 0.2524 | 1.403 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.99 | 1.99 | 0.03976 | 0.2524 | 1.97 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| heat_pump | 1440 | 15 | persistence | point | - | - | - | - | - | 0.2848 | 0.7018 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.3041 | 0.7269 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf (beyond definition) | matched | 0.9792 | 1.248 | 0.03013 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | slot_extreme_28d | matched | 0.9587 | 1.141 | 0.03671 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 3 of 25 |
| heat_pump | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.2679 | 0.5229 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.98 | 0.9797 | 1.25 | 0.03731 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.95 | 0.9512 | 0.7737 | 0.06202 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | matched | 0.9854 | 1.284 | 0.03001 | n/a | 0.03374 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| heat_pump | 1440 | 15 | gbm_conformal | 0.98 | 0.987 | 1.904 | 0.04865 | 0.2625 | 1.875 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | 0.95 | 0.9735 | 1.469 | 0.09193 | 0.2625 | 1.432 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | matched | 0.9914 | 2.077 | 0.03818 | 0.2625 | 2.05 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.98 | 0.8698 | 1.144 | 0.04697 | 0.7669 | -0.1158 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.95 | 0.7347 | 0.8664 | 0.1343 | 0.7669 | -0.4644 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | matched | 0.9792 | 1.248 | 0.03013 | 0.7669 | -3.706e-05 | - | - | - | - | - | - | - | - | - | - | - | 19 of 25 |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9797 | 1.263 | 0.03652 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9497 | 0.7619 | 0.06042 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9846 | 1.276 | 0.02917 | n/a | 0.013 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9868 | 1.88 | 0.0481 | 0.2633 | 1.847 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9733 | 1.438 | 0.09051 | 0.2633 | 1.396 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9914 | 2.065 | 0.03782 | 0.2633 | 2.034 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 15 | 15 | persistence | point | - | - | - | - | - | 0.1318 | 0.3355 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.2247 | 0.4983 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf | matched | 0.9826 | 0.9886 | 0.02492 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | slot_extreme_28d | matched | 0.9636 | 0.9041 | 0.02757 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.1278 | 0.2899 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.98 | 0.9756 | 0.624 | 0.02014 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.95 | 0.9434 | 0.3548 | 0.03416 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | matched | 0.9854 | 0.6936 | 0.01769 | n/a | 0.07086 | - | - | - | - | - | - | - | - | - | - | - | 17 of 25 |
| home_household | 15 | 15 | gbm_conformal | 0.98 | 0.9819 | 0.9955 | 0.02971 | 0.1091 | 0.9846 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | 0.95 | 0.9521 | 0.4129 | 0.04746 | 0.1091 | 0.3838 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | matched | 0.9856 | 1.134 | 0.02594 | 0.1091 | 1.125 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 15 | 15 | pwcf_conformal | 0.98 | 0.9797 | 0.9137 | 0.02856 | 0.2949 | -0.07634 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | 0.95 | 0.9631 | 0.7317 | 0.05115 | 0.2949 | -0.2631 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | matched | 0.9826 | 0.9884 | 0.02492 | 0.2949 | -0.0001391 | - | - | - | - | - | - | - | - | - | - | - | 22 of 25 |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9767 | 0.6221 | 0.02021 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9447 | 0.3479 | 0.03429 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9855 | 0.6945 | 0.01779 | n/a | 0.07369 | - | - | - | - | - | - | - | - | - | - | - | 16 of 25 |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9822 | 1.009 | 0.0298 | 0.1089 | 0.9987 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9521 | 0.4144 | 0.04753 | 0.1089 | 0.3861 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.986 | 1.152 | 0.02604 | 0.1089 | 1.144 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| home_household | 60 | 15 | persistence | point | - | - | - | - | - | 0.2036 | 0.4631 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.2247 | 0.4983 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf (beyond definition) | matched | 0.9768 | 0.9936 | 0.03469 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | slot_extreme_28d | matched | 0.9636 | 0.9042 | 0.03285 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.1678 | 0.3468 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.98 | 0.9763 | 0.8679 | 0.0261 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.95 | 0.9429 | 0.5116 | 0.04602 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | matched | 0.9788 | 0.8754 | 0.02791 | n/a | 0.007679 | - | - | - | - | - | - | - | - | - | - | - | 9 of 25 |
| home_household | 60 | 15 | gbm_conformal | 0.98 | 0.9822 | 1.289 | 0.03606 | 0.1383 | 1.281 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | 0.95 | 0.9523 | 0.5973 | 0.0607 | 0.1383 | 0.5675 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | matched | 0.9801 | 1.218 | 0.03852 | 0.1383 | 1.209 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 60 | 15 | pwcf_conformal | 0.98 | 0.9787 | 1.044 | 0.03251 | 0.3133 | 0.05128 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | 0.95 | 0.9615 | 0.7677 | 0.05719 | 0.3133 | -0.2328 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | matched | 0.9768 | 0.9935 | 0.03469 | 0.3133 | -0.000112 | - | - | - | - | - | - | - | - | - | - | - | 22 of 25 |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9758 | 0.843 | 0.02607 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.943 | 0.5071 | 0.04615 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9788 | 0.8516 | 0.02782 | n/a | 0.008823 | - | - | - | - | - | - | - | - | - | - | - | 11 of 25 |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9819 | 1.282 | 0.03608 | 0.1384 | 1.276 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9522 | 0.5993 | 0.06084 | 0.1384 | 0.5706 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9799 | 1.213 | 0.03855 | 0.1384 | 1.205 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 1440 | 15 | persistence | point | - | - | - | - | - | 0.2189 | 0.4906 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.225 | 0.4992 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf (beyond definition) | matched | 0.975 | 0.9939 | 0.03916 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | slot_extreme_28d | matched | 0.9635 | 0.9032 | 0.03527 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.1763 | 0.3616 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.98 | 0.9756 | 0.9183 | 0.02848 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.95 | 0.9436 | 0.5339 | 0.05011 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | matched | 0.9756 | 0.9182 | 0.03256 | n/a | -0.0001007 | - | - | - | - | - | - | - | - | - | - | - | 7 of 25 |
| home_household | 1440 | 15 | gbm_conformal | 0.98 | 0.9819 | 1.336 | 0.03756 | 0.1439 | 1.33 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | 0.95 | 0.9521 | 0.6346 | 0.06364 | 0.1439 | 0.6063 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | matched | 0.9775 | 1.192 | 0.04289 | 0.1439 | 1.183 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 1440 | 15 | pwcf_conformal | 0.98 | 0.9799 | 1.128 | 0.03443 | 0.3213 | 0.1374 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | 0.95 | 0.962 | 0.7856 | 0.05989 | 0.3213 | -0.2147 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | matched | 0.975 | 0.9937 | 0.03916 | 0.3213 | -0.0001564 | - | - | - | - | - | - | - | - | - | - | - | 23 of 25 |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9763 | 0.9266 | 0.02815 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9448 | 0.5441 | 0.04958 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.975 | 0.9223 | 0.03227 | n/a | -0.004474 | - | - | - | - | - | - | - | - | - | - | - | 8 of 25 |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9821 | 1.342 | 0.03726 | 0.1429 | 1.335 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9521 | 0.6302 | 0.06325 | 0.1429 | 0.6009 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9775 | 1.19 | 0.04257 | 0.1429 | 1.18 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 15 | 15 | persistence | point | - | - | - | - | - | 0.3552 | 0.6965 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.4754 | 0.8895 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf | matched | 0.986 | 1.766 | 0.02704 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | slot_extreme_28d | matched | 0.9617 | 1.613 | 0.04106 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.3222 | 0.5604 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.98 | 0.9796 | 1.39 | 0.03728 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.95 | 0.9441 | 0.9015 | 0.06801 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | matched | 0.9884 | 1.586 | 0.02339 | n/a | 0.1992 | - | - | - | - | - | - | - | - | - | - | - | 12 of 25 |
| home_total | 15 | 15 | gbm_conformal | 0.98 | 0.9885 | 1.939 | 0.04775 | 0.2898 | 1.917 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | 0.95 | 0.9709 | 1.435 | 0.08979 | 0.2898 | 1.403 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | matched | 0.9943 | 2.434 | 0.03079 | 0.2898 | 2.416 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| home_total | 15 | 15 | pwcf_conformal | 0.98 | 0.9761 | 1.522 | 0.04321 | 0.6635 | -0.2489 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | 0.95 | 0.8808 | 1.12 | 0.09294 | 0.6635 | -0.6766 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | matched | 0.986 | 1.765 | 0.02704 | 0.6635 | -0.0006503 | - | - | - | - | - | - | - | - | - | - | - | 21 of 25 |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9788 | 1.365 | 0.0372 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9449 | 0.8954 | 0.0679 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9882 | 1.571 | 0.02342 | n/a | 0.2088 | - | - | - | - | - | - | - | - | - | - | - | 13 of 25 |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9884 | 1.939 | 0.04754 | 0.2894 | 1.917 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9709 | 1.438 | 0.08968 | 0.2894 | 1.406 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9944 | 2.425 | 0.03058 | 0.2894 | 2.408 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| home_total | 60 | 15 | persistence | point | - | - | - | - | - | 0.4426 | 0.8531 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.4753 | 0.8894 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf (beyond definition) | matched | 0.9816 | 1.772 | 0.03725 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | slot_extreme_28d | matched | 0.9617 | 1.613 | 0.04562 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.3693 | 0.6249 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.98 | 0.9792 | 1.646 | 0.04702 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.95 | 0.9476 | 1.06 | 0.08367 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | matched | 0.9853 | 1.8 | 0.03572 | n/a | 0.1563 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| home_total | 60 | 15 | gbm_conformal | 0.98 | 0.9885 | 2.199 | 0.05533 | 0.3162 | 2.176 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | 0.95 | 0.9684 | 1.595 | 0.1026 | 0.3162 | 1.559 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | matched | 0.993 | 2.57 | 0.04265 | 0.3162 | 2.55 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 60 | 15 | pwcf_conformal | 0.98 | 0.9748 | 1.592 | 0.04909 | 0.6796 | -0.1841 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | 0.95 | 0.8857 | 1.155 | 0.09945 | 0.6796 | -0.6472 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | matched | 0.9816 | 1.772 | 0.03725 | 0.6796 | -9.757e-05 | - | - | - | - | - | - | - | - | - | - | - | 24 of 25 |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9791 | 1.634 | 0.047 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.947 | 1.059 | 0.08392 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.985 | 1.781 | 0.03578 | n/a | 0.1488 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9883 | 2.183 | 0.05514 | 0.316 | 2.159 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9682 | 1.589 | 0.1024 | 0.316 | 1.554 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9929 | 2.56 | 0.04256 | 0.316 | 2.54 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 1440 | 15 | persistence | point | - | - | - | - | - | 0.4534 | 0.8626 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.4753 | 0.8891 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf (beyond definition) | matched | 0.9803 | 1.769 | 0.04039 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | slot_extreme_28d | matched | 0.9615 | 1.611 | 0.04726 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.3889 | 0.6448 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.98 | 0.9807 | 1.761 | 0.04991 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.95 | 0.9519 | 1.144 | 0.08791 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | matched | 0.9844 | 1.85 | 0.03954 | n/a | 0.09052 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| home_total | 1440 | 15 | gbm_conformal | 0.98 | 0.9885 | 2.263 | 0.05726 | 0.326 | 2.228 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | 0.95 | 0.9681 | 1.631 | 0.1055 | 0.326 | 1.583 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | matched | 0.9922 | 2.599 | 0.04589 | 0.326 | 2.568 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 1440 | 15 | pwcf_conformal | 0.98 | 0.974 | 1.6 | 0.05099 | 0.6892 | -0.1733 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | 0.95 | 0.8865 | 1.162 | 0.1016 | 0.6892 | -0.6373 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | matched | 0.9803 | 1.769 | 0.04039 | 0.6892 | -0.0002434 | - | - | - | - | - | - | - | - | - | - | - | 23 of 25 |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9813 | 1.782 | 0.04947 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9524 | 1.136 | 0.08695 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9839 | 1.836 | 0.03908 | n/a | 0.05564 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9882 | 2.217 | 0.0563 | 0.3261 | 2.181 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9675 | 1.598 | 0.1039 | 0.3261 | 1.55 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9921 | 2.543 | 0.04508 | 0.3261 | 2.511 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| transformer | 15 | 15 | persistence | point | - | - | - | - | - | 5.723 | 7.871 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | n/a (0 early) | 0.4587 | - |
| transformer | 15 | 15 | seasonal_week | point | - | - | - | - | - | 15.23 | 21.09 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | n/a (0 early) | 0.344 | - |
| transformer | 15 | 15 | pwcf | matched | 0.998 | 34.35 | 0.0174 | n/a | - | - | - | 4 | 1 | 0.007752 | 4 | 0 | 0 | 0 | 15 | 5.733 | - |
| transformer | 15 | 15 | slot_extreme_28d | matched | 0.9339 | 27.26 | 0.4201 | n/a | - | - | - | 4 | 0.25 | 0.02 | 1 | 0 | 3 | 0 | 15 | 5.619 | 0 of 1 |
| transformer | 15 | 15 | gbm_point | point | - | - | - | - | - | 6.3 | 8.865 | 4 | 0 | n/a (0 warnings) | 0 | 0 | 4 | 0 | n/a (0 early) | 0 | - |
| transformer | 15 | 15 | gbm_quantile | 0.98 | 0.9761 | 16.14 | 0.4019 | n/a | - | - | - | 4 | 1 | 0.02516 | 4 | 0 | 0 | 0 | 15 | 3.096 | - |
| transformer | 15 | 15 | gbm_quantile | 0.95 | 0.9477 | 13.1 | 0.8209 | n/a | - | - | - | 4 | 1 | 0.04819 | 4 | 0 | 0 | 0 | 15 | 1.72 | - |
| transformer | 15 | 15 | gbm_quantile | matched | 0.9999 | 36.8 | 0.008841 | n/a | 20.74 | - | - | 4 | 1 | 0.003339 | 4 | 0 | 0 | 0 | 15 | 12.73 | 0 of 1 |
| transformer | 15 | 15 | gbm_conformal | 0.98 | 0.9955 | 22.97 | 0.4781 | 4.958 | 20.78 | - | - | 4 | 1 | 0.02667 | 4 | 0 | 0 | 0 | 15 | 4.243 | - |
| transformer | 15 | 15 | gbm_conformal | 0.95 | 0.9837 | 17.53 | 0.9429 | 4.958 | 15.3 | - | - | 4 | 1 | 0.05797 | 4 | 0 | 0 | 0 | 15 | 1.261 | - |
| transformer | 15 | 15 | gbm_conformal | matched | 0.9999 | 43.08 | 0.009984 | 4.958 | 40.92 | - | - | 4 | 1 | 0.003728 | 4 | 0 | 0 | 0 | 15 | 11.7 | 0 of 1 |
| transformer | 15 | 15 | pwcf_conformal | 0.98 | 0.7978 | 13.64 | 1.305 | 14.18 | -21.75 | - | - | 4 | 0.75 | 0.06818 | 3 | 0 | 1 | 0 | 15 | 0.5733 | - |
| transformer | 15 | 15 | pwcf_conformal | 0.95 | 0.6173 | 9.622 | 3.061 | 14.18 | -27.43 | - | - | 4 | 0.25 | 0.07692 | 1 | 0 | 3 | 0 | 15 | 0.344 | - |
| transformer | 15 | 15 | pwcf_conformal | matched | 0.998 | 34.33 | 0.01743 | 14.18 | -0.01271 | - | - | 4 | 1 | 0.007752 | 4 | 0 | 0 | 0 | 15 | 5.733 | 1 of 1 |
| transformer | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.977 | 16.18 | 0.3985 | n/a | - | - | - | 4 | 1 | 0.02469 | 4 | 0 | 0 | 0 | 15 | 3.787 | - |
| transformer | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9462 | 12.93 | 0.8172 | n/a | - | - | - | 4 | 1 | 0.04762 | 4 | 0 | 0 | 0 | 15 | 1.721 | - |
| transformer | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 1 | 44.64 | 0.01022 | n/a | 28.53 | - | - | 4 | 1 | 0.002225 | 4 | 0 | 0 | 0 | 15 | 18.82 | 0 of 1 |
| transformer | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9956 | 23.02 | 0.4788 | 4.962 | 20.79 | - | - | 4 | 1 | 0.02649 | 4 | 0 | 0 | 0 | 15 | 3.787 | - |
| transformer | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9839 | 17.6 | 0.9448 | 4.962 | 15.31 | - | - | 4 | 1 | 0.0597 | 4 | 0 | 0 | 0 | 15 | 1.607 | - |
| transformer | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 1 | 49.52 | 0.01134 | 4.962 | 47.31 | - | - | 4 | 1 | 0.002503 | 4 | 0 | 0 | 0 | 15 | 14.57 | 0 of 1 |
| transformer | 60 | 15 | persistence | point | - | - | - | - | - | 9.006 | 12.13 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | n/a (0 early) | 0.4587 | - |
| transformer | 60 | 15 | seasonal_week | point | - | - | - | - | - | 15.23 | 21.09 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | n/a (0 early) | 0.344 | - |
| transformer | 60 | 15 | pwcf (beyond definition) | matched | 0.9937 | 34.32 | 0.05121 | n/a | - | - | - | 4 | 1 | 0.008214 | 4 | 0 | 0 | 0 | 60 | 4.816 | - |
| transformer | 60 | 15 | slot_extreme_28d | matched | 0.9337 | 27.26 | 0.431 | n/a | - | - | - | 4 | 0.25 | 0.02 | 1 | 0 | 3 | 0 | 60 | 5.619 | 0 of 1 |
| transformer | 60 | 15 | gbm_point | point | - | - | - | - | - | 8.081 | 11.17 | 4 | 0 | n/a (0 warnings) | 0 | 0 | 4 | 0 | n/a (0 early) | 0 | - |
| transformer | 60 | 15 | gbm_quantile | 0.98 | 0.9643 | 19.07 | 0.5228 | n/a | - | - | - | 4 | 0.75 | 0.01911 | 3 | 0 | 1 | 0 | 60 | 3.325 | - |
| transformer | 60 | 15 | gbm_quantile | 0.95 | 0.932 | 15.53 | 1.051 | n/a | - | - | - | 4 | 0.75 | 0.03297 | 3 | 0 | 1 | 0 | 60 | 1.72 | - |
| transformer | 60 | 15 | gbm_quantile | matched | 0.9996 | 36.94 | 0.02357 | n/a | 18.01 | - | - | 4 | 1 | 0.00367 | 4 | 0 | 0 | 0 | 60 | 13.99 | 0 of 1 |
| transformer | 60 | 15 | gbm_conformal | 0.98 | 0.9928 | 26.39 | 0.5627 | 6.253 | 23.61 | - | - | 4 | 1 | 0.0181 | 4 | 0 | 0 | 0 | 60 | 3.211 | - |
| transformer | 60 | 15 | gbm_conformal | 0.95 | 0.9769 | 20.55 | 1.14 | 6.253 | 17.68 | - | - | 4 | 0.75 | 0.04348 | 3 | 0 | 1 | 0 | 60 | 0.688 | - |
| transformer | 60 | 15 | gbm_conformal | matched | 0.9999 | 46.74 | 0.02794 | 6.253 | 43.99 | - | - | 4 | 1 | 0.003082 | 4 | 0 | 0 | 0 | 60 | 12.04 | 0 of 1 |
| transformer | 60 | 15 | pwcf_conformal | 0.98 | 0.8404 | 15.96 | 1.301 | 14.67 | -19.33 | - | - | 4 | 0.75 | 0.04348 | 3 | 0 | 1 | 0 | 60 | 0.5733 | - |
| transformer | 60 | 15 | pwcf_conformal | 0.95 | 0.6582 | 11.05 | 3.023 | 14.67 | -25.84 | - | - | 4 | 0.25 | 0.03448 | 1 | 0 | 3 | 0 | 60 | 0.688 | - |
| transformer | 60 | 15 | pwcf_conformal | matched | 0.9936 | 34.22 | 0.05179 | 14.67 | -0.0997 | - | - | 4 | 1 | 0.008247 | 4 | 0 | 0 | 0 | 60 | 4.931 | 0 of 1 |
| transformer | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9681 | 19.16 | 0.5041 | n/a | - | - | - | 4 | 1 | 0.02186 | 4 | 0 | 0 | 0 | 60 | 4.708 | - |
| transformer | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9378 | 15.58 | 1.02 | n/a | - | - | - | 4 | 0.75 | 0.03333 | 3 | 0 | 1 | 0 | 60 | 1.493 | - |
| transformer | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9997 | 37.39 | 0.02324 | n/a | 18.35 | - | - | 4 | 1 | 0.0035 | 4 | 0 | 0 | 0 | 60 | 14.58 | 0 of 1 |
| transformer | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9936 | 25.73 | 0.546 | 6.115 | 22.61 | - | - | 4 | 1 | 0.02041 | 4 | 0 | 0 | 0 | 60 | 3.675 | - |
| transformer | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9787 | 20.14 | 1.105 | 6.115 | 16.95 | - | - | 4 | 1 | 0.0597 | 4 | 0 | 0 | 0 | 60 | 1.263 | - |
| transformer | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9998 | 45.63 | 0.02692 | 6.115 | 42.53 | - | - | 4 | 1 | 0.003123 | 4 | 0 | 0 | 0 | 60 | 12.29 | 0 of 1 |
| transformer | 1440 | 15 | persistence | point | - | - | - | - | - | 10.8 | 15.49 | 4 | 0.25 | 0.25 | 1 | 0 | 3 | 0 | 1440 | 0.3453 | - |
| transformer | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 15.29 | 21.18 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | n/a (0 early) | 0.3453 | - |
| transformer | 1440 | 15 | pwcf (beyond definition) | matched | 0.9799 | 34.29 | 0.289 | n/a | - | - | - | 4 | 1 | 0.007752 | 4 | 0 | 0 | 0 | 1440 | 5.639 | - |
| transformer | 1440 | 15 | slot_extreme_28d | matched | 0.934 | 27.14 | 0.5347 | n/a | - | - | - | 4 | 0.25 | 0.02 | 1 | 0 | 3 | 0 | 1440 | 5.639 | 0 of 1 |
| transformer | 1440 | 15 | gbm_point | point | - | - | - | - | - | 10.8 | 14.99 | 4 | 0 | n/a (0 warnings) | 0 | 0 | 4 | 0 | n/a (0 early) | 0 | - |
| transformer | 1440 | 15 | gbm_quantile | 0.98 | 0.9785 | 25.34 | 0.6127 | n/a | - | - | - | 4 | 0.5 | 0.007273 | 2 | 0 | 2 | 0 | 1440 | 4.604 | - |
| transformer | 1440 | 15 | gbm_quantile | 0.95 | 0.9435 | 20.34 | 1.295 | n/a | - | - | - | 4 | 0.25 | 0.01538 | 1 | 0 | 3 | 0 | 1440 | 1.841 | - |
| transformer | 1440 | 15 | gbm_quantile | matched | 0.999 | 42.26 | 0.1961 | n/a | 17.03 | - | - | 4 | 1 | 0.003381 | 4 | 0 | 0 | 0 | 1440 | 15.19 | 0 of 1 |
| transformer | 1440 | 15 | gbm_conformal | 0.98 | 0.9978 | 44.08 | 0.893 | 8.631 | 40.4 | - | - | 4 | 1 | 0.005355 | 4 | 0 | 0 | 0 | 1440 | 8.286 | - |
| transformer | 1440 | 15 | gbm_conformal | 0.95 | 0.9889 | 32.97 | 1.72 | 8.631 | 29.22 | - | - | 4 | 0.75 | 0.009646 | 3 | 0 | 1 | 0 | 1440 | 5.064 | - |
| transformer | 1440 | 15 | gbm_conformal | matched | 1 | 59.12 | 0.267 | 8.631 | 55.45 | - | - | 4 | 1 | 0.001918 | 4 | 0 | 0 | 0 | 1440 | 15.19 | 0 of 1 |
| transformer | 1440 | 15 | pwcf_conformal | 0.98 | 0.9112 | 22.04 | 1.164 | 15.61 | -12.85 | - | - | 4 | 0.25 | 0.007576 | 1 | 0 | 3 | 0 | 1440 | 2.072 | - |
| transformer | 1440 | 15 | pwcf_conformal | 0.95 | 0.7703 | 15.17 | 2.603 | 15.61 | -20.92 | - | - | 4 | 0.25 | 0.02083 | 1 | 0 | 3 | 0 | 1440 | 0.6905 | - |
| transformer | 1440 | 15 | pwcf_conformal | matched | 0.9781 | 33.7 | 0.2989 | 15.61 | -0.5957 | - | - | 4 | 1 | 0.008147 | 4 | 0 | 0 | 0 | 1440 | 5.409 | 0 of 1 |
| transformer | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9846 | 23.27 | 0.5235 | n/a | - | - | - | 4 | 1 | 0.01375 | 4 | 0 | 0 | 0 | 1440 | 5.594 | - |
| transformer | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.966 | 19.11 | 1.088 | n/a | - | - | - | 4 | 0.5 | 0.02083 | 2 | 0 | 2 | 0 | 1440 | 1.748 | - |
| transformer | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9988 | 33.81 | 0.1567 | n/a | 10.59 | - | - | 4 | 1 | 0.004963 | 4 | 0 | 0 | 0 | 1440 | 10.84 | 1 of 1 |
| transformer | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9955 | 29.35 | 0.6094 | 6.852 | 23.74 | - | - | 4 | 1 | 0.01587 | 4 | 0 | 0 | 0 | 1440 | 4.195 | - |
| transformer | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9839 | 23.54 | 1.252 | 6.852 | 17.88 | - | - | 4 | 0.75 | 0.03226 | 3 | 0 | 1 | 0 | 1440 | 1.632 | - |
| transformer | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9992 | 37.96 | 0.1752 | 6.852 | 32.37 | - | - | 4 | 1 | 0.006006 | 4 | 0 | 0 | 0 | 1440 | 7.691 | 0 of 1 |

## Window precovid

| target | horizon min | interval min | model | level | success | margin | pinball | CRPS | offset | MAE | RMSE | events | recall | precision | early | late | missed | onset unknown | median lead min | false alarms per 30 d | feeder wins |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| heat_pump | 15 | 15 | persistence | point | - | - | - | - | - | 0.7283 | 1.147 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.7597 | 1.223 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf | matched | 0.9854 | 2.142 | 0.06014 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | slot_extreme_28d | matched | 0.9618 | 1.935 | 0.0697 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| heat_pump | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.5108 | 0.7393 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.98 | 0.982 | 1.736 | 0.04039 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.95 | 0.9572 | 1.394 | 0.08306 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | matched | 0.9821 | 1.736 | 0.04968 | n/a | 5.633e-05 | - | - | - | - | - | - | - | - | - | - | - | 6 of 25 |
| heat_pump | 15 | 15 | gbm_conformal | 0.98 | 0.9686 | 1.548 | 0.05451 | 0.4304 | 1.499 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | 0.95 | 0.8938 | 0.9211 | 0.1091 | 0.4304 | 0.83 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | matched | 0.955 | 1.372 | 0.06494 | 0.4304 | 1.317 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| heat_pump | 15 | 15 | pwcf_conformal | 0.98 | 0.9897 | 2.238 | 0.04941 | 0.8091 | 0.0968 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | 0.95 | 0.9851 | 2.138 | 0.1126 | 0.8091 | -0.004995 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | matched | 0.9854 | 2.142 | 0.06014 | 0.8091 | -8.889e-07 | - | - | - | - | - | - | - | - | - | - | - | 25 of 25 |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.983 | 1.757 | 0.04057 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9576 | 1.421 | 0.08411 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.983 | 1.757 | 0.04997 | n/a | -0.0001183 | - | - | - | - | - | - | - | - | - | - | - | 7 of 25 |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.97 | 1.571 | 0.05459 | 0.4309 | 1.521 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.8948 | 0.9296 | 0.109 | 0.4309 | 0.8371 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9564 | 1.387 | 0.065 | 0.4309 | 1.33 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| heat_pump | 60 | 15 | persistence | point | - | - | - | - | - | 0.7746 | 1.237 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.7597 | 1.223 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf (beyond definition) | matched | 0.9823 | 2.147 | 0.07281 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | slot_extreme_28d | matched | 0.9618 | 1.935 | 0.077 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| heat_pump | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.6061 | 0.8579 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.98 | 0.9821 | 1.946 | 0.04846 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.95 | 0.9558 | 1.512 | 0.09722 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | matched | 0.9821 | 1.945 | 0.06628 | n/a | -0.001178 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| heat_pump | 60 | 15 | gbm_conformal | 0.98 | 0.9812 | 2.092 | 0.0624 | 0.5038 | 2.053 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | 0.95 | 0.9013 | 1.155 | 0.1255 | 0.5038 | 1.066 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | matched | 0.9641 | 1.751 | 0.08033 | 0.5038 | 1.703 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| heat_pump | 60 | 15 | pwcf_conformal | 0.98 | 0.99 | 2.361 | 0.05456 | 0.8148 | 0.217 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | 0.95 | 0.9821 | 2.142 | 0.1171 | 0.8148 | -0.004836 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | matched | 0.9823 | 2.147 | 0.07281 | 0.8148 | -9.99e-07 | - | - | - | - | - | - | - | - | - | - | - | 25 of 25 |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9805 | 1.922 | 0.04853 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9557 | 1.51 | 0.09745 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9804 | 1.922 | 0.06613 | n/a | -0.0007619 | - | - | - | - | - | - | - | - | - | - | - | 3 of 25 |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9814 | 2.088 | 0.06228 | 0.5046 | 2.047 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9017 | 1.155 | 0.1246 | 0.5046 | 1.065 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.965 | 1.749 | 0.0801 | 0.5046 | 1.699 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| heat_pump | 1440 | 15 | persistence | point | - | - | - | - | - | 0.7287 | 1.176 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.7597 | 1.221 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf (beyond definition) | matched | 0.9835 | 2.151 | 0.08238 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | slot_extreme_28d | matched | 0.9621 | 1.935 | 0.08456 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| heat_pump | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.6246 | 0.8806 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.98 | 0.9821 | 2.022 | 0.05239 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.95 | 0.9566 | 1.586 | 0.1029 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | matched | 0.9816 | 2.015 | 0.07889 | n/a | -0.006303 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| heat_pump | 1440 | 15 | gbm_conformal | 0.98 | 0.98 | 2.13 | 0.06523 | 0.5165 | 2.093 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | 0.95 | 0.9047 | 1.217 | 0.1272 | 0.5165 | 1.134 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | matched | 0.9564 | 1.67 | 0.09134 | 0.5165 | 1.618 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.98 | 0.9912 | 2.399 | 0.05604 | 0.8244 | 0.251 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.95 | 0.9832 | 2.147 | 0.1181 | 0.8244 | -0.004651 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | matched | 0.9835 | 2.151 | 0.08238 | 0.8244 | -8.291e-08 | - | - | - | - | - | - | - | - | - | - | - | 25 of 25 |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9821 | 2.053 | 0.05289 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9575 | 1.607 | 0.1033 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9816 | 2.047 | 0.0798 | n/a | -0.006571 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9816 | 2.158 | 0.06415 | 0.5175 | 2.103 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9089 | 1.232 | 0.1238 | 0.5175 | 1.133 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9592 | 1.684 | 0.08946 | 0.5175 | 1.616 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| home_household | 15 | 15 | persistence | point | - | - | - | - | - | 0.1345 | 0.3408 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.2351 | 0.5168 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf | matched | 0.984 | 1.043 | 0.02638 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | slot_extreme_28d | matched | 0.9637 | 0.953 | 0.03038 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.1326 | 0.298 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.98 | 0.9763 | 0.6346 | 0.02074 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.95 | 0.9461 | 0.3607 | 0.03483 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | matched | 0.983 | 0.6749 | 0.01889 | n/a | 0.04102 | - | - | - | - | - | - | - | - | - | - | - | 9 of 25 |
| home_household | 15 | 15 | gbm_conformal | 0.98 | 0.9792 | 0.9446 | 0.03038 | 0.1128 | 0.9318 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | 0.95 | 0.9493 | 0.3926 | 0.04876 | 0.1128 | 0.3609 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | matched | 0.9819 | 1.035 | 0.02756 | 0.1128 | 1.024 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| home_household | 15 | 15 | pwcf_conformal | 0.98 | 0.9802 | 0.9687 | 0.02912 | 0.3019 | -0.07586 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | 0.95 | 0.9387 | 0.758 | 0.05491 | 0.3019 | -0.2945 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | matched | 0.984 | 1.043 | 0.02638 | 0.3019 | -0.0002289 | - | - | - | - | - | - | - | - | - | - | - | 23 of 25 |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9767 | 0.6383 | 0.02081 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9471 | 0.3703 | 0.03509 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9826 | 0.6708 | 0.01896 | n/a | 0.03319 | - | - | - | - | - | - | - | - | - | - | - | 9 of 25 |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9789 | 0.9388 | 0.03047 | 0.1125 | 0.9267 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.949 | 0.3916 | 0.04895 | 0.1125 | 0.3605 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9818 | 1.032 | 0.02765 | 0.1125 | 1.022 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| home_household | 60 | 15 | persistence | point | - | - | - | - | - | 0.2129 | 0.482 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.2351 | 0.5169 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf (beyond definition) | matched | 0.9782 | 1.048 | 0.0369 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | slot_extreme_28d | matched | 0.9637 | 0.9528 | 0.03625 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.179 | 0.3647 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.98 | 0.9766 | 0.8722 | 0.02731 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.95 | 0.9464 | 0.5348 | 0.0477 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | matched | 0.9785 | 0.8792 | 0.03029 | n/a | 0.007177 | - | - | - | - | - | - | - | - | - | - | - | 9 of 25 |
| home_household | 60 | 15 | gbm_conformal | 0.98 | 0.9791 | 1.245 | 0.03763 | 0.1472 | 1.232 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | 0.95 | 0.9488 | 0.5803 | 0.06371 | 0.1472 | 0.544 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | matched | 0.9758 | 1.142 | 0.04178 | 0.1472 | 1.127 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 60 | 15 | pwcf_conformal | 0.98 | 0.9814 | 1.14 | 0.03332 | 0.3224 | 0.09387 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | 0.95 | 0.9413 | 0.7925 | 0.06062 | 0.3224 | -0.2652 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | matched | 0.9782 | 1.048 | 0.0369 | 0.3224 | -1.391e-05 | - | - | - | - | - | - | - | - | - | - | - | 24 of 25 |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.976 | 0.8831 | 0.02745 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9456 | 0.5423 | 0.04797 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9779 | 0.8903 | 0.03046 | n/a | 0.007393 | - | - | - | - | - | - | - | - | - | - | - | 9 of 25 |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9789 | 1.245 | 0.03787 | 0.1471 | 1.233 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9485 | 0.5818 | 0.06413 | 0.1471 | 0.5454 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9755 | 1.139 | 0.04205 | 0.1471 | 1.124 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 1440 | 15 | persistence | point | - | - | - | - | - | 0.2336 | 0.5185 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.2348 | 0.5162 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf (beyond definition) | matched | 0.9749 | 1.048 | 0.04264 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | slot_extreme_28d | matched | 0.9638 | 0.9524 | 0.03873 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.1909 | 0.3828 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.98 | 0.9763 | 0.9655 | 0.03025 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.95 | 0.9459 | 0.5815 | 0.05337 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | matched | 0.9766 | 0.9671 | 0.03613 | n/a | 0.001628 | - | - | - | - | - | - | - | - | - | - | - | 11 of 25 |
| home_household | 1440 | 15 | gbm_conformal | 0.98 | 0.9789 | 1.306 | 0.03981 | 0.1544 | 1.293 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | 0.95 | 0.9493 | 0.6418 | 0.06754 | 0.1544 | 0.6057 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | matched | 0.9729 | 1.121 | 0.04737 | 0.1544 | 1.104 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_household | 1440 | 15 | pwcf_conformal | 0.98 | 0.9809 | 1.227 | 0.03595 | 0.3337 | 0.1827 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | 0.95 | 0.9419 | 0.8094 | 0.06419 | 0.3337 | -0.2483 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | matched | 0.9749 | 1.048 | 0.04264 | 0.3337 | -0.0001163 | - | - | - | - | - | - | - | - | - | - | - | 24 of 25 |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9772 | 0.9791 | 0.03038 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9483 | 0.5886 | 0.05315 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9769 | 0.978 | 0.03634 | n/a | -0.00115 | - | - | - | - | - | - | - | - | - | - | - | 10 of 25 |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9788 | 1.3 | 0.03966 | 0.1559 | 1.283 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9495 | 0.6381 | 0.06728 | 0.1559 | 0.5974 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.973 | 1.117 | 0.04718 | 0.1559 | 1.096 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 15 | 15 | persistence | point | - | - | - | - | - | 0.7845 | 1.195 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.8653 | 1.329 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf | matched | 0.9883 | 2.474 | 0.05402 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | slot_extreme_28d | matched | 0.963 | 2.234 | 0.06732 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.6179 | 0.8578 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.98 | 0.9795 | 1.991 | 0.04975 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.95 | 0.9518 | 1.526 | 0.09837 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | matched | 0.9875 | 2.176 | 0.0485 | n/a | 0.1879 | - | - | - | - | - | - | - | - | - | - | - | 6 of 25 |
| home_total | 15 | 15 | gbm_conformal | 0.98 | 0.9747 | 1.972 | 0.06158 | 0.5002 | 1.922 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | 0.95 | 0.919 | 1.269 | 0.1181 | 0.5002 | 1.184 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | matched | 0.9758 | 2.006 | 0.05961 | 0.5002 | 1.956 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| home_total | 15 | 15 | pwcf_conformal | 0.98 | 0.9874 | 2.447 | 0.05606 | 0.7953 | -0.02743 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | 0.95 | 0.9682 | 2.04 | 0.1173 | 0.7953 | -0.4432 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | matched | 0.9883 | 2.474 | 0.05402 | 0.7953 | -0.0001043 | - | - | - | - | - | - | - | - | - | - | - | 24 of 25 |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9795 | 1.995 | 0.04987 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9537 | 1.533 | 0.09845 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9869 | 2.166 | 0.04851 | n/a | 0.1739 | - | - | - | - | - | - | - | - | - | - | - | 6 of 25 |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9751 | 1.97 | 0.06149 | 0.4994 | 1.92 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9203 | 1.28 | 0.1174 | 0.4994 | 1.196 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9761 | 2.007 | 0.05951 | 0.4994 | 1.957 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| home_total | 60 | 15 | persistence | point | - | - | - | - | - | 0.8686 | 1.33 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.8653 | 1.329 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf (beyond definition) | matched | 0.9846 | 2.479 | 0.07092 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | slot_extreme_28d | matched | 0.963 | 2.234 | 0.07823 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.674 | 0.9432 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.98 | 0.9817 | 2.26 | 0.05855 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.95 | 0.9542 | 1.679 | 0.1129 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | matched | 0.9833 | 2.305 | 0.06795 | n/a | 0.04522 | - | - | - | - | - | - | - | - | - | - | - | 4 of 25 |
| home_total | 60 | 15 | gbm_conformal | 0.98 | 0.9767 | 2.288 | 0.0695 | 0.5366 | 2.245 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | 0.95 | 0.9288 | 1.501 | 0.1304 | 0.5366 | 1.423 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | matched | 0.9724 | 2.133 | 0.07888 | 0.5366 | 2.086 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 60 | 15 | pwcf_conformal | 0.98 | 0.9883 | 2.629 | 0.06195 | 0.8103 | 0.1528 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | 0.95 | 0.9664 | 2.081 | 0.1241 | 0.8103 | -0.4075 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | matched | 0.9846 | 2.478 | 0.07092 | 0.8103 | -2.743e-05 | - | - | - | - | - | - | - | - | - | - | - | 25 of 25 |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.98 | 2.22 | 0.05848 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9524 | 1.66 | 0.1129 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9831 | 2.3 | 0.06787 | n/a | 0.0812 | - | - | - | - | - | - | - | - | - | - | - | 3 of 25 |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9768 | 2.293 | 0.06952 | 0.5372 | 2.246 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.93 | 1.505 | 0.13 | 0.5372 | 1.425 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9728 | 2.137 | 0.07888 | 0.5372 | 2.087 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 1440 | 15 | persistence | point | - | - | - | - | - | 0.8357 | 1.286 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.8649 | 1.327 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf (beyond definition) | matched | 0.9836 | 2.483 | 0.07869 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | slot_extreme_28d | matched | 0.9632 | 2.233 | 0.08339 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.6926 | 0.9661 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.98 | 0.9813 | 2.364 | 0.0625 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.95 | 0.9541 | 1.733 | 0.1183 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | matched | 0.9844 | 2.464 | 0.07861 | n/a | 0.1024 | - | - | - | - | - | - | - | - | - | - | - | 3 of 25 |
| home_total | 1440 | 15 | gbm_conformal | 0.98 | 0.9766 | 2.382 | 0.0717 | 0.5486 | 2.343 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | 0.95 | 0.9318 | 1.556 | 0.1338 | 0.5486 | 1.483 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | matched | 0.9695 | 2.122 | 0.08698 | 0.5486 | 2.077 | - | - | - | - | - | - | - | - | - | - | - | 0 of 25 |
| home_total | 1440 | 15 | pwcf_conformal | 0.98 | 0.9886 | 2.712 | 0.0642 | 0.8245 | 0.2327 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | 0.95 | 0.9676 | 2.116 | 0.1268 | 0.8245 | -0.3752 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | matched | 0.9836 | 2.482 | 0.07868 | 0.8245 | -0.0002277 | - | - | - | - | - | - | - | - | - | - | - | 25 of 25 |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9813 | 2.376 | 0.06237 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9554 | 1.778 | 0.1195 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.984 | 2.465 | 0.07844 | n/a | 0.09052 | - | - | - | - | - | - | - | - | - | - | - | 2 of 25 |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9778 | 2.408 | 0.07089 | 0.5484 | 2.341 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9369 | 1.59 | 0.1318 | 0.5484 | 1.492 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.971 | 2.146 | 0.08598 | 0.5484 | 2.073 | - | - | - | - | - | - | - | - | - | - | - | 1 of 25 |
| transformer | 15 | 15 | persistence | point | - | - | - | - | - | 9.715 | 12.19 | 960 | 0.8252 | 0.8253 | 0 | 514 | 446 | 0 | n/a (0 early) | 111.7 | - |
| transformer | 15 | 15 | seasonal_week | point | - | - | - | - | - | 21.53 | 27.15 | 960 | 0.6079 | 0.6173 | 438 | 106 | 416 | 0 | 15 | 98.16 | - |
| transformer | 15 | 15 | pwcf | matched | 0.9999 | 45.36 | 0.1088 | n/a | - | - | - | 960 | 1 | 0.4799 | 960 | 0 | 0 | 0 | 15 | 0.5021 | - |
| transformer | 15 | 15 | slot_extreme_28d | matched | 0.9383 | 35.31 | 0.6009 | n/a | - | - | - | 960 | 0.9896 | 0.5022 | 934 | 4 | 22 | 0 | 15 | 37.41 | 0 of 1 |
| transformer | 15 | 15 | gbm_point | point | - | - | - | - | - | 8.187 | 10.4 | 960 | 0.8579 | 0.8434 | 388 | 166 | 406 | 0 | 15 | 25.86 | - |
| transformer | 15 | 15 | gbm_quantile | 0.98 | 0.9781 | 22.05 | 0.5461 | n/a | - | - | - | 960 | 0.9985 | 0.5709 | 952 | 1 | 7 | 0 | 15 | 64.02 | - |
| transformer | 15 | 15 | gbm_quantile | 0.95 | 0.9548 | 18.04 | 1.121 | n/a | - | - | - | 960 | 0.9933 | 0.6171 | 923 | 7 | 30 | 0 | 15 | 51.21 | - |
| transformer | 15 | 15 | gbm_quantile | matched | 0.9977 | 32.39 | 0.08618 | n/a | 10.44 | - | - | 960 | 0.9996 | 0.5138 | 958 | 0 | 2 | 0 | 15 | 29.12 | 0 of 1 |
| transformer | 15 | 15 | gbm_conformal | 0.98 | 0.9435 | 16.5 | 0.623 | 6.301 | 15.82 | - | - | 960 | 0.9933 | 0.6261 | 924 | 5 | 31 | 0 | 15 | 33.64 | - |
| transformer | 15 | 15 | gbm_conformal | 0.95 | 0.8821 | 12.86 | 1.251 | 6.301 | 11.84 | - | - | 960 | 0.9825 | 0.6737 | 867 | 16 | 77 | 0 | 15 | 31.63 | - |
| transformer | 15 | 15 | gbm_conformal | matched | 0.9853 | 23.71 | 0.1262 | 6.301 | 23.27 | - | - | 960 | 0.9989 | 0.5556 | 954 | 0 | 6 | 0 | 15 | 23.85 | 0 of 1 |
| transformer | 15 | 15 | pwcf_conformal | 0.98 | 0.9966 | 36.7 | 0.7448 | 14.6 | -8.673 | - | - | 960 | 1 | 0.4848 | 960 | 0 | 0 | 0 | 15 | 3.515 | - |
| transformer | 15 | 15 | pwcf_conformal | 0.95 | 0.9915 | 32.72 | 1.668 | 14.6 | -12.67 | - | - | 960 | 0.9996 | 0.4947 | 958 | 0 | 2 | 0 | 15 | 8.285 | - |
| transformer | 15 | 15 | pwcf_conformal | matched | 0.9998 | 45.12 | 0.1083 | 14.6 | -0.2349 | - | - | 960 | 1 | 0.4799 | 960 | 0 | 0 | 0 | 15 | 0.5021 | 0 of 1 |
| transformer | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9785 | 22.11 | 0.5437 | n/a | - | - | - | 959 | 0.9985 | 0.5665 | 951 | 1 | 7 | 0 | 15 | 50.48 | - |
| transformer | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9548 | 18.07 | 1.125 | n/a | - | - | - | 959 | 0.9942 | 0.6105 | 927 | 7 | 25 | 0 | 15 | 46.96 | - |
| transformer | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9977 | 31.79 | 0.08627 | n/a | 9.769 | - | - | 959 | 0.9996 | 0.516 | 957 | 0 | 2 | 0 | 15 | 31.64 | 0 of 1 |
| transformer | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9433 | 16.5 | 0.6234 | 6.298 | 15.8 | - | - | 959 | 0.9934 | 0.6258 | 923 | 7 | 29 | 0 | 15 | 34.91 | - |
| transformer | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.8784 | 12.68 | 1.261 | 6.298 | 11.62 | - | - | 959 | 0.9812 | 0.6765 | 859 | 20 | 80 | 0 | 15 | 30.14 | - |
| transformer | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9843 | 23.44 | 0.1302 | 6.298 | 22.97 | - | - | 959 | 0.9989 | 0.5572 | 953 | 0 | 6 | 0 | 15 | 26.37 | 0 of 1 |
| transformer | 60 | 15 | persistence | point | - | - | - | - | - | 12.22 | 15.54 | 961 | 0.7779 | 0.7781 | 540 | 42 | 379 | 0 | 60 | 96.93 | - |
| transformer | 60 | 15 | seasonal_week | point | - | - | - | - | - | 21.53 | 27.15 | 961 | 0.6078 | 0.6173 | 516 | 28 | 417 | 0 | 60 | 97.93 | - |
| transformer | 60 | 15 | pwcf (beyond definition) | matched | 0.999 | 45.25 | 0.2971 | n/a | - | - | - | 961 | 1 | 0.4802 | 961 | 0 | 0 | 0 | 60 | 0.7533 | - |
| transformer | 60 | 15 | slot_extreme_28d | matched | 0.9384 | 35.31 | 0.7429 | n/a | - | - | - | 961 | 0.9896 | 0.5023 | 939 | 0 | 22 | 0 | 60 | 37.42 | 0 of 1 |
| transformer | 60 | 15 | gbm_point | point | - | - | - | - | - | 9.216 | 11.84 | 961 | 0.8359 | 0.8284 | 551 | 8 | 402 | 0 | 60 | 21.34 | - |
| transformer | 60 | 15 | gbm_quantile | 0.98 | 0.9709 | 23.84 | 0.6292 | n/a | - | - | - | 961 | 0.9978 | 0.5586 | 953 | 0 | 8 | 0 | 60 | 41.94 | - |
| transformer | 60 | 15 | gbm_quantile | 0.95 | 0.9429 | 19.52 | 1.272 | n/a | - | - | - | 961 | 0.9931 | 0.5935 | 938 | 0 | 23 | 0 | 60 | 37.16 | - |
| transformer | 60 | 15 | gbm_quantile | matched | 0.9944 | 32.87 | 0.2377 | n/a | 9.154 | - | - | 961 | 0.9996 | 0.503 | 959 | 0 | 2 | 0 | 60 | 21.09 | 0 of 1 |
| transformer | 60 | 15 | gbm_conformal | 0.98 | 0.9545 | 20.21 | 0.6549 | 7.031 | 19.55 | - | - | 961 | 0.994 | 0.5808 | 940 | 0 | 21 | 0 | 60 | 32.64 | - |
| transformer | 60 | 15 | gbm_conformal | 0.95 | 0.9061 | 15.97 | 1.336 | 7.031 | 15 | - | - | 961 | 0.9854 | 0.6264 | 908 | 1 | 52 | 0 | 60 | 33.4 | - |
| transformer | 60 | 15 | gbm_conformal | matched | 0.9821 | 25.48 | 0.2588 | 7.031 | 24.98 | - | - | 961 | 0.9978 | 0.5389 | 950 | 0 | 11 | 0 | 60 | 27.37 | 0 of 1 |
| transformer | 60 | 15 | pwcf_conformal | 0.98 | 0.997 | 39.96 | 0.8122 | 14.86 | -5.305 | - | - | 961 | 1 | 0.482 | 961 | 0 | 0 | 0 | 60 | 1.507 | - |
| transformer | 60 | 15 | pwcf_conformal | 0.95 | 0.9915 | 34.96 | 1.786 | 14.86 | -10.32 | - | - | 961 | 0.9995 | 0.4889 | 959 | 0 | 2 | 0 | 60 | 6.278 | - |
| transformer | 60 | 15 | pwcf_conformal | matched | 0.9988 | 45.04 | 0.296 | 14.86 | -0.2073 | - | - | 961 | 1 | 0.4802 | 961 | 0 | 0 | 0 | 60 | 0.7533 | 0 of 1 |
| transformer | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9723 | 23.52 | 0.6234 | n/a | - | - | - | 959 | 0.9976 | 0.5601 | 951 | 0 | 8 | 0 | 60 | 31.41 | - |
| transformer | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9438 | 19.34 | 1.26 | n/a | - | - | - | 959 | 0.9911 | 0.6045 | 925 | 1 | 33 | 0 | 60 | 36.43 | - |
| transformer | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9941 | 32.1 | 0.237 | n/a | 8.702 | - | - | 959 | 0.9996 | 0.5068 | 957 | 0 | 2 | 0 | 60 | 24.12 | 0 of 1 |
| transformer | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9508 | 19.29 | 0.6557 | 6.841 | 18.34 | - | - | 959 | 0.9931 | 0.5928 | 934 | 1 | 24 | 0 | 60 | 29.65 | - |
| transformer | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.8986 | 14.93 | 1.333 | 6.841 | 13.64 | - | - | 959 | 0.9831 | 0.6407 | 897 | 1 | 61 | 0 | 60 | 33.42 | - |
| transformer | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9795 | 24.34 | 0.2587 | 6.841 | 23.56 | - | - | 959 | 0.9987 | 0.5479 | 954 | 0 | 5 | 0 | 60 | 27.39 | 0 of 1 |
| transformer | 1440 | 15 | persistence | point | - | - | - | - | - | 16.23 | 20.76 | 948 | 0.7098 | 0.7074 | 591 | 0 | 357 | 0 | 1440 | 96.19 | - |
| transformer | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 21.43 | 26.98 | 948 | 0.6096 | 0.6167 | 544 | 0 | 404 | 0 | 1440 | 98.47 | - |
| transformer | 1440 | 15 | pwcf (beyond definition) | matched | 0.9914 | 45.57 | 1.368 | n/a | - | - | - | 948 | 0.9987 | 0.4806 | 943 | 0 | 5 | 0 | 1440 | 0.7594 | - |
| transformer | 1440 | 15 | slot_extreme_28d | matched | 0.9419 | 35.5 | 1.465 | n/a | - | - | - | 948 | 0.9912 | 0.5021 | 932 | 0 | 16 | 0 | 1440 | 35.69 | 0 of 1 |
| transformer | 1440 | 15 | gbm_point | point | - | - | - | - | - | 14.55 | 18.42 | 948 | 0.6951 | 0.7433 | 498 | 0 | 450 | 0 | 1440 | 21.01 | - |
| transformer | 1440 | 15 | gbm_quantile | 0.98 | 0.957 | 29.84 | 0.9054 | n/a | - | - | - | 948 | 0.9962 | 0.4959 | 936 | 0 | 12 | 0 | 1440 | 12.15 | - |
| transformer | 1440 | 15 | gbm_quantile | 0.95 | 0.912 | 24.06 | 1.886 | n/a | - | - | - | 948 | 0.9846 | 0.5237 | 907 | 0 | 41 | 0 | 1440 | 21.77 | - |
| transformer | 1440 | 15 | gbm_quantile | matched | 0.9752 | 34.12 | 1.14 | n/a | 4.424 | - | - | 948 | 0.9995 | 0.4885 | 948 | 0 | 0 | 0 | 1440 | 5.063 | 0 of 1 |
| transformer | 1440 | 15 | gbm_conformal | 0.98 | 0.959 | 32.08 | 1.04 | 11.15 | 32.16 | - | - | 948 | 0.9886 | 0.498 | 926 | 0 | 22 | 0 | 1440 | 9.873 | - |
| transformer | 1440 | 15 | gbm_conformal | 0.95 | 0.9137 | 25.2 | 2.067 | 11.15 | 24.85 | - | - | 948 | 0.9758 | 0.5188 | 896 | 0 | 52 | 0 | 1440 | 18.73 | - |
| transformer | 1440 | 15 | gbm_conformal | matched | 0.9482 | 29.77 | 1.356 | 11.15 | 29.75 | - | - | 948 | 0.9854 | 0.5029 | 916 | 0 | 32 | 0 | 1440 | 11.14 | 0 of 1 |
| transformer | 1440 | 15 | pwcf_conformal | 0.98 | 0.9947 | 49.15 | 1.022 | 16.73 | 3.604 | - | - | 948 | 0.9993 | 0.4801 | 946 | 0 | 2 | 0 | 1440 | 0.7594 | - |
| transformer | 1440 | 15 | pwcf_conformal | 0.95 | 0.9868 | 41.68 | 2.185 | 16.73 | -3.937 | - | - | 948 | 0.9987 | 0.4819 | 943 | 0 | 5 | 0 | 1440 | 1.266 | - |
| transformer | 1440 | 15 | pwcf_conformal | matched | 0.9914 | 45.56 | 1.368 | 16.73 | -0.01014 | - | - | 948 | 0.9987 | 0.4806 | 943 | 0 | 5 | 0 | 1440 | 0.7594 | 1 of 1 |
| transformer | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9621 | 26.34 | 0.7614 | n/a | - | - | - | 940 | 0.9976 | 0.5275 | 930 | 0 | 10 | 0 | 1440 | 20.68 | - |
| transformer | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9284 | 21.51 | 1.537 | n/a | - | - | - | 940 | 0.9895 | 0.5719 | 906 | 0 | 34 | 0 | 1440 | 21.45 | - |
| transformer | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9804 | 31.19 | 0.9903 | n/a | 4.993 | - | - | 940 | 0.9996 | 0.5053 | 939 | 0 | 1 | 0 | 1440 | 9.959 | 0 of 1 |
| transformer | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.959 | 23.7 | 0.7215 | 8.105 | 22.38 | - | - | 940 | 0.995 | 0.5547 | 926 | 0 | 14 | 0 | 1440 | 16.09 | - |
| transformer | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9112 | 18.43 | 1.493 | 8.105 | 16.77 | - | - | 940 | 0.9845 | 0.6012 | 886 | 0 | 54 | 0 | 1440 | 24.51 | - |
| transformer | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9454 | 21.7 | 0.964 | 8.105 | 20.29 | - | - | 940 | 0.9924 | 0.5711 | 916 | 0 | 24 | 0 | 1440 | 18.13 | 0 of 1 |

## Peak events (transformer)

An event is a run of test steps with the transformer above its validation-period p99 (limit kW). A bound, or the point forecast gbm_point, warns at a step when it is above the limit. Early: a forecast issued before the onset warned; late: only forecasts issued at or after it; missed: none; onset unknown: the event starts after a gap. A false alarm is a run of warning steps touching no event step, per 7 days of scored steps.

| window | horizon min | model | level | limit kW | events | early | late | missed | onset unknown | median lead min | false alarms | false alarms per week |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 15 | gbm_point | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 0 | 0 |
| main | 15 | persistence | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 4 | 0.107 |
| main | 15 | seasonal_week | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 3 | 0.08026 |
| main | 15 | pwcf | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 50 | 1.338 |
| main | 15 | slot_extreme_28d | matched | 150.6 | 4 | 1 | 0 | 3 | 0 | 15 | 49 | 1.311 |
| main | 15 | gbm_quantile | 0.95 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 15 | 0.4013 |
| main | 15 | gbm_quantile | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 27 | 0.7224 |
| main | 15 | gbm_quantile | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 111 | 2.97 |
| main | 15 | gbm_conformal | 0.95 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 11 | 0.2943 |
| main | 15 | gbm_conformal | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 37 | 0.9899 |
| main | 15 | gbm_conformal | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 102 | 2.729 |
| main | 15 | pwcf_conformal | 0.95 | 150.6 | 4 | 1 | 0 | 3 | 0 | 15 | 3 | 0.08026 |
| main | 15 | pwcf_conformal | 0.98 | 150.6 | 4 | 3 | 0 | 1 | 0 | 15 | 5 | 0.1338 |
| main | 15 | pwcf_conformal | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 50 | 1.338 |
| main | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 15 | 0.4017 |
| main | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 33 | 0.8836 |
| main | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 164 | 4.391 |
| main | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 14 | 0.3749 |
| main | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 33 | 0.8836 |
| main | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 15 | 127 | 3.401 |
| main | 60 | gbm_point | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 0 | 0 |
| main | 60 | persistence | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 4 | 0.107 |
| main | 60 | seasonal_week | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 3 | 0.08027 |
| main | 60 | pwcf (beyond definition) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 42 | 1.124 |
| main | 60 | slot_extreme_28d | matched | 150.6 | 4 | 1 | 0 | 3 | 0 | 60 | 49 | 1.311 |
| main | 60 | gbm_quantile | 0.95 | 150.6 | 4 | 3 | 0 | 1 | 0 | 60 | 15 | 0.4013 |
| main | 60 | gbm_quantile | 0.98 | 150.6 | 4 | 3 | 0 | 1 | 0 | 60 | 29 | 0.7759 |
| main | 60 | gbm_quantile | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 122 | 3.264 |
| main | 60 | gbm_conformal | 0.95 | 150.6 | 4 | 3 | 0 | 1 | 0 | 60 | 6 | 0.1605 |
| main | 60 | gbm_conformal | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 28 | 0.7492 |
| main | 60 | gbm_conformal | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 105 | 2.809 |
| main | 60 | pwcf_conformal | 0.95 | 150.6 | 4 | 1 | 0 | 3 | 0 | 60 | 6 | 0.1605 |
| main | 60 | pwcf_conformal | 0.98 | 150.6 | 4 | 3 | 0 | 1 | 0 | 60 | 5 | 0.1338 |
| main | 60 | pwcf_conformal | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 43 | 1.151 |
| main | 60 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 150.6 | 4 | 3 | 0 | 1 | 0 | 60 | 13 | 0.3483 |
| main | 60 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 41 | 1.099 |
| main | 60 | gbm_quantile_perfect_weather (upper bound) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 127 | 3.403 |
| main | 60 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 11 | 0.2947 |
| main | 60 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 32 | 0.8575 |
| main | 60 | gbm_conformal_perfect_weather (upper bound) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 60 | 107 | 2.867 |
| main | 1440 | gbm_point | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 0 | 0 |
| main | 1440 | persistence | point | 150.6 | 4 | 1 | 0 | 3 | 0 | 1440 | 3 | 0.08056 |
| main | 1440 | seasonal_week | point | 150.6 | 4 | 0 | 0 | 4 | 0 | n/a (0 early) | 3 | 0.08056 |
| main | 1440 | pwcf (beyond definition) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 49 | 1.316 |
| main | 1440 | slot_extreme_28d | matched | 150.6 | 4 | 1 | 0 | 3 | 0 | 1440 | 49 | 1.316 |
| main | 1440 | gbm_quantile | 0.95 | 150.6 | 4 | 1 | 0 | 3 | 0 | 1440 | 16 | 0.4297 |
| main | 1440 | gbm_quantile | 0.98 | 150.6 | 4 | 2 | 0 | 2 | 0 | 1440 | 40 | 1.074 |
| main | 1440 | gbm_quantile | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 132 | 3.545 |
| main | 1440 | gbm_conformal | 0.95 | 150.6 | 4 | 3 | 0 | 1 | 0 | 1440 | 44 | 1.182 |
| main | 1440 | gbm_conformal | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 72 | 1.934 |
| main | 1440 | gbm_conformal | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 132 | 3.545 |
| main | 1440 | pwcf_conformal | 0.95 | 150.6 | 4 | 1 | 0 | 3 | 0 | 1440 | 6 | 0.1611 |
| main | 1440 | pwcf_conformal | 0.98 | 150.6 | 4 | 1 | 0 | 3 | 0 | 1440 | 18 | 0.4834 |
| main | 1440 | pwcf_conformal | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 47 | 1.262 |
| main | 1440 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 150.6 | 4 | 2 | 0 | 2 | 0 | 1440 | 15 | 0.4079 |
| main | 1440 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 48 | 1.305 |
| main | 1440 | gbm_quantile_perfect_weather (upper bound) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 93 | 2.529 |
| main | 1440 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 150.6 | 4 | 3 | 0 | 1 | 0 | 1440 | 14 | 0.3807 |
| main | 1440 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 36 | 0.9789 |
| main | 1440 | gbm_conformal_perfect_weather (upper bound) | matched | 150.6 | 4 | 4 | 0 | 0 | 0 | 1440 | 66 | 1.795 |
| precovid | 15 | gbm_point | point | 101.3 | 960 | 388 | 166 | 406 | 0 | 15 | 103 | 6.033 |
| precovid | 15 | persistence | point | 101.3 | 960 | 0 | 514 | 446 | 0 | n/a (0 early) | 445 | 26.07 |
| precovid | 15 | seasonal_week | point | 101.3 | 960 | 438 | 106 | 416 | 0 | 15 | 391 | 22.9 |
| precovid | 15 | pwcf | matched | 101.3 | 960 | 960 | 0 | 0 | 0 | 15 | 2 | 0.1172 |
| precovid | 15 | slot_extreme_28d | matched | 101.3 | 960 | 934 | 4 | 22 | 0 | 15 | 149 | 8.728 |
| precovid | 15 | gbm_quantile | 0.95 | 101.3 | 960 | 923 | 7 | 30 | 0 | 15 | 204 | 11.95 |
| precovid | 15 | gbm_quantile | 0.98 | 101.3 | 960 | 952 | 1 | 7 | 0 | 15 | 255 | 14.94 |
| precovid | 15 | gbm_quantile | matched | 101.3 | 960 | 958 | 0 | 2 | 0 | 15 | 116 | 6.795 |
| precovid | 15 | gbm_conformal | 0.95 | 101.3 | 960 | 867 | 16 | 77 | 0 | 15 | 126 | 7.381 |
| precovid | 15 | gbm_conformal | 0.98 | 101.3 | 960 | 924 | 5 | 31 | 0 | 15 | 134 | 7.849 |
| precovid | 15 | gbm_conformal | matched | 101.3 | 960 | 954 | 0 | 6 | 0 | 15 | 95 | 5.565 |
| precovid | 15 | pwcf_conformal | 0.95 | 101.3 | 960 | 958 | 0 | 2 | 0 | 15 | 33 | 1.933 |
| precovid | 15 | pwcf_conformal | 0.98 | 101.3 | 960 | 960 | 0 | 0 | 0 | 15 | 14 | 0.8201 |
| precovid | 15 | pwcf_conformal | matched | 101.3 | 960 | 960 | 0 | 0 | 0 | 15 | 2 | 0.1172 |
| precovid | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 101.3 | 959 | 927 | 7 | 25 | 0 | 15 | 187 | 10.96 |
| precovid | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 101.3 | 959 | 951 | 1 | 7 | 0 | 15 | 201 | 11.78 |
| precovid | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 101.3 | 959 | 957 | 0 | 2 | 0 | 15 | 126 | 7.383 |
| precovid | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 101.3 | 959 | 859 | 20 | 80 | 0 | 15 | 120 | 7.032 |
| precovid | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 101.3 | 959 | 923 | 7 | 29 | 0 | 15 | 139 | 8.145 |
| precovid | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 101.3 | 959 | 953 | 0 | 6 | 0 | 15 | 105 | 6.153 |
| precovid | 60 | gbm_point | point | 101.3 | 961 | 551 | 8 | 402 | 0 | 60 | 85 | 4.98 |
| precovid | 60 | persistence | point | 101.3 | 961 | 540 | 42 | 379 | 0 | 60 | 386 | 22.62 |
| precovid | 60 | seasonal_week | point | 101.3 | 961 | 516 | 28 | 417 | 0 | 60 | 390 | 22.85 |
| precovid | 60 | pwcf (beyond definition) | matched | 101.3 | 961 | 961 | 0 | 0 | 0 | 60 | 3 | 0.1758 |
| precovid | 60 | slot_extreme_28d | matched | 101.3 | 961 | 939 | 0 | 22 | 0 | 60 | 149 | 8.73 |
| precovid | 60 | gbm_quantile | 0.95 | 101.3 | 961 | 938 | 0 | 23 | 0 | 60 | 148 | 8.672 |
| precovid | 60 | gbm_quantile | 0.98 | 101.3 | 961 | 953 | 0 | 8 | 0 | 60 | 167 | 9.785 |
| precovid | 60 | gbm_quantile | matched | 101.3 | 961 | 959 | 0 | 2 | 0 | 60 | 84 | 4.922 |
| precovid | 60 | gbm_conformal | 0.95 | 101.3 | 961 | 908 | 1 | 52 | 0 | 60 | 133 | 7.793 |
| precovid | 60 | gbm_conformal | 0.98 | 101.3 | 961 | 940 | 0 | 21 | 0 | 60 | 130 | 7.617 |
| precovid | 60 | gbm_conformal | matched | 101.3 | 961 | 950 | 0 | 11 | 0 | 60 | 109 | 6.387 |
| precovid | 60 | pwcf_conformal | 0.95 | 101.3 | 961 | 959 | 0 | 2 | 0 | 60 | 25 | 1.465 |
| precovid | 60 | pwcf_conformal | 0.98 | 101.3 | 961 | 961 | 0 | 0 | 0 | 60 | 6 | 0.3516 |
| precovid | 60 | pwcf_conformal | matched | 101.3 | 961 | 961 | 0 | 0 | 0 | 60 | 3 | 0.1758 |
| precovid | 60 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 101.3 | 959 | 925 | 1 | 33 | 0 | 60 | 145 | 8.501 |
| precovid | 60 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 101.3 | 959 | 951 | 0 | 8 | 0 | 60 | 125 | 7.329 |
| precovid | 60 | gbm_quantile_perfect_weather (upper bound) | matched | 101.3 | 959 | 957 | 0 | 2 | 0 | 60 | 96 | 5.628 |
| precovid | 60 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 101.3 | 959 | 897 | 1 | 61 | 0 | 60 | 133 | 7.798 |
| precovid | 60 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 101.3 | 959 | 934 | 1 | 24 | 0 | 60 | 118 | 6.918 |
| precovid | 60 | gbm_conformal_perfect_weather (upper bound) | matched | 101.3 | 959 | 954 | 0 | 5 | 0 | 60 | 109 | 6.391 |
| precovid | 1440 | gbm_point | point | 101.3 | 948 | 498 | 0 | 450 | 0 | 1440 | 83 | 4.903 |
| precovid | 1440 | persistence | point | 101.3 | 948 | 591 | 0 | 357 | 0 | 1440 | 380 | 22.45 |
| precovid | 1440 | seasonal_week | point | 101.3 | 948 | 544 | 0 | 404 | 0 | 1440 | 389 | 22.98 |
| precovid | 1440 | pwcf (beyond definition) | matched | 101.3 | 948 | 943 | 0 | 5 | 0 | 1440 | 3 | 0.1772 |
| precovid | 1440 | slot_extreme_28d | matched | 101.3 | 948 | 932 | 0 | 16 | 0 | 1440 | 141 | 8.328 |
| precovid | 1440 | gbm_quantile | 0.95 | 101.3 | 948 | 907 | 0 | 41 | 0 | 1440 | 86 | 5.08 |
| precovid | 1440 | gbm_quantile | 0.98 | 101.3 | 948 | 936 | 0 | 12 | 0 | 1440 | 48 | 2.835 |
| precovid | 1440 | gbm_quantile | matched | 101.3 | 948 | 948 | 0 | 0 | 0 | 1440 | 20 | 1.181 |
| precovid | 1440 | gbm_conformal | 0.95 | 101.3 | 948 | 896 | 0 | 52 | 0 | 1440 | 74 | 4.371 |
| precovid | 1440 | gbm_conformal | 0.98 | 101.3 | 948 | 926 | 0 | 22 | 0 | 1440 | 39 | 2.304 |
| precovid | 1440 | gbm_conformal | matched | 101.3 | 948 | 916 | 0 | 32 | 0 | 1440 | 44 | 2.599 |
| precovid | 1440 | pwcf_conformal | 0.95 | 101.3 | 948 | 943 | 0 | 5 | 0 | 1440 | 5 | 0.2953 |
| precovid | 1440 | pwcf_conformal | 0.98 | 101.3 | 948 | 946 | 0 | 2 | 0 | 1440 | 3 | 0.1772 |
| precovid | 1440 | pwcf_conformal | matched | 101.3 | 948 | 943 | 0 | 5 | 0 | 1440 | 3 | 0.1772 |
| precovid | 1440 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 101.3 | 940 | 906 | 0 | 34 | 0 | 1440 | 84 | 5.005 |
| precovid | 1440 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 101.3 | 940 | 930 | 0 | 10 | 0 | 1440 | 81 | 4.826 |
| precovid | 1440 | gbm_quantile_perfect_weather (upper bound) | matched | 101.3 | 940 | 939 | 0 | 1 | 0 | 1440 | 39 | 2.324 |
| precovid | 1440 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 101.3 | 940 | 886 | 0 | 54 | 0 | 1440 | 96 | 5.72 |
| precovid | 1440 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 101.3 | 940 | 926 | 0 | 14 | 0 | 1440 | 63 | 3.754 |
| precovid | 1440 | gbm_conformal_perfect_weather (upper bound) | matched | 101.3 | 940 | 916 | 0 | 24 | 0 | 1440 | 71 | 4.231 |

## Deployment clock and one-to-one alarm matching

First overlap per alarm run. Extra delay in minutes. Unseen onsets excluded from timing. Validation p95 and p98 sensitivity is exploratory. Seasons differ between splits.

| window | h min | model | level | peak q | limit kW | scored | early 0 | early 5 | early 15 | late 0 | missed | unknown | unmatched alerts | outside min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 15 | gbm_point | point | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 10 | 52 | 0 | 9 | 450 |
| main | 15 | gbm_point | point | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 0 | 14 | 0 | 3 | 45 |
| main | 15 | gbm_point | point | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| main | 15 | persistence | point | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 25 | 37 | 0 | 37 | 930 |
| main | 15 | persistence | point | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 2 | 12 | 0 | 12 | 210 |
| main | 15 | persistence | point | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 0 | 4 | 0 | 4 | 60 |
| main | 15 | seasonal_week | point | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 8 | 54 | 0 | 29 | 1020 |
| main | 15 | seasonal_week | point | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 0 | 14 | 0 | 10 | 195 |
| main | 15 | seasonal_week | point | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 0 | 4 | 0 | 3 | 45 |
| main | 15 | pwcf | matched | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 25 | 37 | 0 | 76 | 22920 |
| main | 15 | pwcf | matched | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 57 | 12195 |
| main | 15 | pwcf | matched | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 50 | 7680 |
| main | 15 | slot_extreme_28d | matched | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 24 | 38 | 0 | 148 | 8820 |
| main | 15 | slot_extreme_28d | matched | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 86 | 2955 |
| main | 15 | slot_extreme_28d | matched | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 1 | 3 | 0 | 49 | 735 |
| main | 15 | gbm_quantile | 0.95 | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 24 | 38 | 0 | 54 | 8295 |
| main | 15 | gbm_quantile | 0.95 | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 22 | 2475 |
| main | 15 | gbm_quantile | 0.95 | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 15 | 1185 |
| main | 15 | gbm_quantile | 0.98 | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 27 | 35 | 0 | 99 | 11970 |
| main | 15 | gbm_quantile | 0.98 | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 44 | 4635 |
| main | 15 | gbm_quantile | 0.98 | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 27 | 2325 |
| main | 15 | gbm_quantile | matched | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 24 | 38 | 0 | 154 | 35295 |
| main | 15 | gbm_quantile | matched | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 150 | 24000 |
| main | 15 | gbm_quantile | matched | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 111 | 17910 |
| main | 15 | gbm_conformal | 0.95 | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 24 | 38 | 0 | 38 | 6555 |
| main | 15 | gbm_conformal | 0.95 | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 6 | 8 | 0 | 33 | 2010 |
| main | 15 | gbm_conformal | 0.95 | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 11 | 975 |
| main | 15 | gbm_conformal | 0.98 | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 27 | 35 | 0 | 80 | 11265 |
| main | 15 | gbm_conformal | 0.98 | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 45 | 4695 |
| main | 15 | gbm_conformal | 0.98 | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 37 | 2190 |
| main | 15 | gbm_conformal | matched | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 24 | 38 | 0 | 119 | 36735 |
| main | 15 | gbm_conformal | matched | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 119 | 22545 |
| main | 15 | gbm_conformal | matched | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 102 | 16035 |
| main | 15 | pwcf_conformal | 0.95 | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 13 | 49 | 0 | 14 | 1650 |
| main | 15 | pwcf_conformal | 0.95 | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 4 | 10 | 0 | 3 | 525 |
| main | 15 | pwcf_conformal | 0.95 | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 1 | 3 | 0 | 3 | 180 |
| main | 15 | pwcf_conformal | 0.98 | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 20 | 42 | 0 | 20 | 3765 |
| main | 15 | pwcf_conformal | 0.98 | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 4 | 10 | 0 | 11 | 1140 |
| main | 15 | pwcf_conformal | 0.98 | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 2 | 2 | 0 | 5 | 615 |
| main | 15 | pwcf_conformal | matched | 0.95 | 133.6 | 25117 | 0 | 0 | 0 | 25 | 37 | 0 | 76 | 22905 |
| main | 15 | pwcf_conformal | matched | 0.98 | 145.2 | 25117 | 0 | 0 | 0 | 7 | 7 | 0 | 58 | 12180 |
| main | 15 | pwcf_conformal | matched | 0.99 | 150.6 | 25117 | 0 | 0 | 0 | 3 | 1 | 0 | 50 | 7680 |
| main | 15 | gbm_quantile_perfect_weather | 0.95 | 0.95 | 133.6 | 25096 | 0 | 0 | 0 | 25 | 37 | 0 | 56 | 8070 |
| main | 15 | gbm_quantile_perfect_weather | 0.95 | 0.98 | 145.2 | 25096 | 0 | 0 | 0 | 7 | 7 | 0 | 30 | 2595 |
| main | 15 | gbm_quantile_perfect_weather | 0.95 | 0.99 | 150.6 | 25096 | 0 | 0 | 0 | 3 | 1 | 0 | 15 | 1200 |
| main | 15 | gbm_quantile_perfect_weather | 0.98 | 0.95 | 133.6 | 25096 | 0 | 0 | 0 | 27 | 35 | 0 | 98 | 11760 |
| main | 15 | gbm_quantile_perfect_weather | 0.98 | 0.98 | 145.2 | 25096 | 0 | 0 | 0 | 7 | 7 | 0 | 46 | 4785 |
| main | 15 | gbm_quantile_perfect_weather | 0.98 | 0.99 | 150.6 | 25096 | 0 | 0 | 0 | 3 | 1 | 0 | 33 | 2370 |
| main | 15 | gbm_quantile_perfect_weather | matched | 0.95 | 133.6 | 25096 | 0 | 0 | 0 | 21 | 41 | 0 | 176 | 48870 |
| main | 15 | gbm_quantile_perfect_weather | matched | 0.98 | 145.2 | 25096 | 0 | 0 | 0 | 7 | 7 | 0 | 176 | 32550 |
| main | 15 | gbm_quantile_perfect_weather | matched | 0.99 | 150.6 | 25096 | 0 | 0 | 0 | 3 | 1 | 0 | 164 | 26910 |
| main | 15 | gbm_conformal_perfect_weather | 0.95 | 0.95 | 133.6 | 25096 | 0 | 0 | 0 | 24 | 38 | 0 | 38 | 6735 |
| main | 15 | gbm_conformal_perfect_weather | 0.95 | 0.98 | 145.2 | 25096 | 0 | 0 | 0 | 6 | 8 | 0 | 30 | 1995 |
| main | 15 | gbm_conformal_perfect_weather | 0.95 | 0.99 | 150.6 | 25096 | 0 | 0 | 0 | 3 | 1 | 0 | 14 | 945 |
| main | 15 | gbm_conformal_perfect_weather | 0.98 | 0.95 | 133.6 | 25096 | 0 | 0 | 0 | 26 | 36 | 0 | 67 | 11265 |
| main | 15 | gbm_conformal_perfect_weather | 0.98 | 0.98 | 145.2 | 25096 | 0 | 0 | 0 | 7 | 7 | 0 | 46 | 4680 |
| main | 15 | gbm_conformal_perfect_weather | 0.98 | 0.99 | 150.6 | 25096 | 0 | 0 | 0 | 3 | 1 | 0 | 33 | 2205 |
| main | 15 | gbm_conformal_perfect_weather | matched | 0.95 | 133.6 | 25096 | 0 | 0 | 0 | 16 | 46 | 0 | 143 | 48390 |
| main | 15 | gbm_conformal_perfect_weather | matched | 0.98 | 145.2 | 25096 | 0 | 0 | 0 | 7 | 7 | 0 | 122 | 30630 |
| main | 15 | gbm_conformal_perfect_weather | matched | 0.99 | 150.6 | 25096 | 0 | 0 | 0 | 3 | 1 | 0 | 127 | 23910 |
| main | 60 | gbm_point | point | 0.95 | 133.6 | 25116 | 7 | 7 | 6 | 1 | 54 | 0 | 2 | 330 |
| main | 60 | gbm_point | point | 0.98 | 145.2 | 25116 | 0 | 0 | 0 | 0 | 14 | 0 | 1 | 15 |
| main | 60 | gbm_point | point | 0.99 | 150.6 | 25116 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| main | 60 | persistence | point | 0.95 | 133.6 | 25116 | 16 | 16 | 16 | 3 | 43 | 0 | 43 | 1185 |
| main | 60 | persistence | point | 0.98 | 145.2 | 25116 | 3 | 3 | 3 | 0 | 11 | 0 | 11 | 210 |
| main | 60 | persistence | point | 0.99 | 150.6 | 25116 | 0 | 0 | 0 | 0 | 4 | 0 | 4 | 60 |
| main | 60 | seasonal_week | point | 0.95 | 133.6 | 25116 | 5 | 5 | 4 | 3 | 54 | 0 | 29 | 1020 |
| main | 60 | seasonal_week | point | 0.98 | 145.2 | 25116 | 0 | 0 | 0 | 0 | 14 | 0 | 10 | 195 |
| main | 60 | seasonal_week | point | 0.99 | 150.6 | 25116 | 0 | 0 | 0 | 0 | 4 | 0 | 3 | 45 |
| main | 60 | pwcf | matched | 0.95 | 133.6 | 25116 | 24 | 24 | 24 | 0 | 38 | 0 | 80 | 22200 |
| main | 60 | pwcf | matched | 0.98 | 145.2 | 25116 | 7 | 7 | 7 | 0 | 7 | 0 | 54 | 11970 |
| main | 60 | pwcf | matched | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 42 | 7245 |
| main | 60 | slot_extreme_28d | matched | 0.95 | 133.6 | 25116 | 24 | 24 | 23 | 0 | 38 | 0 | 148 | 8820 |
| main | 60 | slot_extreme_28d | matched | 0.98 | 145.2 | 25116 | 7 | 7 | 7 | 0 | 7 | 0 | 86 | 2955 |
| main | 60 | slot_extreme_28d | matched | 0.99 | 150.6 | 25116 | 1 | 1 | 1 | 0 | 3 | 0 | 49 | 735 |
| main | 60 | gbm_quantile | 0.95 | 0.95 | 133.6 | 25116 | 26 | 26 | 25 | 0 | 36 | 0 | 68 | 9180 |
| main | 60 | gbm_quantile | 0.95 | 0.98 | 145.2 | 25116 | 7 | 7 | 6 | 0 | 7 | 0 | 29 | 3180 |
| main | 60 | gbm_quantile | 0.95 | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 15 | 1320 |
| main | 60 | gbm_quantile | 0.98 | 0.95 | 133.6 | 25116 | 24 | 24 | 22 | 0 | 38 | 0 | 91 | 13365 |
| main | 60 | gbm_quantile | 0.98 | 0.98 | 145.2 | 25116 | 7 | 7 | 6 | 0 | 7 | 0 | 51 | 4710 |
| main | 60 | gbm_quantile | 0.98 | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 29 | 2310 |
| main | 60 | gbm_quantile | matched | 0.95 | 133.6 | 25116 | 24 | 24 | 24 | 0 | 38 | 0 | 106 | 35265 |
| main | 60 | gbm_quantile | matched | 0.98 | 145.2 | 25116 | 7 | 7 | 7 | 0 | 7 | 0 | 140 | 22620 |
| main | 60 | gbm_quantile | matched | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 122 | 16290 |
| main | 60 | gbm_conformal | 0.95 | 0.95 | 133.6 | 25116 | 24 | 24 | 23 | 0 | 38 | 0 | 53 | 8070 |
| main | 60 | gbm_conformal | 0.95 | 0.98 | 145.2 | 25116 | 8 | 8 | 8 | 0 | 6 | 0 | 24 | 2880 |
| main | 60 | gbm_conformal | 0.95 | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 6 | 990 |
| main | 60 | gbm_conformal | 0.98 | 0.95 | 133.6 | 25116 | 25 | 25 | 24 | 0 | 37 | 0 | 86 | 13635 |
| main | 60 | gbm_conformal | 0.98 | 0.98 | 145.2 | 25116 | 7 | 7 | 7 | 0 | 7 | 0 | 50 | 5610 |
| main | 60 | gbm_conformal | 0.98 | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 28 | 3255 |
| main | 60 | gbm_conformal | matched | 0.95 | 133.6 | 25116 | 21 | 21 | 21 | 0 | 41 | 0 | 109 | 42795 |
| main | 60 | gbm_conformal | matched | 0.98 | 145.2 | 25116 | 7 | 7 | 7 | 0 | 7 | 0 | 119 | 26325 |
| main | 60 | gbm_conformal | matched | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 105 | 19410 |
| main | 60 | pwcf_conformal | 0.95 | 0.95 | 133.6 | 25116 | 12 | 12 | 11 | 0 | 50 | 0 | 15 | 2355 |
| main | 60 | pwcf_conformal | 0.95 | 0.98 | 145.2 | 25116 | 4 | 4 | 4 | 0 | 10 | 0 | 5 | 795 |
| main | 60 | pwcf_conformal | 0.95 | 0.99 | 150.6 | 25116 | 1 | 1 | 1 | 0 | 3 | 0 | 6 | 420 |
| main | 60 | pwcf_conformal | 0.98 | 0.95 | 133.6 | 25116 | 17 | 17 | 17 | 0 | 45 | 0 | 25 | 4530 |
| main | 60 | pwcf_conformal | 0.98 | 0.98 | 145.2 | 25116 | 6 | 6 | 5 | 0 | 8 | 0 | 16 | 1815 |
| main | 60 | pwcf_conformal | 0.98 | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 5 | 990 |
| main | 60 | pwcf_conformal | matched | 0.95 | 133.6 | 25116 | 24 | 24 | 24 | 0 | 38 | 0 | 80 | 22110 |
| main | 60 | pwcf_conformal | matched | 0.98 | 145.2 | 25116 | 7 | 7 | 7 | 0 | 7 | 0 | 55 | 11925 |
| main | 60 | pwcf_conformal | matched | 0.99 | 150.6 | 25116 | 3 | 3 | 3 | 0 | 1 | 0 | 43 | 7215 |
| main | 60 | gbm_quantile_perfect_weather | 0.95 | 0.95 | 133.6 | 25079 | 24 | 24 | 24 | 0 | 38 | 0 | 71 | 9105 |
| main | 60 | gbm_quantile_perfect_weather | 0.95 | 0.98 | 145.2 | 25079 | 7 | 7 | 6 | 0 | 7 | 0 | 27 | 3165 |
| main | 60 | gbm_quantile_perfect_weather | 0.95 | 0.99 | 150.6 | 25079 | 3 | 3 | 3 | 0 | 1 | 0 | 13 | 1305 |
| main | 60 | gbm_quantile_perfect_weather | 0.98 | 0.95 | 133.6 | 25079 | 26 | 26 | 24 | 0 | 36 | 0 | 88 | 13800 |
| main | 60 | gbm_quantile_perfect_weather | 0.98 | 0.98 | 145.2 | 25079 | 7 | 7 | 6 | 0 | 7 | 0 | 62 | 5070 |
| main | 60 | gbm_quantile_perfect_weather | 0.98 | 0.99 | 150.6 | 25079 | 3 | 3 | 3 | 0 | 1 | 0 | 41 | 2685 |
| main | 60 | gbm_quantile_perfect_weather | matched | 0.95 | 133.6 | 25079 | 24 | 24 | 24 | 0 | 38 | 0 | 114 | 35415 |
| main | 60 | gbm_quantile_perfect_weather | matched | 0.98 | 145.2 | 25079 | 7 | 7 | 7 | 0 | 7 | 0 | 140 | 23430 |
| main | 60 | gbm_quantile_perfect_weather | matched | 0.99 | 150.6 | 25079 | 3 | 3 | 3 | 0 | 1 | 0 | 127 | 17085 |
| main | 60 | gbm_conformal_perfect_weather | 0.95 | 0.95 | 133.6 | 25079 | 24 | 24 | 24 | 0 | 38 | 0 | 47 | 8205 |
| main | 60 | gbm_conformal_perfect_weather | 0.95 | 0.98 | 145.2 | 25079 | 7 | 7 | 7 | 0 | 7 | 0 | 26 | 2595 |
| main | 60 | gbm_conformal_perfect_weather | 0.95 | 0.99 | 150.6 | 25079 | 3 | 3 | 3 | 0 | 1 | 0 | 11 | 945 |
| main | 60 | gbm_conformal_perfect_weather | 0.98 | 0.95 | 133.6 | 25079 | 23 | 23 | 22 | 0 | 39 | 0 | 80 | 13635 |
| main | 60 | gbm_conformal_perfect_weather | 0.98 | 0.98 | 145.2 | 25079 | 7 | 7 | 7 | 0 | 7 | 0 | 46 | 5460 |
| main | 60 | gbm_conformal_perfect_weather | 0.98 | 0.99 | 150.6 | 25079 | 3 | 3 | 3 | 0 | 1 | 0 | 32 | 2880 |
| main | 60 | gbm_conformal_perfect_weather | matched | 0.95 | 133.6 | 25079 | 22 | 22 | 22 | 0 | 40 | 0 | 115 | 41205 |
| main | 60 | gbm_conformal_perfect_weather | matched | 0.98 | 145.2 | 25079 | 7 | 7 | 7 | 0 | 7 | 0 | 100 | 25755 |
| main | 60 | gbm_conformal_perfect_weather | matched | 0.99 | 150.6 | 25079 | 3 | 3 | 3 | 0 | 1 | 0 | 107 | 19155 |
| main | 1440 | gbm_point | point | 0.95 | 133.6 | 25024 | 1 | 1 | 1 | 0 | 61 | 0 | 0 | 0 |
| main | 1440 | gbm_point | point | 0.98 | 145.2 | 25024 | 0 | 0 | 0 | 0 | 14 | 0 | 0 | 0 |
| main | 1440 | gbm_point | point | 0.99 | 150.6 | 25024 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| main | 1440 | persistence | point | 0.95 | 133.6 | 25024 | 16 | 16 | 16 | 0 | 46 | 0 | 43 | 1185 |
| main | 1440 | persistence | point | 0.98 | 145.2 | 25024 | 2 | 2 | 2 | 0 | 12 | 0 | 9 | 180 |
| main | 1440 | persistence | point | 0.99 | 150.6 | 25024 | 1 | 1 | 1 | 0 | 3 | 0 | 3 | 45 |
| main | 1440 | seasonal_week | point | 0.95 | 133.6 | 25024 | 8 | 8 | 8 | 0 | 54 | 0 | 29 | 1020 |
| main | 1440 | seasonal_week | point | 0.98 | 145.2 | 25024 | 0 | 0 | 0 | 0 | 14 | 0 | 10 | 195 |
| main | 1440 | seasonal_week | point | 0.99 | 150.6 | 25024 | 0 | 0 | 0 | 0 | 4 | 0 | 3 | 45 |
| main | 1440 | pwcf | matched | 0.95 | 133.6 | 25024 | 26 | 26 | 26 | 0 | 36 | 0 | 64 | 22380 |
| main | 1440 | pwcf | matched | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 59 | 12060 |
| main | 1440 | pwcf | matched | 0.99 | 150.6 | 25024 | 3 | 3 | 3 | 0 | 1 | 0 | 49 | 7680 |
| main | 1440 | slot_extreme_28d | matched | 0.95 | 133.6 | 25024 | 24 | 24 | 24 | 0 | 38 | 0 | 146 | 8760 |
| main | 1440 | slot_extreme_28d | matched | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 85 | 2925 |
| main | 1440 | slot_extreme_28d | matched | 0.99 | 150.6 | 25024 | 1 | 1 | 1 | 0 | 3 | 0 | 49 | 735 |
| main | 1440 | gbm_quantile | 0.95 | 0.95 | 133.6 | 25024 | 23 | 23 | 23 | 0 | 39 | 0 | 50 | 10110 |
| main | 1440 | gbm_quantile | 0.95 | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 34 | 3345 |
| main | 1440 | gbm_quantile | 0.95 | 0.99 | 150.6 | 25024 | 1 | 1 | 1 | 0 | 3 | 0 | 16 | 960 |
| main | 1440 | gbm_quantile | 0.98 | 0.95 | 133.6 | 25024 | 27 | 27 | 27 | 0 | 35 | 0 | 111 | 15780 |
| main | 1440 | gbm_quantile | 0.98 | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 69 | 7365 |
| main | 1440 | gbm_quantile | 0.98 | 0.99 | 150.6 | 25024 | 2 | 2 | 2 | 0 | 2 | 0 | 40 | 4095 |
| main | 1440 | gbm_quantile | matched | 0.95 | 133.6 | 25024 | 25 | 25 | 25 | 0 | 37 | 0 | 108 | 40800 |
| main | 1440 | gbm_quantile | matched | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 116 | 25755 |
| main | 1440 | gbm_quantile | matched | 0.99 | 150.6 | 25024 | 3 | 3 | 3 | 0 | 1 | 0 | 132 | 17685 |
| main | 1440 | gbm_conformal | 0.95 | 0.95 | 133.6 | 25024 | 24 | 24 | 24 | 0 | 38 | 0 | 76 | 16380 |
| main | 1440 | gbm_conformal | 0.95 | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 42 | 7185 |
| main | 1440 | gbm_conformal | 0.95 | 0.99 | 150.6 | 25024 | 3 | 3 | 3 | 0 | 1 | 0 | 44 | 4620 |
| main | 1440 | gbm_conformal | 0.98 | 0.95 | 133.6 | 25024 | 25 | 25 | 25 | 0 | 37 | 0 | 103 | 32760 |
| main | 1440 | gbm_conformal | 0.98 | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 97 | 17490 |
| main | 1440 | gbm_conformal | 0.98 | 0.99 | 150.6 | 25024 | 3 | 3 | 3 | 0 | 1 | 0 | 72 | 11145 |
| main | 1440 | gbm_conformal | matched | 0.95 | 133.6 | 25024 | 11 | 11 | 11 | 0 | 51 | 0 | 138 | 63285 |
| main | 1440 | gbm_conformal | matched | 0.98 | 145.2 | 25024 | 6 | 6 | 6 | 0 | 8 | 0 | 143 | 41205 |
| main | 1440 | gbm_conformal | matched | 0.99 | 150.6 | 25024 | 3 | 3 | 3 | 0 | 1 | 0 | 132 | 31230 |
| main | 1440 | pwcf_conformal | 0.95 | 0.95 | 133.6 | 25024 | 19 | 19 | 19 | 0 | 43 | 0 | 23 | 4245 |
| main | 1440 | pwcf_conformal | 0.95 | 0.98 | 145.2 | 25024 | 4 | 4 | 4 | 0 | 10 | 0 | 12 | 1290 |
| main | 1440 | pwcf_conformal | 0.95 | 0.99 | 150.6 | 25024 | 1 | 1 | 1 | 0 | 3 | 0 | 6 | 705 |
| main | 1440 | pwcf_conformal | 0.98 | 0.95 | 133.6 | 25024 | 22 | 22 | 22 | 0 | 40 | 0 | 38 | 9450 |
| main | 1440 | pwcf_conformal | 0.98 | 0.98 | 145.2 | 25024 | 5 | 5 | 5 | 0 | 9 | 0 | 30 | 3765 |
| main | 1440 | pwcf_conformal | 0.98 | 0.99 | 150.6 | 25024 | 1 | 1 | 1 | 0 | 3 | 0 | 18 | 1965 |
| main | 1440 | pwcf_conformal | matched | 0.95 | 133.6 | 25024 | 26 | 26 | 26 | 0 | 36 | 0 | 67 | 21990 |
| main | 1440 | pwcf_conformal | matched | 0.98 | 145.2 | 25024 | 7 | 7 | 7 | 0 | 7 | 0 | 59 | 11535 |
| main | 1440 | pwcf_conformal | matched | 0.99 | 150.6 | 25024 | 3 | 3 | 3 | 0 | 1 | 0 | 47 | 7305 |
| main | 1440 | gbm_quantile_perfect_weather | 0.95 | 0.95 | 133.6 | 24713 | 24 | 24 | 24 | 0 | 38 | 0 | 69 | 10650 |
| main | 1440 | gbm_quantile_perfect_weather | 0.95 | 0.98 | 145.2 | 24713 | 6 | 6 | 6 | 0 | 8 | 0 | 34 | 3360 |
| main | 1440 | gbm_quantile_perfect_weather | 0.95 | 0.99 | 150.6 | 24713 | 2 | 2 | 2 | 0 | 2 | 0 | 15 | 1410 |
| main | 1440 | gbm_quantile_perfect_weather | 0.98 | 0.95 | 133.6 | 24713 | 25 | 25 | 25 | 0 | 37 | 0 | 85 | 16995 |
| main | 1440 | gbm_quantile_perfect_weather | 0.98 | 0.98 | 145.2 | 24713 | 7 | 7 | 7 | 0 | 7 | 0 | 70 | 8040 |
| main | 1440 | gbm_quantile_perfect_weather | 0.98 | 0.99 | 150.6 | 24713 | 3 | 3 | 3 | 0 | 1 | 0 | 48 | 4305 |
| main | 1440 | gbm_quantile_perfect_weather | matched | 0.95 | 133.6 | 24713 | 26 | 26 | 26 | 0 | 36 | 0 | 60 | 30180 |
| main | 1440 | gbm_quantile_perfect_weather | matched | 0.98 | 145.2 | 24713 | 7 | 7 | 7 | 0 | 7 | 0 | 108 | 17490 |
| main | 1440 | gbm_quantile_perfect_weather | matched | 0.99 | 150.6 | 24713 | 3 | 3 | 3 | 0 | 1 | 0 | 93 | 12030 |
| main | 1440 | gbm_conformal_perfect_weather | 0.95 | 0.95 | 133.6 | 24713 | 25 | 25 | 25 | 0 | 37 | 0 | 50 | 10605 |
| main | 1440 | gbm_conformal_perfect_weather | 0.95 | 0.98 | 145.2 | 24713 | 6 | 6 | 6 | 0 | 8 | 0 | 34 | 3285 |
| main | 1440 | gbm_conformal_perfect_weather | 0.95 | 0.99 | 150.6 | 24713 | 2 | 2 | 2 | 0 | 2 | 0 | 14 | 1350 |
| main | 1440 | gbm_conformal_perfect_weather | 0.98 | 0.95 | 133.6 | 24713 | 25 | 25 | 25 | 0 | 37 | 0 | 60 | 17715 |
| main | 1440 | gbm_conformal_perfect_weather | 0.98 | 0.98 | 145.2 | 24713 | 7 | 7 | 7 | 0 | 7 | 0 | 59 | 6945 |
| main | 1440 | gbm_conformal_perfect_weather | 0.98 | 0.99 | 150.6 | 24713 | 3 | 3 | 3 | 0 | 1 | 0 | 36 | 3720 |
| main | 1440 | gbm_conformal_perfect_weather | matched | 0.95 | 133.6 | 24713 | 25 | 25 | 25 | 0 | 37 | 0 | 67 | 29235 |
| main | 1440 | gbm_conformal_perfect_weather | matched | 0.98 | 145.2 | 24713 | 7 | 7 | 7 | 0 | 7 | 0 | 82 | 15840 |
| main | 1440 | gbm_conformal_perfect_weather | matched | 0.99 | 150.6 | 24713 | 3 | 3 | 3 | 0 | 1 | 0 | 66 | 9930 |
| precovid | 15 | gbm_point | point | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 152 | 476 | 1 | 61 | 10455 |
| precovid | 15 | gbm_point | point | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 246 | 644 | 0 | 88 | 12585 |
| precovid | 15 | gbm_point | point | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 270 | 690 | 0 | 105 | 13125 |
| precovid | 15 | persistence | point | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 405 | 223 | 1 | 225 | 9450 |
| precovid | 15 | persistence | point | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 521 | 369 | 0 | 370 | 13350 |
| precovid | 15 | persistence | point | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 514 | 446 | 0 | 445 | 14385 |
| precovid | 15 | seasonal_week | point | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 231 | 397 | 1 | 387 | 19140 |
| precovid | 15 | seasonal_week | point | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 334 | 556 | 0 | 541 | 30180 |
| precovid | 15 | seasonal_week | point | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 322 | 638 | 0 | 613 | 31035 |
| precovid | 15 | pwcf | matched | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 4 | 624 | 1 | 0 | 30930 |
| precovid | 15 | pwcf | matched | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 5 | 885 | 0 | 0 | 66750 |
| precovid | 15 | pwcf | matched | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 8 | 952 | 0 | 2 | 89265 |
| precovid | 15 | slot_extreme_28d | matched | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 9 | 619 | 1 | 2 | 30900 |
| precovid | 15 | slot_extreme_28d | matched | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 42 | 848 | 0 | 80 | 63885 |
| precovid | 15 | slot_extreme_28d | matched | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 81 | 879 | 0 | 151 | 80805 |
| precovid | 15 | gbm_quantile | 0.95 | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 57 | 571 | 1 | 49 | 26085 |
| precovid | 15 | gbm_quantile | 0.95 | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 110 | 780 | 0 | 168 | 45870 |
| precovid | 15 | gbm_quantile | 0.95 | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 144 | 816 | 0 | 204 | 50760 |
| precovid | 15 | gbm_quantile | 0.98 | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 42 | 586 | 1 | 35 | 27210 |
| precovid | 15 | gbm_quantile | 0.98 | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 80 | 810 | 0 | 124 | 51690 |
| precovid | 15 | gbm_quantile | 0.98 | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 127 | 833 | 0 | 255 | 61815 |
| precovid | 15 | gbm_quantile | matched | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 22 | 606 | 1 | 11 | 29865 |
| precovid | 15 | gbm_quantile | matched | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 51 | 839 | 0 | 70 | 61125 |
| precovid | 15 | gbm_quantile | matched | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 64 | 896 | 0 | 116 | 77925 |
| precovid | 15 | gbm_conformal | 0.95 | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 71 | 557 | 1 | 60 | 22245 |
| precovid | 15 | gbm_conformal | 0.95 | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 135 | 755 | 0 | 110 | 36135 |
| precovid | 15 | gbm_conformal | 0.95 | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 161 | 799 | 0 | 126 | 39195 |
| precovid | 15 | gbm_conformal | 0.98 | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 55 | 573 | 1 | 48 | 25035 |
| precovid | 15 | gbm_conformal | 0.98 | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 101 | 789 | 0 | 81 | 43875 |
| precovid | 15 | gbm_conformal | 0.98 | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 140 | 820 | 0 | 134 | 48855 |
| precovid | 15 | gbm_conformal | matched | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 33 | 595 | 1 | 21 | 28410 |
| precovid | 15 | gbm_conformal | matched | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 68 | 822 | 0 | 94 | 54570 |
| precovid | 15 | gbm_conformal | matched | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 96 | 864 | 0 | 95 | 65820 |
| precovid | 15 | pwcf_conformal | 0.95 | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 4 | 624 | 1 | 0 | 30930 |
| precovid | 15 | pwcf_conformal | 0.95 | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 12 | 878 | 0 | 3 | 65715 |
| precovid | 15 | pwcf_conformal | 0.95 | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 32 | 928 | 0 | 33 | 84105 |
| precovid | 15 | pwcf_conformal | 0.98 | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 4 | 624 | 1 | 0 | 30930 |
| precovid | 15 | pwcf_conformal | 0.98 | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 9 | 881 | 0 | 2 | 66255 |
| precovid | 15 | pwcf_conformal | 0.98 | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 17 | 943 | 0 | 14 | 87540 |
| precovid | 15 | pwcf_conformal | matched | 0.95 | 79.08 | 11472 | 0 | 0 | 0 | 4 | 624 | 1 | 0 | 30930 |
| precovid | 15 | pwcf_conformal | matched | 0.98 | 93.42 | 11472 | 0 | 0 | 0 | 5 | 885 | 0 | 0 | 66750 |
| precovid | 15 | pwcf_conformal | matched | 0.99 | 101.3 | 11472 | 0 | 0 | 0 | 8 | 952 | 0 | 2 | 89265 |
| precovid | 15 | gbm_quantile_perfect_weather | 0.95 | 0.95 | 79.08 | 11468 | 0 | 0 | 0 | 50 | 577 | 1 | 32 | 26685 |
| precovid | 15 | gbm_quantile_perfect_weather | 0.95 | 0.98 | 93.42 | 11468 | 0 | 0 | 0 | 97 | 793 | 0 | 152 | 46740 |
| precovid | 15 | gbm_quantile_perfect_weather | 0.95 | 0.99 | 101.3 | 11468 | 0 | 0 | 0 | 134 | 825 | 0 | 187 | 52230 |
| precovid | 15 | gbm_quantile_perfect_weather | 0.98 | 0.95 | 79.08 | 11468 | 0 | 0 | 0 | 39 | 588 | 1 | 29 | 27525 |
| precovid | 15 | gbm_quantile_perfect_weather | 0.98 | 0.98 | 93.42 | 11468 | 0 | 0 | 0 | 78 | 812 | 0 | 139 | 51975 |
| precovid | 15 | gbm_quantile_perfect_weather | 0.98 | 0.99 | 101.3 | 11468 | 0 | 0 | 0 | 120 | 839 | 0 | 201 | 62925 |
| precovid | 15 | gbm_quantile_perfect_weather | matched | 0.95 | 79.08 | 11468 | 0 | 0 | 0 | 21 | 606 | 1 | 11 | 29850 |
| precovid | 15 | gbm_quantile_perfect_weather | matched | 0.98 | 93.42 | 11468 | 0 | 0 | 0 | 46 | 844 | 0 | 66 | 61290 |
| precovid | 15 | gbm_quantile_perfect_weather | matched | 0.99 | 101.3 | 11468 | 0 | 0 | 0 | 67 | 892 | 0 | 126 | 77220 |
| precovid | 15 | gbm_conformal_perfect_weather | 0.95 | 0.95 | 79.08 | 11468 | 0 | 0 | 0 | 70 | 557 | 1 | 59 | 22170 |
| precovid | 15 | gbm_conformal_perfect_weather | 0.95 | 0.98 | 93.42 | 11468 | 0 | 0 | 0 | 138 | 752 | 0 | 120 | 35505 |
| precovid | 15 | gbm_conformal_perfect_weather | 0.95 | 0.99 | 101.3 | 11468 | 0 | 0 | 0 | 161 | 798 | 0 | 120 | 38640 |
| precovid | 15 | gbm_conformal_perfect_weather | 0.98 | 0.95 | 79.08 | 11468 | 0 | 0 | 0 | 53 | 574 | 1 | 50 | 25290 |
| precovid | 15 | gbm_conformal_perfect_weather | 0.98 | 0.98 | 93.42 | 11468 | 0 | 0 | 0 | 95 | 795 | 0 | 94 | 44145 |
| precovid | 15 | gbm_conformal_perfect_weather | 0.98 | 0.99 | 101.3 | 11468 | 0 | 0 | 0 | 135 | 824 | 0 | 139 | 48915 |
| precovid | 15 | gbm_conformal_perfect_weather | matched | 0.95 | 79.08 | 11468 | 0 | 0 | 0 | 31 | 596 | 1 | 23 | 28335 |
| precovid | 15 | gbm_conformal_perfect_weather | matched | 0.98 | 93.42 | 11468 | 0 | 0 | 0 | 67 | 823 | 0 | 76 | 54450 |
| precovid | 15 | gbm_conformal_perfect_weather | matched | 0.99 | 101.3 | 11468 | 0 | 0 | 0 | 96 | 863 | 0 | 105 | 65370 |
| precovid | 60 | gbm_point | point | 0.95 | 79.08 | 11469 | 143 | 143 | 133 | 19 | 466 | 2 | 51 | 12150 |
| precovid | 60 | gbm_point | point | 0.98 | 93.42 | 11469 | 220 | 220 | 207 | 27 | 642 | 0 | 85 | 14775 |
| precovid | 60 | gbm_point | point | 0.99 | 101.3 | 11469 | 232 | 232 | 215 | 27 | 702 | 0 | 99 | 14265 |
| precovid | 60 | persistence | point | 0.95 | 79.08 | 11469 | 379 | 379 | 347 | 45 | 204 | 2 | 205 | 11925 |
| precovid | 60 | persistence | point | 0.98 | 93.42 | 11469 | 467 | 467 | 429 | 61 | 361 | 0 | 363 | 16875 |
| precovid | 60 | persistence | point | 0.99 | 101.3 | 11469 | 477 | 477 | 430 | 51 | 433 | 0 | 431 | 18270 |
| precovid | 60 | seasonal_week | point | 0.95 | 79.08 | 11469 | 192 | 192 | 170 | 38 | 398 | 2 | 387 | 19095 |
| precovid | 60 | seasonal_week | point | 0.98 | 93.42 | 11469 | 282 | 282 | 255 | 52 | 555 | 0 | 541 | 30180 |
| precovid | 60 | seasonal_week | point | 0.99 | 101.3 | 11469 | 273 | 273 | 253 | 49 | 639 | 0 | 612 | 31035 |
| precovid | 60 | pwcf | matched | 0.95 | 79.08 | 11469 | 3 | 3 | 3 | 0 | 625 | 2 | 0 | 30870 |
| precovid | 60 | pwcf | matched | 0.98 | 93.42 | 11469 | 6 | 6 | 6 | 0 | 883 | 0 | 0 | 66645 |
| precovid | 60 | pwcf | matched | 0.99 | 101.3 | 11469 | 8 | 8 | 8 | 0 | 953 | 0 | 3 | 89175 |
| precovid | 60 | slot_extreme_28d | matched | 0.95 | 79.08 | 11469 | 8 | 8 | 8 | 0 | 620 | 2 | 2 | 30840 |
| precovid | 60 | slot_extreme_28d | matched | 0.98 | 93.42 | 11469 | 40 | 40 | 39 | 2 | 847 | 0 | 80 | 63840 |
| precovid | 60 | slot_extreme_28d | matched | 0.99 | 101.3 | 11469 | 75 | 75 | 74 | 6 | 880 | 0 | 151 | 80790 |
| precovid | 60 | gbm_quantile | 0.95 | 0.95 | 79.08 | 11469 | 27 | 27 | 27 | 0 | 601 | 2 | 18 | 28095 |
| precovid | 60 | gbm_quantile | 0.95 | 0.98 | 93.42 | 11469 | 83 | 83 | 83 | 0 | 806 | 0 | 106 | 49380 |
| precovid | 60 | gbm_quantile | 0.95 | 0.99 | 101.3 | 11469 | 123 | 123 | 121 | 0 | 838 | 0 | 148 | 56040 |
| precovid | 60 | gbm_quantile | 0.98 | 0.95 | 79.08 | 11469 | 17 | 17 | 17 | 0 | 611 | 2 | 10 | 30030 |
| precovid | 60 | gbm_quantile | 0.98 | 0.98 | 93.42 | 11469 | 59 | 59 | 59 | 0 | 830 | 0 | 100 | 56610 |
| precovid | 60 | gbm_quantile | 0.98 | 0.99 | 101.3 | 11469 | 107 | 107 | 107 | 0 | 854 | 0 | 167 | 64950 |
| precovid | 60 | gbm_quantile | matched | 0.95 | 79.08 | 11469 | 5 | 5 | 5 | 0 | 623 | 2 | 0 | 30795 |
| precovid | 60 | gbm_quantile | matched | 0.98 | 93.42 | 11469 | 24 | 24 | 24 | 0 | 865 | 0 | 16 | 64170 |
| precovid | 60 | gbm_quantile | matched | 0.99 | 101.3 | 11469 | 48 | 48 | 48 | 0 | 913 | 0 | 84 | 81375 |
| precovid | 60 | gbm_conformal | 0.95 | 0.95 | 79.08 | 11469 | 51 | 51 | 51 | 1 | 576 | 2 | 30 | 25755 |
| precovid | 60 | gbm_conformal | 0.95 | 0.98 | 93.42 | 11469 | 109 | 109 | 107 | 1 | 779 | 0 | 97 | 44175 |
| precovid | 60 | gbm_conformal | 0.95 | 0.99 | 101.3 | 11469 | 136 | 136 | 133 | 2 | 823 | 0 | 133 | 48420 |
| precovid | 60 | gbm_conformal | 0.98 | 0.95 | 79.08 | 11469 | 26 | 26 | 26 | 0 | 602 | 2 | 19 | 28020 |
| precovid | 60 | gbm_conformal | 0.98 | 0.98 | 93.42 | 11469 | 79 | 79 | 79 | 0 | 810 | 0 | 73 | 50910 |
| precovid | 60 | gbm_conformal | 0.98 | 0.99 | 101.3 | 11469 | 120 | 120 | 119 | 0 | 841 | 0 | 130 | 59100 |
| precovid | 60 | gbm_conformal | matched | 0.95 | 79.08 | 11469 | 21 | 21 | 21 | 0 | 607 | 2 | 12 | 29550 |
| precovid | 60 | gbm_conformal | matched | 0.98 | 93.42 | 11469 | 58 | 58 | 58 | 0 | 831 | 0 | 65 | 57450 |
| precovid | 60 | gbm_conformal | matched | 0.99 | 101.3 | 11469 | 75 | 75 | 75 | 0 | 886 | 0 | 109 | 70335 |
| precovid | 60 | pwcf_conformal | 0.95 | 0.95 | 79.08 | 11469 | 3 | 3 | 3 | 0 | 625 | 2 | 0 | 30870 |
| precovid | 60 | pwcf_conformal | 0.95 | 0.98 | 93.42 | 11469 | 9 | 9 | 9 | 0 | 880 | 0 | 3 | 65925 |
| precovid | 60 | pwcf_conformal | 0.95 | 0.99 | 101.3 | 11469 | 27 | 27 | 27 | 0 | 934 | 0 | 25 | 86085 |
| precovid | 60 | pwcf_conformal | 0.98 | 0.95 | 79.08 | 11469 | 3 | 3 | 3 | 0 | 625 | 2 | 0 | 30870 |
| precovid | 60 | pwcf_conformal | 0.98 | 0.98 | 93.42 | 11469 | 8 | 8 | 8 | 0 | 881 | 0 | 4 | 66360 |
| precovid | 60 | pwcf_conformal | 0.98 | 0.99 | 101.3 | 11469 | 11 | 11 | 11 | 0 | 950 | 0 | 6 | 88545 |
| precovid | 60 | pwcf_conformal | matched | 0.95 | 79.08 | 11469 | 3 | 3 | 3 | 0 | 625 | 2 | 0 | 30870 |
| precovid | 60 | pwcf_conformal | matched | 0.98 | 93.42 | 11469 | 6 | 6 | 6 | 0 | 883 | 0 | 0 | 66645 |
| precovid | 60 | pwcf_conformal | matched | 0.99 | 101.3 | 11469 | 8 | 8 | 8 | 0 | 953 | 0 | 3 | 89175 |
| precovid | 60 | gbm_quantile_perfect_weather | 0.95 | 0.95 | 79.08 | 11462 | 34 | 34 | 34 | 0 | 591 | 5 | 30 | 27375 |
| precovid | 60 | gbm_quantile_perfect_weather | 0.95 | 0.98 | 93.42 | 11462 | 93 | 93 | 93 | 0 | 796 | 0 | 85 | 47025 |
| precovid | 60 | gbm_quantile_perfect_weather | 0.95 | 0.99 | 101.3 | 11462 | 129 | 129 | 128 | 2 | 828 | 0 | 145 | 53400 |
| precovid | 60 | gbm_quantile_perfect_weather | 0.98 | 0.95 | 79.08 | 11462 | 15 | 15 | 15 | 0 | 610 | 5 | 10 | 29715 |
| precovid | 60 | gbm_quantile_perfect_weather | 0.98 | 0.98 | 93.42 | 11462 | 56 | 56 | 56 | 0 | 833 | 0 | 91 | 56070 |
| precovid | 60 | gbm_quantile_perfect_weather | 0.98 | 0.99 | 101.3 | 11462 | 100 | 100 | 100 | 0 | 859 | 0 | 125 | 64530 |
| precovid | 60 | gbm_quantile_perfect_weather | matched | 0.95 | 79.08 | 11462 | 5 | 5 | 5 | 0 | 620 | 5 | 1 | 30780 |
| precovid | 60 | gbm_quantile_perfect_weather | matched | 0.98 | 93.42 | 11462 | 25 | 25 | 25 | 0 | 864 | 0 | 20 | 63510 |
| precovid | 60 | gbm_quantile_perfect_weather | matched | 0.99 | 101.3 | 11462 | 50 | 50 | 50 | 0 | 909 | 0 | 96 | 80100 |
| precovid | 60 | gbm_conformal_perfect_weather | 0.95 | 0.95 | 79.08 | 11462 | 50 | 50 | 50 | 0 | 575 | 5 | 29 | 25005 |
| precovid | 60 | gbm_conformal_perfect_weather | 0.95 | 0.98 | 93.42 | 11462 | 114 | 114 | 111 | 1 | 774 | 0 | 91 | 41415 |
| precovid | 60 | gbm_conformal_perfect_weather | 0.95 | 0.99 | 101.3 | 11462 | 142 | 142 | 138 | 1 | 816 | 0 | 133 | 45390 |
| precovid | 60 | gbm_conformal_perfect_weather | 0.98 | 0.95 | 79.08 | 11462 | 30 | 30 | 30 | 0 | 595 | 5 | 18 | 27375 |
| precovid | 60 | gbm_conformal_perfect_weather | 0.98 | 0.98 | 93.42 | 11462 | 79 | 79 | 79 | 1 | 809 | 0 | 69 | 49050 |
| precovid | 60 | gbm_conformal_perfect_weather | 0.98 | 0.99 | 101.3 | 11462 | 123 | 123 | 123 | 1 | 835 | 0 | 118 | 56175 |
| precovid | 60 | gbm_conformal_perfect_weather | matched | 0.95 | 79.08 | 11462 | 21 | 21 | 21 | 0 | 604 | 5 | 10 | 28935 |
| precovid | 60 | gbm_conformal_perfect_weather | matched | 0.98 | 93.42 | 11462 | 54 | 54 | 54 | 0 | 835 | 0 | 64 | 55560 |
| precovid | 60 | gbm_conformal_perfect_weather | matched | 0.99 | 101.3 | 11462 | 81 | 81 | 81 | 1 | 877 | 0 | 109 | 67860 |
| precovid | 1440 | gbm_point | point | 0.95 | 79.08 | 11377 | 130 | 130 | 130 | 1 | 495 | 2 | 52 | 20400 |
| precovid | 1440 | gbm_point | point | 0.98 | 93.42 | 11377 | 219 | 219 | 219 | 0 | 658 | 0 | 114 | 23760 |
| precovid | 1440 | gbm_point | point | 0.99 | 101.3 | 11377 | 221 | 221 | 221 | 0 | 727 | 0 | 103 | 19665 |
| precovid | 1440 | persistence | point | 0.95 | 79.08 | 11377 | 296 | 296 | 296 | 0 | 330 | 2 | 325 | 16905 |
| precovid | 1440 | persistence | point | 0.98 | 93.42 | 11377 | 395 | 395 | 395 | 0 | 482 | 0 | 486 | 23835 |
| precovid | 1440 | persistence | point | 0.99 | 101.3 | 11377 | 396 | 396 | 396 | 0 | 552 | 0 | 556 | 24045 |
| precovid | 1440 | seasonal_week | point | 0.95 | 79.08 | 11377 | 225 | 225 | 225 | 2 | 399 | 2 | 383 | 19080 |
| precovid | 1440 | seasonal_week | point | 0.98 | 93.42 | 11377 | 334 | 334 | 334 | 0 | 543 | 0 | 540 | 30150 |
| precovid | 1440 | seasonal_week | point | 0.99 | 101.3 | 11377 | 322 | 322 | 322 | 0 | 626 | 0 | 610 | 31035 |
| precovid | 1440 | pwcf | matched | 0.95 | 79.08 | 11377 | 3 | 3 | 3 | 0 | 623 | 2 | 0 | 30630 |
| precovid | 1440 | pwcf | matched | 0.98 | 93.42 | 11377 | 5 | 5 | 5 | 0 | 872 | 0 | 0 | 65940 |
| precovid | 1440 | pwcf | matched | 0.99 | 101.3 | 11377 | 8 | 8 | 8 | 0 | 940 | 0 | 3 | 88425 |
| precovid | 1440 | slot_extreme_28d | matched | 0.95 | 79.08 | 11377 | 5 | 5 | 5 | 0 | 621 | 2 | 0 | 30615 |
| precovid | 1440 | slot_extreme_28d | matched | 0.98 | 93.42 | 11377 | 40 | 40 | 40 | 0 | 837 | 0 | 77 | 63360 |
| precovid | 1440 | slot_extreme_28d | matched | 0.99 | 101.3 | 11377 | 79 | 79 | 79 | 0 | 869 | 0 | 143 | 80520 |
| precovid | 1440 | gbm_quantile | 0.95 | 0.95 | 79.08 | 11377 | 12 | 12 | 12 | 0 | 614 | 2 | 2 | 30075 |
| precovid | 1440 | gbm_quantile | 0.95 | 0.98 | 93.42 | 11377 | 48 | 48 | 48 | 0 | 829 | 0 | 23 | 61020 |
| precovid | 1440 | gbm_quantile | 0.95 | 0.99 | 101.3 | 11377 | 94 | 94 | 94 | 0 | 854 | 0 | 88 | 73350 |
| precovid | 1440 | gbm_quantile | 0.98 | 0.95 | 79.08 | 11377 | 4 | 4 | 4 | 0 | 622 | 2 | 0 | 30615 |
| precovid | 1440 | gbm_quantile | 0.98 | 0.98 | 93.42 | 11377 | 17 | 17 | 17 | 0 | 860 | 0 | 19 | 64095 |
| precovid | 1440 | gbm_quantile | 0.98 | 0.99 | 101.3 | 11377 | 39 | 39 | 39 | 0 | 909 | 0 | 48 | 82950 |
| precovid | 1440 | gbm_quantile | matched | 0.95 | 79.08 | 11377 | 3 | 3 | 3 | 0 | 623 | 2 | 0 | 30630 |
| precovid | 1440 | gbm_quantile | matched | 0.98 | 93.42 | 11377 | 13 | 13 | 13 | 0 | 864 | 0 | 7 | 65100 |
| precovid | 1440 | gbm_quantile | matched | 0.99 | 101.3 | 11377 | 24 | 24 | 24 | 0 | 924 | 0 | 20 | 85725 |
| precovid | 1440 | gbm_conformal | 0.95 | 0.95 | 79.08 | 11377 | 25 | 25 | 25 | 0 | 601 | 2 | 4 | 29250 |
| precovid | 1440 | gbm_conformal | 0.95 | 0.98 | 93.42 | 11377 | 59 | 59 | 59 | 0 | 818 | 0 | 34 | 59715 |
| precovid | 1440 | gbm_conformal | 0.95 | 0.99 | 101.3 | 11377 | 89 | 89 | 89 | 0 | 859 | 0 | 74 | 74145 |
| precovid | 1440 | gbm_conformal | 0.98 | 0.95 | 79.08 | 11377 | 12 | 12 | 12 | 0 | 614 | 2 | 7 | 30060 |
| precovid | 1440 | gbm_conformal | 0.98 | 0.98 | 93.42 | 11377 | 37 | 37 | 37 | 0 | 840 | 0 | 18 | 63075 |
| precovid | 1440 | gbm_conformal | 0.98 | 0.99 | 101.3 | 11377 | 53 | 53 | 53 | 0 | 895 | 0 | 39 | 81645 |
| precovid | 1440 | gbm_conformal | matched | 0.95 | 79.08 | 11377 | 12 | 12 | 12 | 0 | 614 | 2 | 4 | 29670 |
| precovid | 1440 | gbm_conformal | matched | 0.98 | 93.42 | 11377 | 44 | 44 | 44 | 0 | 833 | 0 | 27 | 61950 |
| precovid | 1440 | gbm_conformal | matched | 0.99 | 101.3 | 11377 | 59 | 59 | 59 | 0 | 889 | 0 | 44 | 79770 |
| precovid | 1440 | pwcf_conformal | 0.95 | 0.95 | 79.08 | 11377 | 3 | 3 | 3 | 0 | 623 | 2 | 0 | 30630 |
| precovid | 1440 | pwcf_conformal | 0.95 | 0.98 | 93.42 | 11377 | 9 | 9 | 9 | 0 | 868 | 0 | 1 | 65865 |
| precovid | 1440 | pwcf_conformal | 0.95 | 0.99 | 101.3 | 11377 | 9 | 9 | 9 | 0 | 939 | 0 | 5 | 87960 |
| precovid | 1440 | pwcf_conformal | 0.98 | 0.95 | 79.08 | 11377 | 3 | 3 | 3 | 0 | 623 | 2 | 0 | 30630 |
| precovid | 1440 | pwcf_conformal | 0.98 | 0.98 | 93.42 | 11377 | 5 | 5 | 5 | 0 | 872 | 0 | 0 | 65940 |
| precovid | 1440 | pwcf_conformal | 0.98 | 0.99 | 101.3 | 11377 | 7 | 7 | 7 | 0 | 941 | 0 | 3 | 88650 |
| precovid | 1440 | pwcf_conformal | matched | 0.95 | 79.08 | 11377 | 3 | 3 | 3 | 0 | 623 | 2 | 0 | 30630 |
| precovid | 1440 | pwcf_conformal | matched | 0.98 | 93.42 | 11377 | 5 | 5 | 5 | 0 | 872 | 0 | 0 | 65940 |
| precovid | 1440 | pwcf_conformal | matched | 0.99 | 101.3 | 11377 | 8 | 8 | 8 | 0 | 940 | 0 | 3 | 88425 |
| precovid | 1440 | gbm_quantile_perfect_weather | 0.95 | 0.95 | 79.08 | 11278 | 21 | 21 | 21 | 0 | 598 | 5 | 19 | 27810 |
| precovid | 1440 | gbm_quantile_perfect_weather | 0.95 | 0.98 | 93.42 | 11278 | 68 | 68 | 68 | 0 | 798 | 0 | 64 | 52125 |
| precovid | 1440 | gbm_quantile_perfect_weather | 0.95 | 0.99 | 101.3 | 11278 | 114 | 114 | 114 | 0 | 826 | 0 | 84 | 60240 |
| precovid | 1440 | gbm_quantile_perfect_weather | 0.98 | 0.95 | 79.08 | 11278 | 12 | 12 | 12 | 0 | 607 | 5 | 5 | 29745 |
| precovid | 1440 | gbm_quantile_perfect_weather | 0.98 | 0.98 | 93.42 | 11278 | 30 | 30 | 30 | 0 | 836 | 0 | 23 | 59370 |
| precovid | 1440 | gbm_quantile_perfect_weather | 0.98 | 0.99 | 101.3 | 11278 | 74 | 74 | 74 | 0 | 866 | 0 | 81 | 72675 |
| precovid | 1440 | gbm_quantile_perfect_weather | matched | 0.95 | 79.08 | 11278 | 5 | 5 | 5 | 0 | 614 | 5 | 2 | 30165 |
| precovid | 1440 | gbm_quantile_perfect_weather | matched | 0.98 | 93.42 | 11278 | 21 | 21 | 21 | 0 | 845 | 0 | 14 | 61755 |
| precovid | 1440 | gbm_quantile_perfect_weather | matched | 0.99 | 101.3 | 11278 | 40 | 40 | 40 | 0 | 900 | 0 | 39 | 79590 |
| precovid | 1440 | gbm_conformal_perfect_weather | 0.95 | 0.95 | 79.08 | 11278 | 27 | 27 | 27 | 0 | 592 | 5 | 13 | 26700 |
| precovid | 1440 | gbm_conformal_perfect_weather | 0.95 | 0.98 | 93.42 | 11278 | 80 | 80 | 80 | 0 | 786 | 0 | 61 | 47640 |
| precovid | 1440 | gbm_conformal_perfect_weather | 0.95 | 0.99 | 101.3 | 11278 | 128 | 128 | 128 | 0 | 812 | 0 | 97 | 53100 |
| precovid | 1440 | gbm_conformal_perfect_weather | 0.98 | 0.95 | 79.08 | 11278 | 17 | 17 | 17 | 0 | 602 | 5 | 8 | 28695 |
| precovid | 1440 | gbm_conformal_perfect_weather | 0.98 | 0.98 | 93.42 | 11278 | 54 | 54 | 54 | 0 | 812 | 0 | 33 | 54555 |
| precovid | 1440 | gbm_conformal_perfect_weather | 0.98 | 0.99 | 101.3 | 11278 | 81 | 81 | 81 | 0 | 859 | 0 | 63 | 64950 |
| precovid | 1440 | gbm_conformal_perfect_weather | matched | 0.95 | 79.08 | 11278 | 20 | 20 | 20 | 0 | 599 | 5 | 9 | 28080 |
| precovid | 1440 | gbm_conformal_perfect_weather | matched | 0.98 | 93.42 | 11278 | 64 | 64 | 64 | 0 | 802 | 0 | 37 | 52590 |
| precovid | 1440 | gbm_conformal_perfect_weather | matched | 0.99 | 101.3 | 11278 | 99 | 99 | 99 | 0 | 841 | 0 | 72 | 60600 |

Split precovid: not comparable. Its validation part lies in another season than its test part, so the validation p99 is not a peak level for the test part; its rows are shown but not used for the peak finding.

## Heat pumps

Per home: skill = 1 - pinball(model) / pinball(persistence) at the same level and steps; margin = mean unused headroom of the bound (kW) at the matched level; relative_margin = that margin divided by the home's train-period mean of the same target (the headline margin row: a larger load alone does not count as harder; a home whose mean is not above 0 is left out). Difference = home_total minus home_household, paired per home on the same forecast times (the steps both targets have); p from the two-sided Wilcoxon signed-rank test over the n homes with a value for both targets, of which n effective have a non-zero difference (the test drops zero differences). Winter: target time in Dec-Feb (local). The skill headline is level 0.98, the same level for both targets. matched*: each target at its own matched level (each matches pwcf's validation success separately), so the two levels can differ.

| window | horizon min | model | level | metric | part | n homes | n effective | median home_total | median home_household | median difference | difference q25 | difference q75 | Wilcoxon p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 15 | pwcf | matched* | skill | all | 25 | 25 | 0.8377 | 0.6223 | 0.2283 | 0.2024 | 0.2674 | 5.96e-08 |
| main | 15 | pwcf | matched* | skill | winter | 22 | 22 | 0.9098 | 0.6176 | 0.2934 | 0.2301 | 0.3363 | 4.768e-07 |
| main | 15 | pwcf | matched* | skill | rest | 25 | 25 | 0.8164 | 0.6155 | 0.2104 | 0.1833 | 0.2307 | 5.96e-08 |
| main | 15 | pwcf | matched | relative_margin | all | 25 | 25 | 2.382 | 3.219 | -0.7197 | -1.493 | -0.1561 | 0.001816 |
| main | 15 | pwcf | matched | relative_margin | winter | 22 | 22 | 3.385 | 3.363 | -0.06458 | -0.8395 | 0.4973 | 0.8486 |
| main | 15 | pwcf | matched | relative_margin | rest | 25 | 25 | 2.322 | 3.197 | -0.8086 | -1.561 | -0.3995 | 1.234e-05 |
| main | 15 | pwcf | matched | margin | all | 25 | 25 | 1.833 | 0.9577 | 0.7202 | 0.5725 | 0.9707 | 5.96e-08 |
| main | 15 | pwcf | matched | margin | winter | 22 | 22 | 2.203 | 0.9517 | 1.116 | 0.9065 | 1.405 | 4.768e-07 |
| main | 15 | pwcf | matched | margin | rest | 25 | 25 | 1.825 | 0.9694 | 0.6566 | 0.4397 | 0.8694 | 5.96e-08 |
| main | 15 | gbm_quantile | 0.98 | skill | all | 25 | 25 | 0.7839 | 0.6981 | 0.09798 | 0.07167 | 0.1322 | 1.192e-07 |
| main | 15 | gbm_quantile | 0.98 | skill | winter | 22 | 22 | 0.8559 | 0.7082 | 0.1547 | 0.1252 | 0.1899 | 4.768e-07 |
| main | 15 | gbm_quantile | 0.98 | skill | rest | 25 | 25 | 0.758 | 0.6931 | 0.06483 | 0.04132 | 0.1154 | 8.345e-07 |
| main | 15 | gbm_quantile | matched* | skill | all | 25 | 25 | 0.8642 | 0.736 | 0.1413 | 0.1123 | 0.1611 | 5.96e-08 |
| main | 15 | gbm_quantile | matched* | skill | winter | 22 | 22 | 0.9157 | 0.7442 | 0.1767 | 0.1402 | 0.202 | 4.768e-07 |
| main | 15 | gbm_quantile | matched* | skill | rest | 25 | 25 | 0.8548 | 0.7312 | 0.1223 | 0.09893 | 0.1394 | 5.96e-08 |
| main | 15 | gbm_quantile | matched | relative_margin | all | 25 | 25 | 2.358 | 2.282 | -0.02988 | -0.2821 | 0.4249 | 0.7712 |
| main | 15 | gbm_quantile | matched | relative_margin | winter | 22 | 22 | 3.306 | 2.406 | 0.5026 | 0.1919 | 1.218 | 0.002505 |
| main | 15 | gbm_quantile | matched | relative_margin | rest | 25 | 25 | 2.312 | 2.288 | -0.1079 | -0.3536 | 0.2663 | 0.5249 |
| main | 15 | gbm_quantile | matched | margin | all | 25 | 25 | 1.606 | 0.6903 | 0.929 | 0.7432 | 1.093 | 5.96e-08 |
| main | 15 | gbm_quantile | matched | margin | winter | 22 | 22 | 2.116 | 0.7389 | 1.373 | 1.222 | 1.552 | 4.768e-07 |
| main | 15 | gbm_quantile | matched | margin | rest | 25 | 25 | 1.558 | 0.672 | 0.8554 | 0.6893 | 1.024 | 5.96e-08 |
| main | 15 | gbm_conformal | 0.98 | skill | all | 25 | 25 | 0.7346 | 0.5742 | 0.189 | 0.1332 | 0.2237 | 1.192e-07 |
| main | 15 | gbm_conformal | 0.98 | skill | winter | 22 | 22 | 0.8451 | 0.5661 | 0.2831 | 0.2229 | 0.3433 | 4.768e-07 |
| main | 15 | gbm_conformal | 0.98 | skill | rest | 25 | 25 | 0.6933 | 0.5716 | 0.1483 | 0.1066 | 0.1894 | 4.172e-07 |
| main | 15 | gbm_conformal | matched* | skill | all | 25 | 25 | 0.8315 | 0.6325 | 0.2206 | 0.1909 | 0.2572 | 5.96e-08 |
| main | 15 | gbm_conformal | matched* | skill | winter | 22 | 22 | 0.9052 | 0.6214 | 0.2865 | 0.2481 | 0.3244 | 4.768e-07 |
| main | 15 | gbm_conformal | matched* | skill | rest | 25 | 25 | 0.8059 | 0.6283 | 0.1946 | 0.1715 | 0.2231 | 5.96e-08 |
| main | 15 | gbm_conformal | matched | relative_margin | all | 25 | 25 | 3.688 | 3.573 | -0.3017 | -0.9065 | 0.4401 | 0.1485 |
| main | 15 | gbm_conformal | matched | relative_margin | winter | 22 | 22 | 4.186 | 3.687 | -0.2923 | -1.299 | 0.5857 | 0.2221 |
| main | 15 | gbm_conformal | matched | relative_margin | rest | 25 | 25 | 3.687 | 3.574 | -0.2937 | -0.9098 | 0.4392 | 0.1409 |
| main | 15 | gbm_conformal | matched | margin | all | 25 | 25 | 2.436 | 1.133 | 1.299 | 1.293 | 1.306 | 5.96e-08 |
| main | 15 | gbm_conformal | matched | margin | winter | 22 | 22 | 2.434 | 1.132 | 1.301 | 1.293 | 1.32 | 4.768e-07 |
| main | 15 | gbm_conformal | matched | margin | rest | 25 | 25 | 2.434 | 1.133 | 1.297 | 1.291 | 1.302 | 5.96e-08 |
| precovid | 15 | pwcf | matched* | skill | all | 25 | 25 | 0.8375 | 0.6132 | 0.2354 | 0.209 | 0.2998 | 5.96e-08 |
| precovid | 15 | pwcf | matched* | skill | winter | 24 | 24 | 0.8461 | 0.6079 | 0.2422 | 0.2038 | 0.3062 | 2.384e-07 |
| precovid | 15 | pwcf | matched* | skill | rest | 25 | 25 | 0.8252 | 0.6024 | 0.2257 | 0.197 | 0.2921 | 5.96e-08 |
| precovid | 15 | pwcf | matched | relative_margin | all | 25 | 25 | 3.367 | 3.532 | 0.1116 | -0.4548 | 0.7364 | 0.9578 |
| precovid | 15 | pwcf | matched | relative_margin | winter | 24 | 24 | 3.274 | 3.407 | 0.1534 | -0.6632 | 0.9248 | 0.5457 |
| precovid | 15 | pwcf | matched | relative_margin | rest | 25 | 25 | 3.521 | 3.426 | 0.08619 | -0.5116 | 0.4633 | 0.9789 |
| precovid | 15 | pwcf | matched | margin | all | 25 | 25 | 2.226 | 0.9941 | 1.18 | 0.9218 | 1.574 | 5.96e-08 |
| precovid | 15 | pwcf | matched | margin | winter | 24 | 24 | 2.145 | 0.9986 | 1.227 | 0.9038 | 1.609 | 1.192e-07 |
| precovid | 15 | pwcf | matched | margin | rest | 25 | 25 | 2.243 | 1.056 | 1.073 | 0.8242 | 1.361 | 5.96e-08 |
| precovid | 15 | gbm_quantile | 0.98 | skill | all | 25 | 25 | 0.8558 | 0.6813 | 0.1604 | 0.1369 | 0.2166 | 5.96e-08 |
| precovid | 15 | gbm_quantile | 0.98 | skill | winter | 24 | 24 | 0.8585 | 0.6775 | 0.1746 | 0.1497 | 0.2139 | 1.192e-07 |
| precovid | 15 | gbm_quantile | 0.98 | skill | rest | 25 | 25 | 0.8445 | 0.6846 | 0.1452 | 0.1041 | 0.2297 | 5.96e-08 |
| precovid | 15 | gbm_quantile | matched* | skill | all | 25 | 25 | 0.8584 | 0.7092 | 0.1371 | 0.1157 | 0.1867 | 5.96e-08 |
| precovid | 15 | gbm_quantile | matched* | skill | winter | 24 | 24 | 0.8601 | 0.7066 | 0.15 | 0.1281 | 0.1847 | 1.192e-07 |
| precovid | 15 | gbm_quantile | matched* | skill | rest | 25 | 25 | 0.8459 | 0.7139 | 0.1304 | 0.08149 | 0.1998 | 5.96e-08 |
| precovid | 15 | gbm_quantile | matched | relative_margin | all | 25 | 25 | 3.074 | 2.265 | 0.8275 | 0.239 | 1.271 | 3.195e-05 |
| precovid | 15 | gbm_quantile | matched | relative_margin | winter | 24 | 24 | 3.213 | 2.231 | 1.024 | 0.2963 | 1.329 | 9.084e-05 |
| precovid | 15 | gbm_quantile | matched | relative_margin | rest | 25 | 25 | 3.074 | 2.295 | 0.8561 | 0.194 | 1.241 | 0.0001399 |
| precovid | 15 | gbm_quantile | matched | margin | all | 25 | 25 | 1.949 | 0.7079 | 1.359 | 1.218 | 1.482 | 5.96e-08 |
| precovid | 15 | gbm_quantile | matched | margin | winter | 24 | 24 | 1.945 | 0.6908 | 1.348 | 1.23 | 1.56 | 1.192e-07 |
| precovid | 15 | gbm_quantile | matched | margin | rest | 25 | 25 | 1.91 | 0.7036 | 1.317 | 1.155 | 1.416 | 5.96e-08 |
| precovid | 15 | gbm_conformal | 0.98 | skill | all | 25 | 25 | 0.8325 | 0.5564 | 0.2702 | 0.2501 | 0.3433 | 5.96e-08 |
| precovid | 15 | gbm_conformal | 0.98 | skill | winter | 24 | 24 | 0.8361 | 0.5457 | 0.2736 | 0.2578 | 0.3641 | 1.192e-07 |
| precovid | 15 | gbm_conformal | 0.98 | skill | rest | 25 | 25 | 0.8158 | 0.5485 | 0.257 | 0.2211 | 0.3503 | 5.96e-08 |
| precovid | 15 | gbm_conformal | matched* | skill | all | 25 | 25 | 0.8381 | 0.5991 | 0.2311 | 0.2119 | 0.3059 | 5.96e-08 |
| precovid | 15 | gbm_conformal | matched* | skill | winter | 24 | 24 | 0.8404 | 0.5906 | 0.2372 | 0.2219 | 0.3249 | 1.192e-07 |
| precovid | 15 | gbm_conformal | matched* | skill | rest | 25 | 25 | 0.8215 | 0.5884 | 0.2131 | 0.1908 | 0.3174 | 5.96e-08 |
| precovid | 15 | gbm_conformal | matched | relative_margin | all | 25 | 25 | 2.981 | 3.287 | -0.6069 | -1.146 | 0.167 | 0.003419 |
| precovid | 15 | gbm_conformal | matched | relative_margin | winter | 24 | 24 | 3.242 | 3.327 | -0.6123 | -1.217 | 0.1684 | 0.003504 |
| precovid | 15 | gbm_conformal | matched | relative_margin | rest | 25 | 25 | 2.975 | 3.285 | -0.6123 | -1.147 | 0.1716 | 0.004175 |
| precovid | 15 | gbm_conformal | matched | margin | all | 25 | 25 | 1.996 | 1.034 | 0.9631 | 0.9417 | 0.9939 | 5.96e-08 |
| precovid | 15 | gbm_conformal | matched | margin | winter | 24 | 24 | 1.998 | 1.034 | 0.9636 | 0.9456 | 0.9883 | 1.192e-07 |
| precovid | 15 | gbm_conformal | matched | margin | rest | 25 | 25 | 1.987 | 1.034 | 0.9576 | 0.9421 | 0.9903 | 5.96e-08 |
| main | 60 | pwcf | matched* | skill | all | 25 | 25 | 0.8317 | 0.6582 | 0.1629 | 0.1492 | 0.2063 | 5.96e-08 |
| main | 60 | pwcf | matched* | skill | winter | 22 | 22 | 0.8909 | 0.6575 | 0.2402 | 0.2009 | 0.2693 | 4.768e-07 |
| main | 60 | pwcf | matched* | skill | rest | 25 | 25 | 0.8209 | 0.6533 | 0.1628 | 0.1258 | 0.1937 | 5.96e-08 |
| main | 60 | pwcf | matched | relative_margin | all | 25 | 25 | 2.39 | 3.234 | -0.7297 | -1.503 | -0.1604 | 0.001625 |
| main | 60 | pwcf | matched | relative_margin | winter | 22 | 22 | 3.394 | 3.378 | -0.08062 | -0.8503 | 0.4869 | 0.8486 |
| main | 60 | pwcf | matched | relative_margin | rest | 25 | 25 | 2.329 | 3.212 | -0.8181 | -1.569 | -0.4107 | 1.007e-05 |
| main | 60 | pwcf | matched | margin | all | 25 | 25 | 1.841 | 0.9628 | 0.7192 | 0.5715 | 0.972 | 5.96e-08 |
| main | 60 | pwcf | matched | margin | winter | 22 | 22 | 2.205 | 0.9564 | 1.114 | 0.9105 | 1.411 | 4.768e-07 |
| main | 60 | pwcf | matched | margin | rest | 25 | 25 | 1.833 | 0.9745 | 0.6597 | 0.4392 | 0.8663 | 5.96e-08 |
| main | 60 | gbm_quantile | 0.98 | skill | all | 25 | 25 | 0.7983 | 0.7481 | 0.04313 | 0.007685 | 0.07583 | 0.000103 |
| main | 60 | gbm_quantile | 0.98 | skill | winter | 22 | 22 | 0.8565 | 0.7521 | 0.1058 | 0.08652 | 0.1352 | 1.431e-06 |
| main | 60 | gbm_quantile | 0.98 | skill | rest | 25 | 25 | 0.7836 | 0.7496 | 0.0206 | -0.009505 | 0.06167 | 0.01731 |
| main | 60 | gbm_quantile | matched* | skill | all | 25 | 25 | 0.8525 | 0.7292 | 0.1106 | 0.07419 | 0.1488 | 5.96e-08 |
| main | 60 | gbm_quantile | matched* | skill | winter | 22 | 22 | 0.8948 | 0.7342 | 0.1556 | 0.1354 | 0.1906 | 4.768e-07 |
| main | 60 | gbm_quantile | matched* | skill | rest | 25 | 25 | 0.8377 | 0.7299 | 0.09664 | 0.07153 | 0.1374 | 5.96e-08 |
| main | 60 | gbm_quantile | matched | relative_margin | all | 25 | 25 | 2.723 | 2.929 | -0.3172 | -0.7135 | 0.07829 | 0.008069 |
| main | 60 | gbm_quantile | matched | relative_margin | winter | 22 | 22 | 3.622 | 2.972 | 0.07211 | -0.3933 | 0.948 | 0.2902 |
| main | 60 | gbm_quantile | matched | relative_margin | rest | 25 | 25 | 2.518 | 2.924 | -0.4043 | -0.7685 | 0.07299 | 0.001816 |
| main | 60 | gbm_quantile | matched | margin | all | 25 | 25 | 1.791 | 0.8956 | 0.9398 | 0.7819 | 1.105 | 5.96e-08 |
| main | 60 | gbm_quantile | matched | margin | winter | 22 | 22 | 2.216 | 0.9489 | 1.328 | 1.218 | 1.545 | 4.768e-07 |
| main | 60 | gbm_quantile | matched | margin | rest | 25 | 25 | 1.747 | 0.8849 | 0.8571 | 0.7326 | 1.102 | 5.96e-08 |
| main | 60 | gbm_conformal | 0.98 | skill | all | 25 | 25 | 0.7508 | 0.6662 | 0.1107 | 0.06406 | 0.1409 | 1.788e-07 |
| main | 60 | gbm_conformal | 0.98 | skill | winter | 22 | 22 | 0.8536 | 0.6521 | 0.1877 | 0.138 | 0.255 | 4.768e-07 |
| main | 60 | gbm_conformal | 0.98 | skill | rest | 25 | 25 | 0.7068 | 0.6608 | 0.08747 | 0.0353 | 0.1219 | 2.563e-06 |
| main | 60 | gbm_conformal | matched* | skill | all | 25 | 25 | 0.8072 | 0.6321 | 0.1913 | 0.1408 | 0.2248 | 5.96e-08 |
| main | 60 | gbm_conformal | matched* | skill | winter | 22 | 22 | 0.8884 | 0.6293 | 0.2436 | 0.2138 | 0.3076 | 4.768e-07 |
| main | 60 | gbm_conformal | matched* | skill | rest | 25 | 25 | 0.7779 | 0.6321 | 0.1612 | 0.1258 | 0.2079 | 5.96e-08 |
| main | 60 | gbm_conformal | matched | relative_margin | all | 25 | 25 | 3.888 | 3.848 | -0.334 | -0.9958 | 0.4006 | 0.09573 |
| main | 60 | gbm_conformal | matched | relative_margin | winter | 22 | 22 | 4.409 | 3.974 | -0.3252 | -1.377 | 0.4677 | 0.1659 |
| main | 60 | gbm_conformal | matched | relative_margin | rest | 25 | 25 | 3.886 | 3.846 | -0.3314 | -0.9984 | 0.3955 | 0.08514 |
| main | 60 | gbm_conformal | matched | margin | all | 25 | 25 | 2.572 | 1.219 | 1.351 | 1.335 | 1.365 | 5.96e-08 |
| main | 60 | gbm_conformal | matched | margin | winter | 22 | 22 | 2.584 | 1.216 | 1.364 | 1.35 | 1.383 | 4.768e-07 |
| main | 60 | gbm_conformal | matched | margin | rest | 25 | 25 | 2.562 | 1.218 | 1.349 | 1.336 | 1.364 | 5.96e-08 |
| precovid | 60 | pwcf | matched* | skill | all | 25 | 25 | 0.8352 | 0.6549 | 0.1686 | 0.1315 | 0.2074 | 5.96e-08 |
| precovid | 60 | pwcf | matched* | skill | winter | 24 | 24 | 0.8349 | 0.6499 | 0.1685 | 0.134 | 0.2021 | 1.192e-07 |
| precovid | 60 | pwcf | matched* | skill | rest | 25 | 25 | 0.8306 | 0.6411 | 0.1659 | 0.1265 | 0.2063 | 5.96e-08 |
| precovid | 60 | pwcf | matched | relative_margin | all | 25 | 25 | 3.371 | 3.543 | 0.1029 | -0.4562 | 0.7098 | 1 |
| precovid | 60 | pwcf | matched | relative_margin | winter | 24 | 24 | 3.28 | 3.43 | 0.153 | -0.6772 | 0.9271 | 0.5646 |
| precovid | 60 | pwcf | matched | relative_margin | rest | 25 | 25 | 3.51 | 3.447 | 0.07082 | -0.5233 | 0.4503 | 1 |
| precovid | 60 | pwcf | matched | margin | all | 25 | 25 | 2.228 | 1.002 | 1.179 | 0.9183 | 1.572 | 5.96e-08 |
| precovid | 60 | pwcf | matched | margin | winter | 24 | 24 | 2.154 | 1.005 | 1.228 | 0.9023 | 1.615 | 1.192e-07 |
| precovid | 60 | pwcf | matched | margin | rest | 25 | 25 | 2.253 | 1.06 | 1.071 | 0.8234 | 1.354 | 5.96e-08 |
| precovid | 60 | gbm_quantile | 0.98 | skill | all | 25 | 25 | 0.8617 | 0.7435 | 0.1147 | 0.0795 | 0.1441 | 5.96e-08 |
| precovid | 60 | gbm_quantile | 0.98 | skill | winter | 24 | 24 | 0.8661 | 0.7443 | 0.1218 | 0.07804 | 0.1459 | 1.192e-07 |
| precovid | 60 | gbm_quantile | 0.98 | skill | rest | 25 | 25 | 0.8565 | 0.7375 | 0.1034 | 0.06239 | 0.1308 | 2.98e-07 |
| precovid | 60 | gbm_quantile | matched* | skill | all | 25 | 25 | 0.8431 | 0.7144 | 0.1222 | 0.08016 | 0.1535 | 5.96e-08 |
| precovid | 60 | gbm_quantile | matched* | skill | winter | 24 | 24 | 0.8456 | 0.7161 | 0.1306 | 0.07986 | 0.1571 | 1.192e-07 |
| precovid | 60 | gbm_quantile | matched* | skill | rest | 25 | 25 | 0.8299 | 0.7122 | 0.1034 | 0.05996 | 0.1425 | 1.788e-07 |
| precovid | 60 | gbm_quantile | matched | relative_margin | all | 25 | 25 | 3.46 | 2.923 | 0.2362 | -0.2352 | 1.136 | 0.1014 |
| precovid | 60 | gbm_quantile | matched | relative_margin | winter | 24 | 24 | 3.644 | 2.927 | 0.2219 | -0.1921 | 1.156 | 0.1208 |
| precovid | 60 | gbm_quantile | matched | relative_margin | rest | 25 | 25 | 3.384 | 2.984 | 0.08912 | -0.2583 | 1.07 | 0.1014 |
| precovid | 60 | gbm_quantile | matched | margin | all | 25 | 25 | 2.079 | 0.9154 | 1.316 | 1.183 | 1.449 | 5.96e-08 |
| precovid | 60 | gbm_quantile | matched | margin | winter | 24 | 24 | 2.08 | 0.8914 | 1.277 | 1.164 | 1.485 | 1.192e-07 |
| precovid | 60 | gbm_quantile | matched | margin | rest | 25 | 25 | 2.072 | 0.9105 | 1.268 | 1.08 | 1.419 | 5.96e-08 |
| precovid | 60 | gbm_conformal | 0.98 | skill | all | 25 | 25 | 0.8351 | 0.6552 | 0.178 | 0.1217 | 0.2788 | 5.96e-08 |
| precovid | 60 | gbm_conformal | 0.98 | skill | winter | 24 | 24 | 0.8335 | 0.6591 | 0.1779 | 0.1291 | 0.2546 | 1.192e-07 |
| precovid | 60 | gbm_conformal | 0.98 | skill | rest | 25 | 25 | 0.8325 | 0.6643 | 0.1633 | 0.101 | 0.26 | 5.96e-08 |
| precovid | 60 | gbm_conformal | matched* | skill | all | 25 | 25 | 0.8174 | 0.6187 | 0.1953 | 0.1339 | 0.3035 | 5.96e-08 |
| precovid | 60 | gbm_conformal | matched* | skill | winter | 24 | 24 | 0.8108 | 0.6204 | 0.1966 | 0.1461 | 0.2776 | 1.192e-07 |
| precovid | 60 | gbm_conformal | matched* | skill | rest | 25 | 25 | 0.8072 | 0.6306 | 0.1788 | 0.1122 | 0.2817 | 5.96e-08 |
| precovid | 60 | gbm_conformal | matched | relative_margin | all | 25 | 25 | 3.159 | 3.647 | -0.7383 | -1.365 | 0.04471 | 0.0008081 |
| precovid | 60 | gbm_conformal | matched | relative_margin | winter | 24 | 24 | 3.468 | 3.694 | -0.76 | -1.437 | 0.05722 | 0.001238 |
| precovid | 60 | gbm_conformal | matched | relative_margin | rest | 25 | 25 | 3.149 | 3.643 | -0.7583 | -1.344 | 0.04917 | 0.000715 |
| precovid | 60 | gbm_conformal | matched | margin | all | 25 | 25 | 2.126 | 1.142 | 0.9886 | 0.9695 | 1.002 | 5.96e-08 |
| precovid | 60 | gbm_conformal | matched | margin | winter | 24 | 24 | 2.127 | 1.142 | 0.9873 | 0.9718 | 0.9986 | 1.192e-07 |
| precovid | 60 | gbm_conformal | matched | margin | rest | 25 | 25 | 2.117 | 1.144 | 0.9769 | 0.9621 | 0.9973 | 5.96e-08 |
| main | 1440 | pwcf | matched* | skill | all | 25 | 25 | 0.8271 | 0.6443 | 0.174 | 0.1569 | 0.2095 | 5.96e-08 |
| main | 1440 | pwcf | matched* | skill | winter | 22 | 22 | 0.8868 | 0.6441 | 0.2421 | 0.2112 | 0.2685 | 4.768e-07 |
| main | 1440 | pwcf | matched* | skill | rest | 25 | 25 | 0.8141 | 0.6445 | 0.1605 | 0.1423 | 0.1838 | 5.96e-08 |
| main | 1440 | pwcf | matched | relative_margin | all | 25 | 25 | 2.388 | 3.242 | -0.7333 | -1.5 | -0.1663 | 0.001625 |
| main | 1440 | pwcf | matched | relative_margin | winter | 22 | 22 | 3.383 | 3.373 | -0.08178 | -0.8377 | 0.4771 | 0.8736 |
| main | 1440 | pwcf | matched | relative_margin | rest | 25 | 25 | 2.329 | 3.222 | -0.8929 | -1.569 | -0.4151 | 1.234e-05 |
| main | 1440 | pwcf | matched | margin | all | 25 | 25 | 1.839 | 0.964 | 0.7178 | 0.5701 | 0.9764 | 5.96e-08 |
| main | 1440 | pwcf | matched | margin | winter | 22 | 22 | 2.211 | 0.9527 | 1.152 | 0.9032 | 1.409 | 4.768e-07 |
| main | 1440 | pwcf | matched | margin | rest | 25 | 25 | 1.828 | 0.976 | 0.6537 | 0.436 | 0.8678 | 5.96e-08 |
| main | 1440 | gbm_quantile | 0.98 | skill | all | 25 | 25 | 0.7881 | 0.7447 | 0.03658 | 0.0169 | 0.0748 | 3.278e-06 |
| main | 1440 | gbm_quantile | 0.98 | skill | winter | 22 | 22 | 0.8527 | 0.759 | 0.09662 | 0.06315 | 0.121 | 4.768e-07 |
| main | 1440 | gbm_quantile | 0.98 | skill | rest | 25 | 25 | 0.7626 | 0.7415 | 0.02119 | 0.002437 | 0.0748 | 0.006129 |
| main | 1440 | gbm_quantile | matched* | skill | all | 25 | 25 | 0.8314 | 0.7116 | 0.1139 | 0.09929 | 0.153 | 5.96e-08 |
| main | 1440 | gbm_quantile | matched* | skill | winter | 22 | 22 | 0.8886 | 0.7252 | 0.1684 | 0.1307 | 0.194 | 4.768e-07 |
| main | 1440 | gbm_quantile | matched* | skill | rest | 25 | 25 | 0.8154 | 0.7116 | 0.09643 | 0.09052 | 0.153 | 5.96e-08 |
| main | 1440 | gbm_quantile | matched | relative_margin | all | 25 | 25 | 2.858 | 3.005 | -0.446 | -0.8698 | -0.0662 | 0.001155 |
| main | 1440 | gbm_quantile | matched | relative_margin | winter | 22 | 22 | 3.675 | 3.102 | 0.07242 | -0.444 | 0.6531 | 0.5446 |
| main | 1440 | gbm_quantile | matched | relative_margin | rest | 25 | 25 | 2.607 | 2.985 | -0.5204 | -0.9704 | -0.109 | 7.498e-05 |
| main | 1440 | gbm_quantile | matched | margin | all | 25 | 25 | 1.779 | 0.9674 | 0.9471 | 0.8043 | 1.155 | 5.96e-08 |
| main | 1440 | gbm_quantile | matched | margin | winter | 22 | 22 | 2.394 | 0.9691 | 1.364 | 1.171 | 1.812 | 4.768e-07 |
| main | 1440 | gbm_quantile | matched | margin | rest | 25 | 25 | 1.75 | 0.957 | 0.8912 | 0.7057 | 1.109 | 5.96e-08 |
| main | 1440 | gbm_conformal | 0.98 | skill | all | 25 | 25 | 0.7527 | 0.6762 | 0.08515 | 0.07544 | 0.123 | 1.192e-07 |
| main | 1440 | gbm_conformal | 0.98 | skill | winter | 22 | 22 | 0.8461 | 0.6638 | 0.171 | 0.1369 | 0.2005 | 4.768e-07 |
| main | 1440 | gbm_conformal | 0.98 | skill | rest | 25 | 25 | 0.7217 | 0.6727 | 0.05929 | 0.04229 | 0.1068 | 5.245e-06 |
| main | 1440 | gbm_conformal | matched* | skill | all | 25 | 25 | 0.8016 | 0.6269 | 0.1848 | 0.1608 | 0.217 | 5.96e-08 |
| main | 1440 | gbm_conformal | matched* | skill | winter | 22 | 22 | 0.8767 | 0.6145 | 0.2451 | 0.2207 | 0.2817 | 4.768e-07 |
| main | 1440 | gbm_conformal | matched* | skill | rest | 25 | 25 | 0.7756 | 0.623 | 0.1646 | 0.1409 | 0.2052 | 5.96e-08 |
| main | 1440 | gbm_conformal | matched | relative_margin | all | 25 | 25 | 3.936 | 3.762 | -0.2034 | -0.9051 | 0.5395 | 0.22 |
| main | 1440 | gbm_conformal | matched | relative_margin | winter | 22 | 22 | 4.443 | 3.895 | -0.2064 | -1.223 | 0.6021 | 0.2479 |
| main | 1440 | gbm_conformal | matched | relative_margin | rest | 25 | 25 | 3.941 | 3.76 | -0.2062 | -0.9047 | 0.5423 | 0.22 |
| main | 1440 | gbm_conformal | matched | margin | all | 25 | 25 | 2.6 | 1.194 | 1.406 | 1.395 | 1.418 | 5.96e-08 |
| main | 1440 | gbm_conformal | matched | margin | winter | 22 | 22 | 2.589 | 1.187 | 1.406 | 1.387 | 1.418 | 4.768e-07 |
| main | 1440 | gbm_conformal | matched | margin | rest | 25 | 25 | 2.601 | 1.192 | 1.406 | 1.396 | 1.418 | 5.96e-08 |
| precovid | 1440 | pwcf | matched* | skill | all | 25 | 25 | 0.8018 | 0.6319 | 0.1634 | 0.1346 | 0.1972 | 5.96e-08 |
| precovid | 1440 | pwcf | matched* | skill | winter | 24 | 24 | 0.8053 | 0.6303 | 0.1695 | 0.1396 | 0.2048 | 1.192e-07 |
| precovid | 1440 | pwcf | matched* | skill | rest | 25 | 25 | 0.8027 | 0.6189 | 0.163 | 0.1192 | 0.2176 | 5.96e-08 |
| precovid | 1440 | pwcf | matched | relative_margin | all | 25 | 25 | 3.375 | 3.565 | 0.09992 | -0.4635 | 0.737 | 1 |
| precovid | 1440 | pwcf | matched | relative_margin | winter | 24 | 24 | 3.295 | 3.431 | 0.1491 | -0.6764 | 0.9188 | 0.5646 |
| precovid | 1440 | pwcf | matched | relative_margin | rest | 25 | 25 | 3.379 | 3.441 | 0.05677 | -0.5445 | 0.4454 | 0.9578 |
| precovid | 1440 | pwcf | matched | margin | all | 25 | 25 | 2.232 | 1.001 | 1.187 | 0.9177 | 1.576 | 5.96e-08 |
| precovid | 1440 | pwcf | matched | margin | winter | 24 | 24 | 2.174 | 1.005 | 1.235 | 0.9041 | 1.628 | 1.192e-07 |
| precovid | 1440 | pwcf | matched | margin | rest | 25 | 25 | 2.256 | 1.06 | 1.071 | 0.8253 | 1.353 | 5.96e-08 |
| precovid | 1440 | gbm_quantile | 0.98 | skill | all | 25 | 25 | 0.845 | 0.7477 | 0.09462 | 0.06895 | 0.1395 | 5.96e-08 |
| precovid | 1440 | gbm_quantile | 0.98 | skill | winter | 24 | 24 | 0.8424 | 0.7501 | 0.09775 | 0.06909 | 0.1243 | 1.192e-07 |
| precovid | 1440 | gbm_quantile | 0.98 | skill | rest | 25 | 25 | 0.8422 | 0.7485 | 0.09501 | 0.05739 | 0.1329 | 5.96e-08 |
| precovid | 1440 | gbm_quantile | matched* | skill | all | 25 | 25 | 0.8006 | 0.6979 | 0.1124 | 0.07096 | 0.1573 | 5.96e-08 |
| precovid | 1440 | gbm_quantile | matched* | skill | winter | 24 | 24 | 0.8007 | 0.698 | 0.1063 | 0.07373 | 0.1381 | 1.192e-07 |
| precovid | 1440 | gbm_quantile | matched* | skill | rest | 25 | 25 | 0.7988 | 0.6919 | 0.1125 | 0.06161 | 0.1542 | 5.96e-08 |
| precovid | 1440 | gbm_quantile | matched | relative_margin | all | 25 | 25 | 3.513 | 3.171 | 0.2683 | -0.3124 | 0.8945 | 0.1645 |
| precovid | 1440 | gbm_quantile | matched | relative_margin | winter | 24 | 24 | 3.617 | 3.179 | 0.3792 | -0.2452 | 0.9419 | 0.1208 |
| precovid | 1440 | gbm_quantile | matched | relative_margin | rest | 25 | 25 | 3.317 | 3.166 | 0.1131 | -0.343 | 0.7694 | 0.3388 |
| precovid | 1440 | gbm_quantile | matched | margin | all | 25 | 25 | 2.23 | 0.9866 | 1.359 | 1.181 | 1.531 | 5.96e-08 |
| precovid | 1440 | gbm_quantile | matched | margin | winter | 24 | 24 | 2.211 | 0.9693 | 1.37 | 1.189 | 1.584 | 1.192e-07 |
| precovid | 1440 | gbm_quantile | matched | margin | rest | 25 | 25 | 2.199 | 0.9866 | 1.243 | 1.11 | 1.37 | 5.96e-08 |
| precovid | 1440 | gbm_conformal | 0.98 | skill | all | 25 | 25 | 0.8293 | 0.662 | 0.1553 | 0.1247 | 0.2315 | 5.96e-08 |
| precovid | 1440 | gbm_conformal | 0.98 | skill | winter | 24 | 24 | 0.8312 | 0.6642 | 0.1681 | 0.1333 | 0.2152 | 1.192e-07 |
| precovid | 1440 | gbm_conformal | 0.98 | skill | rest | 25 | 25 | 0.8262 | 0.6769 | 0.1627 | 0.09683 | 0.2112 | 5.96e-08 |
| precovid | 1440 | gbm_conformal | matched* | skill | all | 25 | 25 | 0.7979 | 0.5914 | 0.1924 | 0.1453 | 0.2685 | 5.96e-08 |
| precovid | 1440 | gbm_conformal | matched* | skill | winter | 24 | 24 | 0.7947 | 0.5998 | 0.1941 | 0.16 | 0.251 | 1.192e-07 |
| precovid | 1440 | gbm_conformal | matched* | skill | rest | 25 | 25 | 0.7922 | 0.616 | 0.1856 | 0.113 | 0.2496 | 5.96e-08 |
| precovid | 1440 | gbm_conformal | matched | relative_margin | all | 25 | 25 | 3.169 | 3.61 | -0.6853 | -1.204 | 0.1001 | 0.001155 |
| precovid | 1440 | gbm_conformal | matched | relative_margin | winter | 24 | 24 | 3.476 | 3.637 | -0.6962 | -1.304 | 0.1057 | 0.00178 |
| precovid | 1440 | gbm_conformal | matched | relative_margin | rest | 25 | 25 | 3.148 | 3.607 | -0.7245 | -1.174 | 0.1089 | 0.001027 |
| precovid | 1440 | gbm_conformal | matched | margin | all | 25 | 25 | 2.119 | 1.124 | 0.9964 | 0.979 | 1.019 | 5.96e-08 |
| precovid | 1440 | gbm_conformal | matched | margin | winter | 24 | 24 | 2.12 | 1.123 | 0.9961 | 0.9827 | 1.02 | 1.192e-07 |
| precovid | 1440 | gbm_conformal | matched | margin | rest | 25 | 25 | 2.102 | 1.123 | 0.9827 | 0.9549 | 1.015 | 5.96e-08 |

## Steps left out and training rows per fit

| target | horizon min | window | peak limit kW | val steps left out | test steps left out | GBM rows dropped (train/val/test) | train rows available | train rows used |
|---|---|---|---|---|---|---|---|---|
| transformer | 15 | main | 150.6 | 4 | 1282 | 11625/4/1282 | 46934 | 46934 |
| transformer | 15 | precovid | 101.3 | 0 | 143 | 11485/0/143 | 35362 | 35362 |
| home_total | 15 | main | - | 12114 | 124358 | 300180/12114/122346 | 1163795 | 200000 |
| home_total | 15 | precovid | - | 7785 | 35922 | 318561/7378/35922 | 946308 | 200000 |
| home_household | 15 | main | - | 12114 | 100712 | 300180/12114/98700 | 1163795 | 200000 |
| home_household | 15 | precovid | - | 7785 | 35922 | 318561/7378/35922 | 946308 | 200000 |
| heat_pump | 15 | main | - | 12114 | 123396 | 300180/12114/121384 | 1163795 | 200000 |
| heat_pump | 15 | precovid | - | 7785 | 35922 | 318561/7378/35922 | 946308 | 200000 |
| transformer | 60 | main | 150.6 | 4 | 1280 | 11625/4/1280 | 46931 | 46931 |
| transformer | 60 | precovid | 101.3 | 0 | 143 | 11485/0/143 | 35359 | 35359 |
| home_total | 60 | main | - | 12111 | 124317 | 300183/12111/122305 | 1163717 | 200000 |
| home_total | 60 | precovid | - | 7782 | 35916 | 318564/7375/35916 | 946224 | 200000 |
| home_household | 60 | main | - | 12111 | 100669 | 300183/12111/98657 | 1163717 | 200000 |
| home_household | 60 | precovid | - | 7782 | 35916 | 318564/7375/35916 | 946224 | 200000 |
| heat_pump | 60 | main | - | 12111 | 123355 | 300183/12111/121343 | 1163717 | 200000 |
| heat_pump | 60 | precovid | - | 7782 | 35916 | 318564/7375/35916 | 946224 | 200000 |
| transformer | 1440 | main | 150.6 | 4 | 1280 | 11625/4/1280 | 46839 | 46839 |
| transformer | 1440 | precovid | 101.3 | 0 | 143 | 11485/0/143 | 35267 | 35267 |
| home_total | 1440 | main | - | 12019 | 124320 | 300275/12019/122308 | 1161325 | 200000 |
| home_total | 1440 | precovid | - | 7690 | 35732 | 318656/7283/35732 | 943648 | 200000 |
| home_household | 1440 | main | - | 12019 | 100672 | 300275/12019/98660 | 1161325 | 200000 |
| home_household | 1440 | precovid | - | 7690 | 35732 | 318656/7283/35732 | 943648 | 200000 |
| heat_pump | 1440 | main | - | 12019 | 123358 | 300275/12019/121346 | 1161325 | 200000 |
| heat_pump | 1440 | precovid | - | 7690 | 35732 | 318656/7283/35732 | 943648 | 200000 |

## Figures

![calibration](calibration.png)

Peak week: split main, horizon 15 min, seven days around the highest scored transformer value of the test part.

![peak week](peak_week.png)

Per-home skill of gbm_conformal at level 0.98 over all test steps, home_total against home_household.

![heat-pump skill](heatpump_skill.png)
