# Forecast study: district_wpuq (WPuQ, measured)

Config hash ed42cd7ce0e26d78cb8978c6418926afc776a4fb4ae0ce97aa4ce36a64abbe76, runtime 660.8 s, seed 0. WPuQ build p_kw hash e90a0196836fd613050945459b3cdaffcb9aff5f82b9ce1990cfb76fc28a1a20, weather hash 1ec6641a314cc1af1a89f9edd5d8da550655d15d05ca3c7ca7f9917fca02778e.

PWCF row: the published PWCF rule (thesis 2025, §4.2.1, Eqs. 4.1-4.17); rows at horizons above 1 step apply it beyond its 1-step definition

How to read this report:

- Windows are the splits of configs/wpuq/split.toml; main (test in the COVID-19 period) is the headline, precovid is reported beside it. Fits use train, offsets and the matched level use validation, scores use test only.
- Homes are selected by coverage over the whole calendar years the split touches, including the days of the last year after the test ends.
- Missing values are never filled: a step whose target, a feature or a model's forecast is NaN is left out (counts in the last table).
- pwcf rows above 1 step are labelled "pwcf (beyond definition)": the published PWCF rule is defined for the next step only. Rows of *_perfect_weather models use the measured weather at the target time and are labelled "(upper bound)": a perfect weather forecast, never the headline.
- At most 200000 training rows per GBM fit (seeded subsample).
- Event columns show - on home-target rows: peak events are scored on the transformer only.

- Split main: homes SFH3, SFH4, SFH5, SFH9, SFH10, SFH12, SFH14, SFH16, SFH18, SFH19, SFH22, SFH26, SFH27, SFH28, SFH29, SFH30, SFH32, SFH33, SFH34, SFH36; PV homes (household P net of PV) SFH26, SFH33; meters left out by coverage per year: 2018: SFH20, SFH20_HP, SFH21, SFH21_HP, SFH23, SFH23_HP, SFH24, SFH24_HP, SFH35, SFH35_HP, SFH37, SFH37_HP, SFH38, SFH38_HP, SFH39, SFH39_HP, SFH40, SFH40_HP, SFH7, SFH7_HP; 2019: SFH17, SFH17_HP, SFH24, SFH24_HP, SFH25, SFH25_HP, SFH37, SFH37_HP, SFH40, SFH40_HP, SFH6, SFH6_HP; 2020: SFH11, SFH11_HP, SFH13, SFH13_HP, SFH15, SFH15_HP, SFH17, SFH17_HP, SFH24, SFH24_HP, SFH25, SFH25_HP, SFH31, SFH31_HP, SFH35, SFH35_HP, SFH6, SFH6_HP, SFH8, SFH8_HP.
- Split precovid: homes SFH3, SFH4, SFH5, SFH9, SFH10, SFH12, SFH14, SFH16, SFH18, SFH19, SFH22, SFH26, SFH27, SFH28, SFH29, SFH30, SFH32, SFH33, SFH34, SFH36; PV homes (household P net of PV) SFH26, SFH33; meters left out by coverage per year: 2018: SFH20, SFH20_HP, SFH21, SFH21_HP, SFH23, SFH23_HP, SFH24, SFH24_HP, SFH35, SFH35_HP, SFH37, SFH37_HP, SFH38, SFH38_HP, SFH39, SFH39_HP, SFH40, SFH40_HP, SFH7, SFH7_HP; 2019: SFH17, SFH17_HP, SFH24, SFH24_HP, SFH25, SFH25_HP, SFH37, SFH37_HP, SFH40, SFH40_HP, SFH6, SFH6_HP; 2020: SFH11, SFH11_HP, SFH13, SFH13_HP, SFH15, SFH15_HP, SFH17, SFH17_HP, SFH24, SFH24_HP, SFH25, SFH25_HP, SFH31, SFH31_HP, SFH35, SFH35_HP, SFH6, SFH6_HP, SFH8, SFH8_HP.

## Verdict

A model beats pwcf only if, at the matched level, its test success is at least pwcf's and its mean margin is strictly smaller (pooled over the target's series).

| target | horizon min | interval min | window | pwcf success | pwcf margin | statement |
|---|---|---|---|---|---|---|
| transformer | 15 | 15 | main | 0.998 | 34.35 | pwcf_conformal beats pwcf |
| transformer | 15 | 15 | precovid | 0.9999 | 45.36 | no model beats pwcf |
| home_total | 15 | 15 | main | 0.9858 | 1.709 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| home_total | 15 | 15 | precovid | 0.9884 | 2.473 | pwcf_conformal beats pwcf |
| home_household | 15 | 15 | main | 0.9824 | 0.9759 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| home_household | 15 | 15 | precovid | 0.9834 | 1.046 | no model beats pwcf |
| heat_pump | 15 | 15 | main | 0.9851 | 1.194 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| heat_pump | 15 | 15 | precovid | 0.9863 | 2.144 | pwcf_conformal beats pwcf |
| transformer | 60 | 15 | main | 0.9937 | 34.32 | no model beats pwcf |
| transformer | 60 | 15 | precovid | 0.999 | 45.25 | no model beats pwcf |
| home_total | 60 | 15 | main | 0.9813 | 1.715 | gbm_quantile_perfect_weather beats pwcf |
| home_total | 60 | 15 | precovid | 0.9844 | 2.478 | pwcf_conformal beats pwcf |
| home_household | 60 | 15 | main | 0.9767 | 0.981 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| home_household | 60 | 15 | precovid | 0.9775 | 1.051 | gbm_quantile_perfect_weather beats pwcf |
| heat_pump | 60 | 15 | main | 0.9811 | 1.199 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| heat_pump | 60 | 15 | precovid | 0.983 | 2.149 | pwcf_conformal beats pwcf |
| transformer | 1440 | 15 | main | 0.9799 | 34.29 | gbm_quantile_perfect_weather beats pwcf |
| transformer | 1440 | 15 | precovid | 0.9914 | 45.57 | pwcf_conformal beats pwcf |
| home_total | 1440 | 15 | main | 0.9802 | 1.712 | no model beats pwcf |
| home_total | 1440 | 15 | precovid | 0.9839 | 2.483 | pwcf_conformal beats pwcf |
| home_household | 1440 | 15 | main | 0.975 | 0.981 | no model beats pwcf |
| home_household | 1440 | 15 | precovid | 0.9751 | 1.052 | gbm_quantile, gbm_quantile_perfect_weather beat pwcf |
| heat_pump | 1440 | 15 | main | 0.9794 | 1.195 | gbm_quantile_perfect_weather beats pwcf |
| heat_pump | 1440 | 15 | precovid | 0.984 | 2.154 | pwcf_conformal beats pwcf |

## Wins

Every win of the verdict. Series wins: series where the winner alone has success at least and margin below pwcf's. Marginal: fewer than half the series, or a margin gain under 1 % of pwcf's.

| target | window | horizon min | winner | series wins | success vs pwcf | margin vs pwcf | win |
|---|---|---|---|---|---|---|---|
| transformer | main | 15 | pwcf_conformal | 1 of 1 | 0.998 vs 0.998 | 34.33 vs 34.35 | marginal (small margin gain) |
| home_total | main | 15 | gbm_quantile | 5 of 20 | 0.9881 vs 0.9858 | 1.534 vs 1.709 | marginal (few series) |
| home_total | main | 15 | gbm_quantile_perfect_weather (upper bound) | 8 of 20 | 0.9879 vs 0.9858 | 1.524 vs 1.709 | marginal (few series) |
| home_total | precovid | 15 | pwcf_conformal | 20 of 20 | 0.9884 vs 0.9884 | 2.473 vs 2.473 | marginal (small margin gain) |
| home_household | main | 15 | gbm_quantile | 13 of 20 | 0.9843 vs 0.9824 | 0.6585 vs 0.9759 | clear |
| home_household | main | 15 | gbm_quantile_perfect_weather (upper bound) | 11 of 20 | 0.9842 vs 0.9824 | 0.6647 vs 0.9759 | clear |
| heat_pump | main | 15 | gbm_quantile | 14 of 20 | 0.9897 vs 0.9851 | 0.9127 vs 1.194 | clear |
| heat_pump | main | 15 | gbm_quantile_perfect_weather (upper bound) | 12 of 20 | 0.9888 vs 0.9851 | 0.8943 vs 1.194 | clear |
| heat_pump | precovid | 15 | pwcf_conformal | 20 of 20 | 0.9863 vs 0.9863 | 2.144 vs 2.144 | marginal (small margin gain) |
| home_total | main | 60 | gbm_quantile_perfect_weather (upper bound) | 3 of 20 | 0.9845 vs 0.9813 | 1.711 vs 1.715 | marginal (few series) |
| home_total | precovid | 60 | pwcf_conformal | 20 of 20 | 0.9844 vs 0.9844 | 2.478 vs 2.478 | marginal (small margin gain) |
| home_household | main | 60 | gbm_quantile | 7 of 20 | 0.9777 vs 0.9767 | 0.8508 vs 0.981 | marginal (few series) |
| home_household | main | 60 | gbm_quantile_perfect_weather (upper bound) | 8 of 20 | 0.9769 vs 0.9767 | 0.8476 vs 0.981 | marginal (few series) |
| home_household | precovid | 60 | gbm_quantile_perfect_weather (upper bound) | 10 of 20 | 0.9779 vs 0.9775 | 0.9097 vs 1.051 | clear |
| heat_pump | main | 60 | gbm_quantile | 7 of 20 | 0.9866 vs 0.9811 | 1.118 vs 1.199 | marginal (few series) |
| heat_pump | main | 60 | gbm_quantile_perfect_weather (upper bound) | 7 of 20 | 0.9856 vs 0.9811 | 1.089 vs 1.199 | marginal (few series) |
| heat_pump | precovid | 60 | pwcf_conformal | 20 of 20 | 0.983 vs 0.983 | 2.149 vs 2.149 | marginal (small margin gain) |
| transformer | main | 1440 | gbm_quantile_perfect_weather (upper bound) | 1 of 1 | 0.9988 vs 0.9799 | 33.81 vs 34.29 | clear |
| transformer | precovid | 1440 | pwcf_conformal | 1 of 1 | 0.9914 vs 0.9914 | 45.56 vs 45.57 | marginal (small margin gain) |
| home_total | precovid | 1440 | pwcf_conformal | 20 of 20 | 0.9839 vs 0.9839 | 2.483 vs 2.483 | marginal (small margin gain) |
| home_household | precovid | 1440 | gbm_quantile | 10 of 20 | 0.9751 vs 0.9751 | 0.9509 vs 1.052 | clear |
| home_household | precovid | 1440 | gbm_quantile_perfect_weather (upper bound) | 10 of 20 | 0.9758 vs 0.9751 | 0.9596 vs 1.052 | clear |
| heat_pump | main | 1440 | gbm_quantile_perfect_weather (upper bound) | 7 of 20 | 0.9862 vs 0.9794 | 1.194 vs 1.195 | marginal (few series) |
| heat_pump | precovid | 1440 | pwcf_conformal | 20 of 20 | 0.984 vs 0.984 | 2.154 vs 2.154 | marginal (small margin gain) |

## Window main

| target | horizon min | interval min | model | level | success | margin | pinball | CRPS | offset | MAE | RMSE | events | recall | precision | early | late | missed | onset unknown | median lead min | false alarms per 30 d | feeder wins |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| heat_pump | 15 | 15 | persistence | point | - | - | - | - | - | 0.2422 | 0.5901 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.2853 | 0.6988 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf | matched | 0.9851 | 1.194 | 0.02185 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | slot_extreme_28d | matched | 0.9586 | 1.098 | 0.03383 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.1991 | 0.4147 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.98 | 0.978 | 0.8314 | 0.02255 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.95 | 0.9479 | 0.5507 | 0.04046 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | matched | 0.9897 | 0.9127 | 0.01619 | n/a | 0.08226 | - | - | - | - | - | - | - | - | - | - | - | 14 of 20 |
| heat_pump | 15 | 15 | gbm_conformal | 0.98 | 0.9905 | 1.626 | 0.03896 | 0.2082 | 1.612 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | 0.95 | 0.9768 | 1.175 | 0.07181 | 0.2082 | 1.154 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | matched | 0.9943 | 1.857 | 0.02763 | 0.2082 | 1.844 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| heat_pump | 15 | 15 | pwcf_conformal | 0.98 | 0.8463 | 1.054 | 0.04616 | 0.7585 | -0.1576 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | 0.95 | 0.7078 | 0.7927 | 0.1387 | 0.7585 | -0.498 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | matched | 0.9848 | 1.193 | 0.02185 | 0.7585 | -0.0002524 | - | - | - | - | - | - | - | - | - | - | - | 11 of 20 |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.978 | 0.8058 | 0.02247 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.945 | 0.531 | 0.04049 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9888 | 0.8943 | 0.01623 | n/a | 0.08972 | - | - | - | - | - | - | - | - | - | - | - | 12 of 20 |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9904 | 1.626 | 0.03899 | 0.2083 | 1.612 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.977 | 1.182 | 0.07211 | 0.2083 | 1.161 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9943 | 1.853 | 0.02762 | 0.2083 | 1.841 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| heat_pump | 60 | 15 | persistence | point | - | - | - | - | - | 0.2705 | 0.687 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.2853 | 0.6986 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf (beyond definition) | matched | 0.9811 | 1.199 | 0.03007 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | slot_extreme_28d | matched | 0.9586 | 1.098 | 0.03696 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.2381 | 0.4906 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.98 | 0.9775 | 1.061 | 0.03276 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.95 | 0.9461 | 0.6448 | 0.05436 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | matched | 0.9866 | 1.118 | 0.02776 | n/a | 0.05749 | - | - | - | - | - | - | - | - | - | - | - | 7 of 20 |
| heat_pump | 60 | 15 | gbm_conformal | 0.98 | 0.9881 | 1.87 | 0.04727 | 0.244 | 1.849 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | 0.95 | 0.976 | 1.426 | 0.08848 | 0.244 | 1.397 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | matched | 0.991 | 1.997 | 0.039 | 0.244 | 1.977 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 60 | 15 | pwcf_conformal | 0.98 | 0.8645 | 1.106 | 0.04456 | 0.7682 | -0.1039 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | 0.95 | 0.7106 | 0.8033 | 0.142 | 0.7682 | -0.4905 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | matched | 0.981 | 1.199 | 0.03007 | 0.7682 | -1.108e-05 | - | - | - | - | - | - | - | - | - | - | - | 16 of 20 |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9765 | 1.037 | 0.03289 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9458 | 0.631 | 0.05481 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9856 | 1.089 | 0.02795 | n/a | 0.05245 | - | - | - | - | - | - | - | - | - | - | - | 7 of 20 |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9879 | 1.866 | 0.04724 | 0.2444 | 1.846 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9758 | 1.419 | 0.08835 | 0.2444 | 1.391 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9908 | 1.995 | 0.03897 | 0.2444 | 1.976 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 1440 | 15 | persistence | point | - | - | - | - | - | 0.2679 | 0.6768 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.2847 | 0.6974 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf (beyond definition) | matched | 0.9794 | 1.195 | 0.02885 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | slot_extreme_28d | matched | 0.9585 | 1.095 | 0.03532 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| heat_pump | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.2519 | 0.5034 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.98 | 0.9788 | 1.2 | 0.03633 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.95 | 0.9474 | 0.7072 | 0.05901 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | matched | 0.9858 | 1.237 | 0.02882 | n/a | 0.03782 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| heat_pump | 1440 | 15 | gbm_conformal | 0.98 | 0.9881 | 1.899 | 0.0483 | 0.2514 | 1.868 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | 0.95 | 0.9764 | 1.468 | 0.09072 | 0.2514 | 1.431 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | matched | 0.9921 | 2.086 | 0.03724 | 0.2514 | 2.058 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.98 | 0.8582 | 1.077 | 0.04865 | 0.7727 | -0.1333 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.95 | 0.7032 | 0.7857 | 0.1478 | 0.7727 | -0.5112 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | matched | 0.9794 | 1.195 | 0.02885 | 0.7727 | -3.706e-05 | - | - | - | - | - | - | - | - | - | - | - | 14 of 20 |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9795 | 1.172 | 0.03493 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9516 | 0.6879 | 0.05734 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9862 | 1.194 | 0.02763 | n/a | 0.02211 | - | - | - | - | - | - | - | - | - | - | - | 7 of 20 |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9877 | 1.866 | 0.0479 | 0.2524 | 1.835 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9759 | 1.429 | 0.08931 | 0.2524 | 1.39 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9917 | 2.055 | 0.03695 | 0.2524 | 2.025 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 15 | 15 | persistence | point | - | - | - | - | - | 0.1315 | 0.3382 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.2189 | 0.4848 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf | matched | 0.9824 | 0.9759 | 0.02524 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | slot_extreme_28d | matched | 0.9638 | 0.8924 | 0.02768 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.1261 | 0.2903 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.98 | 0.9762 | 0.6113 | 0.01996 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.95 | 0.9439 | 0.3479 | 0.03408 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | matched | 0.9843 | 0.6585 | 0.01783 | n/a | 0.04815 | - | - | - | - | - | - | - | - | - | - | - | 13 of 20 |
| home_household | 15 | 15 | gbm_conformal | 0.98 | 0.9813 | 0.9869 | 0.02995 | 0.1079 | 0.978 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | 0.95 | 0.9509 | 0.4037 | 0.04784 | 0.1079 | 0.3761 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | matched | 0.9845 | 1.107 | 0.02659 | 0.1079 | 1.1 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 15 | 15 | pwcf_conformal | 0.98 | 0.9787 | 0.8842 | 0.02846 | 0.2922 | -0.09345 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | 0.95 | 0.9428 | 0.6648 | 0.05059 | 0.2922 | -0.3201 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | matched | 0.9824 | 0.9757 | 0.02524 | 0.2922 | -0.0001391 | - | - | - | - | - | - | - | - | - | - | - | 17 of 20 |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.977 | 0.624 | 0.01998 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9445 | 0.3583 | 0.03413 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9842 | 0.6647 | 0.01782 | n/a | 0.04145 | - | - | - | - | - | - | - | - | - | - | - | 11 of 20 |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9812 | 0.9798 | 0.02973 | 0.1083 | 0.9695 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9506 | 0.3974 | 0.04751 | 0.1083 | 0.3683 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9846 | 1.102 | 0.0264 | 0.1083 | 1.093 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 60 | 15 | persistence | point | - | - | - | - | - | 0.2021 | 0.4631 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.219 | 0.4848 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf (beyond definition) | matched | 0.9767 | 0.981 | 0.03488 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | slot_extreme_28d | matched | 0.9637 | 0.8925 | 0.03286 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.1658 | 0.3443 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.98 | 0.9764 | 0.8475 | 0.02574 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.95 | 0.9426 | 0.5027 | 0.04559 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | matched | 0.9777 | 0.8508 | 0.02783 | n/a | 0.003403 | - | - | - | - | - | - | - | - | - | - | - | 7 of 20 |
| home_household | 60 | 15 | gbm_conformal | 0.98 | 0.9816 | 1.262 | 0.03597 | 0.1366 | 1.253 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | 0.95 | 0.9514 | 0.5657 | 0.06016 | 0.1366 | 0.5344 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | matched | 0.9793 | 1.185 | 0.03886 | 0.1366 | 1.175 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 60 | 15 | pwcf_conformal | 0.98 | 0.9795 | 1.055 | 0.03232 | 0.3101 | 0.07587 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | 0.95 | 0.9419 | 0.6889 | 0.0565 | 0.3101 | -0.3022 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | matched | 0.9767 | 0.9808 | 0.03488 | 0.3101 | -0.0001753 | - | - | - | - | - | - | - | - | - | - | - | 17 of 20 |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.976 | 0.8451 | 0.02576 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9416 | 0.5056 | 0.04542 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9769 | 0.8476 | 0.02785 | n/a | 0.002468 | - | - | - | - | - | - | - | - | - | - | - | 8 of 20 |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9815 | 1.26 | 0.03594 | 0.1369 | 1.25 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9511 | 0.5618 | 0.06019 | 0.1369 | 0.5298 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9791 | 1.179 | 0.03883 | 0.1369 | 1.168 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 1440 | 15 | persistence | point | - | - | - | - | - | 0.2157 | 0.4865 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.2196 | 0.4869 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf (beyond definition) | matched | 0.975 | 0.981 | 0.03867 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | slot_extreme_28d | matched | 0.9635 | 0.8915 | 0.03473 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.1735 | 0.3577 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.98 | 0.9752 | 0.9252 | 0.02818 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.95 | 0.9439 | 0.5356 | 0.04955 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | matched | 0.9744 | 0.9226 | 0.03202 | n/a | -0.002596 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| home_household | 1440 | 15 | gbm_conformal | 0.98 | 0.9812 | 1.299 | 0.03738 | 0.1418 | 1.292 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | 0.95 | 0.9504 | 0.5871 | 0.06282 | 0.1418 | 0.5562 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | matched | 0.9771 | 1.162 | 0.04231 | 0.1418 | 1.152 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 1440 | 15 | pwcf_conformal | 0.98 | 0.9799 | 1.12 | 0.03428 | 0.318 | 0.1421 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | 0.95 | 0.9419 | 0.6977 | 0.05914 | 0.318 | -0.2935 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | matched | 0.975 | 0.9809 | 0.03867 | 0.318 | -0.0001564 | - | - | - | - | - | - | - | - | - | - | - | 18 of 20 |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9768 | 0.9193 | 0.0277 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9447 | 0.5302 | 0.04895 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9749 | 0.9128 | 0.03151 | n/a | -0.006718 | - | - | - | - | - | - | - | - | - | - | - | 5 of 20 |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9814 | 1.299 | 0.03709 | 0.1399 | 1.291 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9502 | 0.5776 | 0.0624 | 0.1399 | 0.5465 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9769 | 1.153 | 0.04199 | 0.1399 | 1.143 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 15 | 15 | persistence | point | - | - | - | - | - | 0.3425 | 0.6788 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.4508 | 0.8533 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf | matched | 0.9858 | 1.709 | 0.02628 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | slot_extreme_28d | matched | 0.9617 | 1.563 | 0.04013 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.3066 | 0.5408 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.98 | 0.9777 | 1.303 | 0.03654 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.95 | 0.944 | 0.8324 | 0.06557 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | matched | 0.9881 | 1.534 | 0.02287 | n/a | 0.2347 | - | - | - | - | - | - | - | - | - | - | - | 5 of 20 |
| home_total | 15 | 15 | gbm_conformal | 0.98 | 0.9891 | 1.925 | 0.04699 | 0.2796 | 1.908 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | 0.95 | 0.9718 | 1.421 | 0.08839 | 0.2796 | 1.395 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | matched | 0.995 | 2.441 | 0.03018 | 0.2796 | 2.428 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| home_total | 15 | 15 | pwcf_conformal | 0.98 | 0.9736 | 1.434 | 0.04242 | 0.6547 | -0.2807 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | 0.95 | 0.8679 | 1.046 | 0.09283 | 0.6547 | -0.697 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | matched | 0.9858 | 1.708 | 0.02629 | 0.6547 | -0.0007557 | - | - | - | - | - | - | - | - | - | - | - | 14 of 20 |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9781 | 1.303 | 0.03644 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9453 | 0.8384 | 0.06545 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9879 | 1.524 | 0.02285 | n/a | 0.2251 | - | - | - | - | - | - | - | - | - | - | - | 8 of 20 |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9889 | 1.922 | 0.04701 | 0.2777 | 1.904 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9719 | 1.418 | 0.08829 | 0.2777 | 1.39 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9949 | 2.435 | 0.03013 | 0.2777 | 2.421 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| home_total | 60 | 15 | persistence | point | - | - | - | - | - | 0.424 | 0.8288 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.4508 | 0.8532 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf (beyond definition) | matched | 0.9813 | 1.715 | 0.03686 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | slot_extreme_28d | matched | 0.9617 | 1.563 | 0.04487 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.3522 | 0.6074 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.98 | 0.9781 | 1.604 | 0.04633 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.95 | 0.946 | 1.014 | 0.08163 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | matched | 0.985 | 1.736 | 0.03543 | n/a | 0.1339 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| home_total | 60 | 15 | gbm_conformal | 0.98 | 0.9887 | 2.176 | 0.05489 | 0.306 | 2.152 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | 0.95 | 0.9696 | 1.57 | 0.101 | 0.306 | 1.535 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | matched | 0.9931 | 2.553 | 0.04258 | 0.306 | 2.532 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 60 | 15 | pwcf_conformal | 0.98 | 0.974 | 1.525 | 0.04835 | 0.6717 | -0.1941 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | 0.95 | 0.8712 | 1.075 | 0.0998 | 0.6717 | -0.6742 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | matched | 0.9813 | 1.715 | 0.03686 | 0.6717 | -9.757e-05 | - | - | - | - | - | - | - | - | - | - | - | 19 of 20 |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9787 | 1.587 | 0.04618 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9458 | 1.01 | 0.08184 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9845 | 1.711 | 0.0354 | n/a | 0.1256 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9884 | 2.163 | 0.05484 | 0.306 | 2.142 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9692 | 1.563 | 0.101 | 0.306 | 1.53 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.993 | 2.538 | 0.04255 | 0.306 | 2.52 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 1440 | 15 | persistence | point | - | - | - | - | - | 0.4336 | 0.8361 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.4511 | 0.8535 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf (beyond definition) | matched | 0.9802 | 1.712 | 0.03899 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | slot_extreme_28d | matched | 0.9614 | 1.561 | 0.04569 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.37 | 0.6246 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.98 | 0.9809 | 1.724 | 0.04898 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.95 | 0.951 | 1.094 | 0.08569 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | matched | 0.9849 | 1.823 | 0.03801 | n/a | 0.1007 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| home_total | 1440 | 15 | gbm_conformal | 0.98 | 0.9883 | 2.215 | 0.05657 | 0.3136 | 2.181 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | 0.95 | 0.9696 | 1.603 | 0.1037 | 0.3136 | 1.557 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | matched | 0.9924 | 2.569 | 0.04439 | 0.3136 | 2.538 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 1440 | 15 | pwcf_conformal | 0.98 | 0.9723 | 1.516 | 0.05027 | 0.6808 | -0.2011 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | 0.95 | 0.8691 | 1.075 | 0.1024 | 0.6808 | -0.6728 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | matched | 0.9802 | 1.712 | 0.039 | 0.6808 | -0.0004816 | - | - | - | - | - | - | - | - | - | - | - | 15 of 20 |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9806 | 1.713 | 0.0487 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9502 | 1.076 | 0.08502 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9835 | 1.764 | 0.03789 | n/a | 0.05133 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9881 | 2.178 | 0.05586 | 0.3133 | 2.146 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9687 | 1.565 | 0.1023 | 0.3133 | 1.519 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9923 | 2.521 | 0.04379 | 0.3133 | 2.492 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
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
| heat_pump | 15 | 15 | persistence | point | - | - | - | - | - | 0.7459 | 1.157 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.7501 | 1.202 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf | matched | 0.9863 | 2.144 | 0.05816 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | slot_extreme_28d | matched | 0.9617 | 1.949 | 0.06868 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.5062 | 0.7293 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.98 | 0.9827 | 1.763 | 0.04084 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | 0.95 | 0.9528 | 1.347 | 0.08237 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile | matched | 0.9827 | 1.763 | 0.04854 | n/a | 2.926e-06 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| heat_pump | 15 | 15 | gbm_conformal | 0.98 | 0.975 | 1.647 | 0.05355 | 0.4271 | 1.611 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | 0.95 | 0.8869 | 0.8701 | 0.1107 | 0.4271 | 0.7845 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal | matched | 0.9639 | 1.458 | 0.06181 | 0.4271 | 1.416 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| heat_pump | 15 | 15 | pwcf_conformal | 0.98 | 0.9887 | 2.194 | 0.04918 | 0.8563 | 0.05048 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | 0.95 | 0.9861 | 2.14 | 0.1128 | 0.8563 | -0.00477 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | pwcf_conformal | matched | 0.9863 | 2.144 | 0.05816 | 0.8563 | -8.889e-07 | - | - | - | - | - | - | - | - | - | - | - | 20 of 20 |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9819 | 1.762 | 0.04095 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9538 | 1.349 | 0.08249 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9819 | 1.762 | 0.04865 | n/a | 0.0001173 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9739 | 1.647 | 0.05454 | 0.4333 | 1.61 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.8852 | 0.8801 | 0.1128 | 0.4333 | 0.7931 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.962 | 1.459 | 0.06304 | 0.4333 | 1.416 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| heat_pump | 60 | 15 | persistence | point | - | - | - | - | - | 0.7767 | 1.235 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.7501 | 1.202 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf (beyond definition) | matched | 0.983 | 2.149 | 0.07299 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | slot_extreme_28d | matched | 0.9618 | 1.949 | 0.07747 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.5963 | 0.8476 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.98 | 0.9817 | 1.985 | 0.05006 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | 0.95 | 0.9552 | 1.49 | 0.09795 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile | matched | 0.9816 | 1.985 | 0.06777 | n/a | -0.0008176 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| heat_pump | 60 | 15 | gbm_conformal | 0.98 | 0.9825 | 2.142 | 0.06307 | 0.4972 | 2.102 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | 0.95 | 0.8857 | 1.023 | 0.131 | 0.4972 | 0.9198 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal | matched | 0.9628 | 1.706 | 0.0804 | 0.4972 | 1.654 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| heat_pump | 60 | 15 | pwcf_conformal | 0.98 | 0.9895 | 2.332 | 0.05502 | 0.8627 | 0.1853 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | 0.95 | 0.9827 | 2.144 | 0.1178 | 0.8627 | -0.004613 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | pwcf_conformal | matched | 0.983 | 2.149 | 0.07299 | 0.8627 | -9.99e-07 | - | - | - | - | - | - | - | - | - | - | - | 20 of 20 |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9796 | 1.957 | 0.0501 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.952 | 1.471 | 0.09799 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9796 | 1.956 | 0.06755 | n/a | -0.0005472 | - | - | - | - | - | - | - | - | - | - | - | 4 of 20 |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.983 | 2.151 | 0.06278 | 0.4973 | 2.113 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.8841 | 1.023 | 0.1311 | 0.4973 | 0.9209 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9631 | 1.714 | 0.07996 | 0.4973 | 1.664 | - | - | - | - | - | - | - | - | - | - | - | 4 of 20 |
| heat_pump | 1440 | 15 | persistence | point | - | - | - | - | - | 0.7267 | 1.169 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.7496 | 1.2 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf (beyond definition) | matched | 0.984 | 2.154 | 0.08585 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | slot_extreme_28d | matched | 0.962 | 1.948 | 0.08831 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| heat_pump | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.6109 | 0.8644 | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.98 | 0.9826 | 2.11 | 0.05385 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | 0.95 | 0.9553 | 1.557 | 0.1018 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile | matched | 0.9823 | 2.107 | 0.08459 | n/a | -0.003528 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| heat_pump | 1440 | 15 | gbm_conformal | 0.98 | 0.9834 | 2.211 | 0.06373 | 0.5087 | 2.179 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | 0.95 | 0.889 | 1.087 | 0.1311 | 0.5087 | 0.993 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal | matched | 0.9453 | 1.534 | 0.0932 | 0.5087 | 1.479 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.98 | 0.9917 | 2.417 | 0.05667 | 0.8733 | 0.2669 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | 0.95 | 0.9837 | 2.15 | 0.1185 | 0.8733 | -0.004201 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | pwcf_conformal | matched | 0.984 | 2.154 | 0.08585 | 0.8733 | -8.291e-08 | - | - | - | - | - | - | - | - | - | - | - | 20 of 20 |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9831 | 2.134 | 0.05424 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9546 | 1.597 | 0.1039 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9825 | 2.123 | 0.0852 | n/a | -0.01079 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9836 | 2.234 | 0.06401 | 0.5105 | 2.181 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.893 | 1.093 | 0.1301 | 0.5105 | 0.9796 | - | - | - | - | - | - | - | - | - | - | - | - |
| heat_pump | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.946 | 1.537 | 0.09322 | 0.5105 | 1.462 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| home_household | 15 | 15 | persistence | point | - | - | - | - | - | 0.1337 | 0.3478 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.2289 | 0.5122 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf | matched | 0.9834 | 1.046 | 0.02698 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | slot_extreme_28d | matched | 0.9639 | 0.9579 | 0.03009 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.1297 | 0.3003 | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.98 | 0.9766 | 0.6275 | 0.02096 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | 0.95 | 0.9484 | 0.3617 | 0.03541 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile | matched | 0.9823 | 0.6566 | 0.0191 | n/a | 0.02973 | - | - | - | - | - | - | - | - | - | - | - | 7 of 20 |
| home_household | 15 | 15 | gbm_conformal | 0.98 | 0.9778 | 0.9186 | 0.03125 | 0.1107 | 0.9072 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | 0.95 | 0.9459 | 0.3603 | 0.0498 | 0.1107 | 0.3286 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal | matched | 0.9807 | 1.011 | 0.02831 | 0.1107 | 1.002 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 15 | 15 | pwcf_conformal | 0.98 | 0.9808 | 0.9718 | 0.02979 | 0.2995 | -0.07537 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | 0.95 | 0.9641 | 0.7739 | 0.05346 | 0.2995 | -0.2783 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | pwcf_conformal | matched | 0.9834 | 1.046 | 0.02698 | 0.2995 | -0.0002289 | - | - | - | - | - | - | - | - | - | - | - | 18 of 20 |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.977 | 0.6336 | 0.02094 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9497 | 0.3627 | 0.03548 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9825 | 0.6624 | 0.01908 | n/a | 0.02937 | - | - | - | - | - | - | - | - | - | - | - | 7 of 20 |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.978 | 0.9148 | 0.03102 | 0.1109 | 0.9012 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9464 | 0.3593 | 0.04928 | 0.1109 | 0.3257 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9807 | 1.007 | 0.02811 | 0.1109 | 0.9955 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 60 | 15 | persistence | point | - | - | - | - | - | 0.212 | 0.4877 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.2289 | 0.5122 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf (beyond definition) | matched | 0.9775 | 1.051 | 0.03748 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | slot_extreme_28d | matched | 0.9639 | 0.9578 | 0.03582 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.175 | 0.3622 | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.98 | 0.9751 | 0.8786 | 0.0274 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | 0.95 | 0.9455 | 0.5259 | 0.04803 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile | matched | 0.9771 | 0.8838 | 0.03018 | n/a | 0.005393 | - | - | - | - | - | - | - | - | - | - | - | 7 of 20 |
| home_household | 60 | 15 | gbm_conformal | 0.98 | 0.9782 | 1.218 | 0.03789 | 0.1439 | 1.204 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | 0.95 | 0.9471 | 0.5298 | 0.06364 | 0.1439 | 0.4908 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal | matched | 0.9749 | 1.116 | 0.04177 | 0.1439 | 1.1 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 60 | 15 | pwcf_conformal | 0.98 | 0.9803 | 1.138 | 0.03407 | 0.3198 | 0.08879 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | 0.95 | 0.9627 | 0.8024 | 0.05981 | 0.3198 | -0.2561 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | pwcf_conformal | matched | 0.9775 | 1.05 | 0.03748 | 0.3198 | -0.0008095 | - | - | - | - | - | - | - | - | - | - | - | 12 of 20 |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9772 | 0.9077 | 0.02728 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9476 | 0.544 | 0.04805 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9779 | 0.9097 | 0.03015 | n/a | 0.001958 | - | - | - | - | - | - | - | - | - | - | - | 10 of 20 |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9785 | 1.227 | 0.03786 | 0.144 | 1.212 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9467 | 0.527 | 0.06368 | 0.144 | 0.4866 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9748 | 1.115 | 0.04175 | 0.144 | 1.098 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 1440 | 15 | persistence | point | - | - | - | - | - | 0.2285 | 0.5168 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.2289 | 0.5118 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf (beyond definition) | matched | 0.9751 | 1.052 | 0.04208 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | slot_extreme_28d | matched | 0.9642 | 0.9578 | 0.03769 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.1843 | 0.3759 | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.98 | 0.9755 | 0.952 | 0.02957 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | 0.95 | 0.9473 | 0.5653 | 0.05213 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile | matched | 0.9751 | 0.9509 | 0.03452 | n/a | -0.001093 | - | - | - | - | - | - | - | - | - | - | - | 10 of 20 |
| home_household | 1440 | 15 | gbm_conformal | 0.98 | 0.9777 | 1.257 | 0.03944 | 0.1499 | 1.243 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | 0.95 | 0.9471 | 0.5743 | 0.06652 | 0.1499 | 0.5356 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal | matched | 0.9725 | 1.095 | 0.04592 | 0.1499 | 1.078 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_household | 1440 | 15 | pwcf_conformal | 0.98 | 0.9802 | 1.212 | 0.03625 | 0.3296 | 0.1638 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | 0.95 | 0.9611 | 0.8159 | 0.06299 | 0.3296 | -0.2436 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | pwcf_conformal | matched | 0.9751 | 1.052 | 0.04208 | 0.3296 | -0.0001163 | - | - | - | - | - | - | - | - | - | - | - | 19 of 20 |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9763 | 0.9614 | 0.02941 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.948 | 0.5778 | 0.0521 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9758 | 0.9596 | 0.03441 | n/a | -0.001909 | - | - | - | - | - | - | - | - | - | - | - | 10 of 20 |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9775 | 1.253 | 0.03953 | 0.1499 | 1.238 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9472 | 0.5737 | 0.06654 | 0.1499 | 0.5332 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_household | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9726 | 1.095 | 0.04599 | 0.1499 | 1.075 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 15 | 15 | persistence | point | - | - | - | - | - | 0.7996 | 1.206 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.851 | 1.308 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf | matched | 0.9884 | 2.473 | 0.05549 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | slot_extreme_28d | matched | 0.9635 | 2.246 | 0.06888 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 15 | 15 | gbm_point | point | - | - | - | - | - | 0.6077 | 0.8472 | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.98 | 0.9803 | 2.036 | 0.0505 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | 0.95 | 0.9511 | 1.513 | 0.09862 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile | matched | 0.9873 | 2.198 | 0.05002 | n/a | 0.1647 | - | - | - | - | - | - | - | - | - | - | - | 3 of 20 |
| home_total | 15 | 15 | gbm_conformal | 0.98 | 0.9769 | 2.031 | 0.06144 | 0.4943 | 1.993 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | 0.95 | 0.9117 | 1.197 | 0.1202 | 0.4943 | 1.118 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal | matched | 0.9775 | 2.056 | 0.0603 | 0.4943 | 2.019 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| home_total | 15 | 15 | pwcf_conformal | 0.98 | 0.9881 | 2.459 | 0.05666 | 0.8149 | -0.01422 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | 0.95 | 0.9715 | 2.05 | 0.1174 | 0.8149 | -0.4317 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | pwcf_conformal | matched | 0.9884 | 2.473 | 0.05549 | 0.8149 | -0.0001043 | - | - | - | - | - | - | - | - | - | - | - | 20 of 20 |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9809 | 2.056 | 0.05072 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9531 | 1.523 | 0.09847 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.988 | 2.232 | 0.0504 | n/a | 0.179 | - | - | - | - | - | - | - | - | - | - | - | 5 of 20 |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9765 | 2.034 | 0.06217 | 0.497 | 1.992 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9123 | 1.201 | 0.1208 | 0.497 | 1.117 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 15 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9771 | 2.058 | 0.06103 | 0.497 | 2.016 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| home_total | 60 | 15 | persistence | point | - | - | - | - | - | 0.8685 | 1.327 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.851 | 1.308 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf (beyond definition) | matched | 0.9844 | 2.478 | 0.0731 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | slot_extreme_28d | matched | 0.9636 | 2.246 | 0.08011 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 60 | 15 | gbm_point | point | - | - | - | - | - | 0.6621 | 0.931 | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.98 | 0.9813 | 2.287 | 0.05998 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | 0.95 | 0.9536 | 1.651 | 0.1133 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile | matched | 0.9833 | 2.342 | 0.07074 | n/a | 0.05626 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| home_total | 60 | 15 | gbm_conformal | 0.98 | 0.9786 | 2.375 | 0.06943 | 0.5305 | 2.328 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | 0.95 | 0.9246 | 1.42 | 0.1312 | 0.5305 | 1.332 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal | matched | 0.9732 | 2.153 | 0.08003 | 0.5305 | 2.101 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 60 | 15 | pwcf_conformal | 0.98 | 0.9887 | 2.67 | 0.06317 | 0.8296 | 0.1937 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | 0.95 | 0.9693 | 2.095 | 0.125 | 0.8296 | -0.3921 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | pwcf_conformal | matched | 0.9844 | 2.478 | 0.0731 | 0.8296 | -2.743e-05 | - | - | - | - | - | - | - | - | - | - | - | 20 of 20 |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9817 | 2.315 | 0.06039 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9539 | 1.659 | 0.1133 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9841 | 2.385 | 0.07142 | n/a | 0.07066 | - | - | - | - | - | - | - | - | - | - | - | 2 of 20 |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9787 | 2.385 | 0.06961 | 0.5316 | 2.337 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.925 | 1.43 | 0.1312 | 0.5316 | 1.342 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 60 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9733 | 2.158 | 0.08023 | 0.5316 | 2.105 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 1440 | 15 | persistence | point | - | - | - | - | - | 0.83 | 1.278 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.8503 | 1.305 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf (beyond definition) | matched | 0.9839 | 2.483 | 0.08102 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | slot_extreme_28d | matched | 0.9638 | 2.245 | 0.08582 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 1440 | 15 | gbm_point | point | - | - | - | - | - | 0.676 | 0.9491 | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.98 | 0.9813 | 2.406 | 0.06349 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | 0.95 | 0.9537 | 1.714 | 0.118 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile | matched | 0.9828 | 2.451 | 0.08114 | n/a | 0.04596 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| home_total | 1440 | 15 | gbm_conformal | 0.98 | 0.9797 | 2.48 | 0.0705 | 0.5405 | 2.445 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | 0.95 | 0.9264 | 1.476 | 0.1327 | 0.5405 | 1.4 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal | matched | 0.9712 | 2.12 | 0.08706 | 0.5405 | 2.077 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
| home_total | 1440 | 15 | pwcf_conformal | 0.98 | 0.9893 | 2.755 | 0.0651 | 0.8419 | 0.2752 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | 0.95 | 0.9708 | 2.135 | 0.1273 | 0.8419 | -0.3562 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | pwcf_conformal | matched | 0.9839 | 2.483 | 0.08102 | 0.8419 | -0.0002277 | - | - | - | - | - | - | - | - | - | - | - | 20 of 20 |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.98 | 0.9821 | 2.453 | 0.06375 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | 0.95 | 0.9552 | 1.784 | 0.1209 | n/a | - | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_quantile_perfect_weather (upper bound) | matched | 0.9837 | 2.509 | 0.08189 | n/a | 0.05676 | - | - | - | - | - | - | - | - | - | - | - | 1 of 20 |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.98 | 0.9805 | 2.511 | 0.07035 | 0.5411 | 2.448 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | 0.95 | 0.9308 | 1.507 | 0.1316 | 0.5411 | 1.405 | - | - | - | - | - | - | - | - | - | - | - | - |
| home_total | 1440 | 15 | gbm_conformal_perfect_weather (upper bound) | matched | 0.9719 | 2.146 | 0.08691 | 0.5411 | 2.074 | - | - | - | - | - | - | - | - | - | - | - | 0 of 20 |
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

Split precovid: not comparable. Its validation part lies in another season than its test part, so the validation p99 is not a peak level for the test part; its rows are shown but not used for the peak finding.

## Heat pumps

Per home: skill = 1 - pinball(model) / pinball(persistence) at the same level and steps; margin = mean unused headroom of the bound (kW) at the matched level; relative_margin = that margin divided by the home's train-period mean of the same target (the headline margin row: a larger load alone does not count as harder; a home whose mean is not above 0 is left out). Difference = home_total minus home_household, paired per home on the same forecast times (the steps both targets have); p from the two-sided Wilcoxon signed-rank test over the n homes with a value for both targets, of which n effective have a non-zero difference (the test drops zero differences). Winter: target time in Dec-Feb (local). The skill headline is level 0.98, the same level for both targets. matched*: each target at its own matched level (each matches pwcf's validation success separately), so the two levels can differ.

| window | horizon min | model | level | metric | part | n homes | n effective | median home_total | median home_household | median difference | difference q25 | difference q75 | Wilcoxon p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 15 | pwcf | matched* | skill | all | 20 | 20 | 0.836 | 0.6072 | 0.2369 | 0.2099 | 0.2745 | 1.907e-06 |
| main | 15 | pwcf | matched* | skill | winter | 19 | 19 | 0.9114 | 0.6163 | 0.2983 | 0.2459 | 0.355 | 3.815e-06 |
| main | 15 | pwcf | matched* | skill | rest | 20 | 20 | 0.8125 | 0.601 | 0.2162 | 0.183 | 0.2369 | 1.907e-06 |
| main | 15 | pwcf | matched | relative_margin | all | 20 | 20 | 2.324 | 2.989 | -0.7469 | -1.499 | -0.1221 | 0.002325 |
| main | 15 | pwcf | matched | relative_margin | winter | 19 | 19 | 3.265 | 3.039 | -0.07163 | -0.7863 | 0.4764 | 0.7983 |
| main | 15 | pwcf | matched | relative_margin | rest | 20 | 20 | 2.138 | 2.933 | -0.8725 | -1.592 | -0.3355 | 0.0002613 |
| main | 15 | pwcf | matched | margin | all | 20 | 20 | 1.768 | 0.9528 | 0.6453 | 0.493 | 0.7743 | 1.907e-06 |
| main | 15 | pwcf | matched | margin | winter | 19 | 19 | 2.063 | 0.946 | 1.028 | 0.8759 | 1.404 | 3.815e-06 |
| main | 15 | pwcf | matched | margin | rest | 20 | 20 | 1.66 | 0.9537 | 0.569 | 0.4171 | 0.7281 | 1.907e-06 |
| main | 15 | gbm_quantile | 0.98 | skill | all | 20 | 20 | 0.7829 | 0.6861 | 0.09346 | 0.06329 | 0.1311 | 3.815e-06 |
| main | 15 | gbm_quantile | 0.98 | skill | winter | 19 | 19 | 0.8569 | 0.7094 | 0.1516 | 0.1276 | 0.1956 | 3.815e-06 |
| main | 15 | gbm_quantile | 0.98 | skill | rest | 20 | 20 | 0.7501 | 0.6859 | 0.06698 | 0.03831 | 0.09612 | 3.624e-05 |
| main | 15 | gbm_quantile | matched* | skill | all | 20 | 20 | 0.8608 | 0.7211 | 0.1377 | 0.1124 | 0.1714 | 1.907e-06 |
| main | 15 | gbm_quantile | matched* | skill | winter | 19 | 19 | 0.9166 | 0.7431 | 0.1756 | 0.1496 | 0.2139 | 3.815e-06 |
| main | 15 | gbm_quantile | matched* | skill | rest | 20 | 20 | 0.8405 | 0.7207 | 0.1192 | 0.1022 | 0.1436 | 1.907e-06 |
| main | 15 | gbm_quantile | matched | relative_margin | all | 20 | 20 | 2.322 | 2.19 | 0.05463 | -0.1826 | 0.5163 | 0.498 |
| main | 15 | gbm_quantile | matched | relative_margin | winter | 19 | 19 | 3.41 | 2.379 | 0.6633 | 0.2533 | 1.406 | 0.0007896 |
| main | 15 | gbm_quantile | matched | relative_margin | rest | 20 | 20 | 2.005 | 2.178 | 0.009481 | -0.2802 | 0.2655 | 0.8408 |
| main | 15 | gbm_quantile | matched | margin | all | 20 | 20 | 1.494 | 0.6491 | 0.8473 | 0.7444 | 0.9966 | 1.907e-06 |
| main | 15 | gbm_quantile | matched | margin | winter | 19 | 19 | 2.084 | 0.6826 | 1.411 | 1.291 | 1.733 | 3.815e-06 |
| main | 15 | gbm_quantile | matched | margin | rest | 20 | 20 | 1.416 | 0.6361 | 0.7988 | 0.6517 | 0.8768 | 1.907e-06 |
| main | 15 | gbm_conformal | 0.98 | skill | all | 20 | 20 | 0.7174 | 0.5418 | 0.1796 | 0.159 | 0.2215 | 3.815e-06 |
| main | 15 | gbm_conformal | 0.98 | skill | winter | 19 | 19 | 0.8495 | 0.5567 | 0.296 | 0.2441 | 0.3695 | 3.815e-06 |
| main | 15 | gbm_conformal | 0.98 | skill | rest | 20 | 20 | 0.6674 | 0.5404 | 0.1392 | 0.09798 | 0.1827 | 1.335e-05 |
| main | 15 | gbm_conformal | matched* | skill | all | 20 | 20 | 0.8159 | 0.5928 | 0.2272 | 0.1961 | 0.2678 | 1.907e-06 |
| main | 15 | gbm_conformal | matched* | skill | winter | 19 | 19 | 0.9055 | 0.6097 | 0.294 | 0.264 | 0.3536 | 3.815e-06 |
| main | 15 | gbm_conformal | matched* | skill | rest | 20 | 20 | 0.7828 | 0.5915 | 0.203 | 0.1729 | 0.2208 | 1.907e-06 |
| main | 15 | gbm_conformal | matched | relative_margin | all | 20 | 20 | 4.201 | 3.61 | -0.05628 | -0.9616 | 0.6768 | 0.5459 |
| main | 15 | gbm_conformal | matched | relative_margin | winter | 19 | 19 | 4.224 | 3.717 | -0.1293 | -1.074 | 0.7871 | 0.5678 |
| main | 15 | gbm_conformal | matched | relative_margin | rest | 20 | 20 | 4.201 | 3.61 | -0.06068 | -0.9654 | 0.6756 | 0.5459 |
| main | 15 | gbm_conformal | matched | margin | all | 20 | 20 | 2.443 | 1.106 | 1.336 | 1.329 | 1.342 | 1.907e-06 |
| main | 15 | gbm_conformal | matched | margin | winter | 19 | 19 | 2.45 | 1.107 | 1.348 | 1.336 | 1.361 | 3.815e-06 |
| main | 15 | gbm_conformal | matched | margin | rest | 20 | 20 | 2.438 | 1.107 | 1.333 | 1.328 | 1.338 | 1.907e-06 |
| precovid | 15 | pwcf | matched* | skill | all | 20 | 20 | 0.8377 | 0.5772 | 0.2324 | 0.2103 | 0.3113 | 1.907e-06 |
| precovid | 15 | pwcf | matched* | skill | winter | 20 | 20 | 0.8406 | 0.5819 | 0.2389 | 0.2124 | 0.317 | 1.907e-06 |
| precovid | 15 | pwcf | matched* | skill | rest | 20 | 20 | 0.8193 | 0.5742 | 0.2302 | 0.1995 | 0.3248 | 1.907e-06 |
| precovid | 15 | pwcf | matched | relative_margin | all | 20 | 20 | 3.352 | 3.445 | 0.165 | -0.3794 | 0.7635 | 0.5217 |
| precovid | 15 | pwcf | matched | relative_margin | winter | 20 | 20 | 3.274 | 3.407 | 0.1534 | -0.5063 | 0.8821 | 0.5958 |
| precovid | 15 | pwcf | matched | relative_margin | rest | 20 | 20 | 3.853 | 3.384 | 0.2747 | -0.2616 | 0.6696 | 0.114 |
| precovid | 15 | pwcf | matched | margin | all | 20 | 20 | 2.292 | 0.9843 | 1.196 | 0.9386 | 1.649 | 1.907e-06 |
| precovid | 15 | pwcf | matched | margin | winter | 20 | 20 | 2.145 | 0.9986 | 1.227 | 0.9233 | 1.474 | 1.907e-06 |
| precovid | 15 | pwcf | matched | margin | rest | 20 | 20 | 2.321 | 0.9885 | 1.167 | 0.82 | 2.065 | 1.907e-06 |
| precovid | 15 | gbm_quantile | 0.98 | skill | all | 20 | 20 | 0.8543 | 0.6808 | 0.1639 | 0.1451 | 0.2125 | 1.907e-06 |
| precovid | 15 | gbm_quantile | 0.98 | skill | winter | 20 | 20 | 0.8588 | 0.6794 | 0.1754 | 0.1506 | 0.2097 | 1.907e-06 |
| precovid | 15 | gbm_quantile | 0.98 | skill | rest | 20 | 20 | 0.8401 | 0.6832 | 0.1481 | 0.1199 | 0.2239 | 1.907e-06 |
| precovid | 15 | gbm_quantile | matched* | skill | all | 20 | 20 | 0.8542 | 0.7113 | 0.136 | 0.1205 | 0.1828 | 1.907e-06 |
| precovid | 15 | gbm_quantile | matched* | skill | winter | 20 | 20 | 0.8566 | 0.7076 | 0.1455 | 0.1273 | 0.1814 | 1.907e-06 |
| precovid | 15 | gbm_quantile | matched* | skill | rest | 20 | 20 | 0.8423 | 0.711 | 0.124 | 0.09775 | 0.1941 | 1.907e-06 |
| precovid | 15 | gbm_quantile | matched | relative_margin | all | 20 | 20 | 3.242 | 2.163 | 1 | 0.297 | 1.494 | 3.624e-05 |
| precovid | 15 | gbm_quantile | matched | relative_margin | winter | 20 | 20 | 3.248 | 2.162 | 1.062 | 0.3188 | 1.556 | 6.294e-05 |
| precovid | 15 | gbm_quantile | matched | relative_margin | rest | 20 | 20 | 3.332 | 2.165 | 0.999 | 0.6586 | 1.371 | 1.335e-05 |
| precovid | 15 | gbm_quantile | matched | margin | all | 20 | 20 | 1.942 | 0.6668 | 1.326 | 1.221 | 1.565 | 1.907e-06 |
| precovid | 15 | gbm_quantile | matched | margin | winter | 20 | 20 | 1.943 | 0.6654 | 1.344 | 1.232 | 1.593 | 1.907e-06 |
| precovid | 15 | gbm_quantile | matched | margin | rest | 20 | 20 | 1.863 | 0.6713 | 1.287 | 1.158 | 1.746 | 1.907e-06 |
| precovid | 15 | gbm_conformal | 0.98 | skill | all | 20 | 20 | 0.833 | 0.5273 | 0.2815 | 0.2615 | 0.3671 | 1.907e-06 |
| precovid | 15 | gbm_conformal | 0.98 | skill | winter | 20 | 20 | 0.8368 | 0.5295 | 0.2931 | 0.2674 | 0.374 | 1.907e-06 |
| precovid | 15 | gbm_conformal | 0.98 | skill | rest | 20 | 20 | 0.8119 | 0.5271 | 0.2803 | 0.2367 | 0.3434 | 1.907e-06 |
| precovid | 15 | gbm_conformal | matched* | skill | all | 20 | 20 | 0.8354 | 0.5733 | 0.239 | 0.2206 | 0.3287 | 1.907e-06 |
| precovid | 15 | gbm_conformal | matched* | skill | winter | 20 | 20 | 0.8392 | 0.5766 | 0.2491 | 0.2277 | 0.3327 | 1.907e-06 |
| precovid | 15 | gbm_conformal | matched* | skill | rest | 20 | 20 | 0.8147 | 0.5735 | 0.2409 | 0.1964 | 0.3062 | 1.907e-06 |
| precovid | 15 | gbm_conformal | matched | relative_margin | all | 20 | 20 | 3.646 | 3.263 | -0.2232 | -1.044 | 0.4171 | 0.1429 |
| precovid | 15 | gbm_conformal | matched | relative_margin | winter | 20 | 20 | 3.643 | 3.263 | -0.2289 | -1.049 | 0.4203 | 0.1429 |
| precovid | 15 | gbm_conformal | matched | relative_margin | rest | 20 | 20 | 3.644 | 3.263 | -0.2053 | -1.025 | 0.3902 | 0.1536 |
| precovid | 15 | gbm_conformal | matched | margin | all | 20 | 20 | 2.039 | 1.01 | 1.031 | 1.018 | 1.058 | 1.907e-06 |
| precovid | 15 | gbm_conformal | matched | margin | winter | 20 | 20 | 2.039 | 1.01 | 1.03 | 1.018 | 1.044 | 1.907e-06 |
| precovid | 15 | gbm_conformal | matched | margin | rest | 20 | 20 | 2.043 | 1.01 | 1.035 | 1.022 | 1.065 | 1.907e-06 |
| main | 60 | pwcf | matched* | skill | all | 20 | 20 | 0.8274 | 0.6508 | 0.1646 | 0.1505 | 0.2058 | 1.907e-06 |
| main | 60 | pwcf | matched* | skill | winter | 19 | 19 | 0.8882 | 0.6511 | 0.245 | 0.1994 | 0.2767 | 3.815e-06 |
| main | 60 | pwcf | matched* | skill | rest | 20 | 20 | 0.8025 | 0.6449 | 0.1519 | 0.1248 | 0.1903 | 1.907e-06 |
| main | 60 | pwcf | matched | relative_margin | all | 20 | 20 | 2.331 | 2.999 | -0.757 | -1.51 | -0.1273 | 0.002325 |
| main | 60 | pwcf | matched | relative_margin | winter | 19 | 19 | 3.265 | 3.058 | -0.09009 | -0.8055 | 0.4643 | 0.7983 |
| main | 60 | pwcf | matched | relative_margin | rest | 20 | 20 | 2.146 | 2.947 | -0.8821 | -1.602 | -0.3448 | 0.0002098 |
| main | 60 | pwcf | matched | margin | all | 20 | 20 | 1.779 | 0.9589 | 0.6452 | 0.4925 | 0.7724 | 1.907e-06 |
| main | 60 | pwcf | matched | margin | winter | 19 | 19 | 2.066 | 0.9506 | 1.032 | 0.8756 | 1.407 | 3.815e-06 |
| main | 60 | pwcf | matched | margin | rest | 20 | 20 | 1.671 | 0.9598 | 0.5685 | 0.4163 | 0.7275 | 1.907e-06 |
| main | 60 | gbm_quantile | 0.98 | skill | all | 20 | 20 | 0.7808 | 0.7414 | 0.0375 | 0.002022 | 0.08033 | 0.001432 |
| main | 60 | gbm_quantile | 0.98 | skill | winter | 19 | 19 | 0.8494 | 0.7509 | 0.1086 | 0.06357 | 0.1273 | 7.629e-06 |
| main | 60 | gbm_quantile | 0.98 | skill | rest | 20 | 20 | 0.754 | 0.7368 | 0.01384 | -0.01456 | 0.06818 | 0.1231 |
| main | 60 | gbm_quantile | matched* | skill | all | 20 | 20 | 0.837 | 0.7205 | 0.1057 | 0.07212 | 0.1536 | 1.907e-06 |
| main | 60 | gbm_quantile | matched* | skill | winter | 19 | 19 | 0.8855 | 0.7267 | 0.1607 | 0.1255 | 0.187 | 3.815e-06 |
| main | 60 | gbm_quantile | matched* | skill | rest | 20 | 20 | 0.8143 | 0.7161 | 0.09051 | 0.06628 | 0.1489 | 1.907e-06 |
| main | 60 | gbm_quantile | matched | relative_margin | all | 20 | 20 | 2.621 | 2.793 | -0.2984 | -0.743 | 0.2236 | 0.05826 |
| main | 60 | gbm_quantile | matched | relative_margin | winter | 19 | 19 | 3.893 | 2.951 | 0.2313 | -0.228 | 0.9237 | 0.1336 |
| main | 60 | gbm_quantile | matched | relative_margin | rest | 20 | 20 | 2.365 | 2.776 | -0.4443 | -0.8081 | 0.132 | 0.00639 |
| main | 60 | gbm_quantile | matched | margin | all | 20 | 20 | 1.719 | 0.8549 | 0.8918 | 0.7302 | 0.9823 | 1.907e-06 |
| main | 60 | gbm_quantile | matched | margin | winter | 19 | 19 | 2.183 | 0.8631 | 1.363 | 1.195 | 1.6 | 3.815e-06 |
| main | 60 | gbm_quantile | matched | margin | rest | 20 | 20 | 1.641 | 0.848 | 0.8117 | 0.6479 | 0.882 | 1.907e-06 |
| main | 60 | gbm_conformal | 0.98 | skill | all | 20 | 20 | 0.7298 | 0.638 | 0.1053 | 0.05484 | 0.1396 | 5.722e-06 |
| main | 60 | gbm_conformal | 0.98 | skill | winter | 19 | 19 | 0.8508 | 0.6458 | 0.1878 | 0.1259 | 0.2469 | 3.815e-06 |
| main | 60 | gbm_conformal | 0.98 | skill | rest | 20 | 20 | 0.7013 | 0.6354 | 0.07589 | 0.02725 | 0.1099 | 8.202e-05 |
| main | 60 | gbm_conformal | matched* | skill | all | 20 | 20 | 0.7941 | 0.6082 | 0.1866 | 0.1431 | 0.2323 | 1.907e-06 |
| main | 60 | gbm_conformal | matched* | skill | winter | 19 | 19 | 0.8854 | 0.6192 | 0.2463 | 0.2122 | 0.3078 | 3.815e-06 |
| main | 60 | gbm_conformal | matched* | skill | rest | 20 | 20 | 0.765 | 0.6055 | 0.1603 | 0.1218 | 0.1958 | 1.907e-06 |
| main | 60 | gbm_conformal | matched | relative_margin | all | 20 | 20 | 4.385 | 3.876 | -0.1617 | -1.053 | 0.5781 | 0.4304 |
| main | 60 | gbm_conformal | matched | relative_margin | winter | 19 | 19 | 4.443 | 3.983 | -0.2314 | -1.181 | 0.598 | 0.418 |
| main | 60 | gbm_conformal | matched | relative_margin | rest | 20 | 20 | 4.385 | 3.876 | -0.1668 | -1.055 | 0.5771 | 0.4091 |
| main | 60 | gbm_conformal | matched | margin | all | 20 | 20 | 2.557 | 1.185 | 1.371 | 1.358 | 1.381 | 1.907e-06 |
| main | 60 | gbm_conformal | matched | margin | winter | 19 | 19 | 2.568 | 1.183 | 1.388 | 1.366 | 1.4 | 3.815e-06 |
| main | 60 | gbm_conformal | matched | margin | rest | 20 | 20 | 2.553 | 1.186 | 1.366 | 1.357 | 1.378 | 1.907e-06 |
| precovid | 60 | pwcf | matched* | skill | all | 20 | 20 | 0.819 | 0.6383 | 0.1756 | 0.138 | 0.2038 | 1.907e-06 |
| precovid | 60 | pwcf | matched* | skill | winter | 20 | 20 | 0.819 | 0.642 | 0.1711 | 0.1399 | 0.2138 | 1.907e-06 |
| precovid | 60 | pwcf | matched* | skill | rest | 20 | 20 | 0.7924 | 0.6367 | 0.166 | 0.1306 | 0.2077 | 1.907e-06 |
| precovid | 60 | pwcf | matched | relative_margin | all | 20 | 20 | 3.357 | 3.478 | 0.1612 | -0.3961 | 0.7448 | 0.5459 |
| precovid | 60 | pwcf | matched | relative_margin | winter | 20 | 20 | 3.28 | 3.43 | 0.153 | -0.5235 | 0.8756 | 0.5958 |
| precovid | 60 | pwcf | matched | relative_margin | rest | 20 | 20 | 3.846 | 3.402 | 0.2697 | -0.2865 | 0.6421 | 0.1327 |
| precovid | 60 | pwcf | matched | margin | all | 20 | 20 | 2.305 | 0.9934 | 1.195 | 0.9372 | 1.65 | 1.907e-06 |
| precovid | 60 | pwcf | matched | margin | winter | 20 | 20 | 2.154 | 1.005 | 1.228 | 0.919 | 1.482 | 1.907e-06 |
| precovid | 60 | pwcf | matched | margin | rest | 20 | 20 | 2.33 | 0.9937 | 1.163 | 0.8192 | 2.057 | 1.907e-06 |
| precovid | 60 | gbm_quantile | 0.98 | skill | all | 20 | 20 | 0.8447 | 0.7393 | 0.1126 | 0.08014 | 0.1432 | 1.907e-06 |
| precovid | 60 | gbm_quantile | 0.98 | skill | winter | 20 | 20 | 0.8425 | 0.7401 | 0.1178 | 0.08394 | 0.1427 | 1.907e-06 |
| precovid | 60 | gbm_quantile | 0.98 | skill | rest | 20 | 20 | 0.845 | 0.741 | 0.1082 | 0.07091 | 0.1468 | 9.537e-06 |
| precovid | 60 | gbm_quantile | matched* | skill | all | 20 | 20 | 0.8172 | 0.7129 | 0.1073 | 0.07843 | 0.1481 | 3.815e-06 |
| precovid | 60 | gbm_quantile | matched* | skill | winter | 20 | 20 | 0.8154 | 0.7168 | 0.1214 | 0.08007 | 0.1461 | 3.815e-06 |
| precovid | 60 | gbm_quantile | matched* | skill | rest | 20 | 20 | 0.8174 | 0.7125 | 0.102 | 0.0672 | 0.1531 | 5.722e-06 |
| precovid | 60 | gbm_quantile | matched | relative_margin | all | 20 | 20 | 3.464 | 2.888 | 0.7293 | -0.1997 | 1.028 | 0.06372 |
| precovid | 60 | gbm_quantile | matched | relative_margin | winter | 20 | 20 | 3.508 | 2.88 | 0.715 | -0.1826 | 1.075 | 0.04844 |
| precovid | 60 | gbm_quantile | matched | relative_margin | rest | 20 | 20 | 3.493 | 2.923 | 0.6096 | -0.193 | 0.895 | 0.04844 |
| precovid | 60 | gbm_quantile | matched | margin | all | 20 | 20 | 2.074 | 0.9126 | 1.237 | 1.1 | 1.376 | 1.907e-06 |
| precovid | 60 | gbm_quantile | matched | margin | winter | 20 | 20 | 2.095 | 0.9086 | 1.226 | 1.124 | 1.429 | 1.907e-06 |
| precovid | 60 | gbm_quantile | matched | margin | rest | 20 | 20 | 1.996 | 0.9245 | 1.147 | 1.027 | 1.481 | 1.907e-06 |
| precovid | 60 | gbm_conformal | 0.98 | skill | all | 20 | 20 | 0.8269 | 0.6487 | 0.1774 | 0.1224 | 0.2503 | 1.907e-06 |
| precovid | 60 | gbm_conformal | 0.98 | skill | winter | 20 | 20 | 0.8372 | 0.6568 | 0.192 | 0.1425 | 0.2486 | 1.907e-06 |
| precovid | 60 | gbm_conformal | 0.98 | skill | rest | 20 | 20 | 0.8048 | 0.6477 | 0.1645 | 0.09901 | 0.2601 | 1.907e-06 |
| precovid | 60 | gbm_conformal | matched* | skill | all | 20 | 20 | 0.8041 | 0.6108 | 0.191 | 0.1352 | 0.2684 | 1.907e-06 |
| precovid | 60 | gbm_conformal | matched* | skill | winter | 20 | 20 | 0.8098 | 0.6206 | 0.2085 | 0.1559 | 0.2673 | 1.907e-06 |
| precovid | 60 | gbm_conformal | matched* | skill | rest | 20 | 20 | 0.7739 | 0.6129 | 0.1798 | 0.1064 | 0.2777 | 1.907e-06 |
| precovid | 60 | gbm_conformal | matched | relative_margin | all | 20 | 20 | 3.83 | 3.617 | -0.4104 | -1.297 | 0.1981 | 0.03999 |
| precovid | 60 | gbm_conformal | matched | relative_margin | winter | 20 | 20 | 3.834 | 3.614 | -0.4159 | -1.303 | 0.2085 | 0.03277 |
| precovid | 60 | gbm_conformal | matched | relative_margin | rest | 20 | 20 | 3.819 | 3.625 | -0.3928 | -1.277 | 0.1739 | 0.03623 |
| precovid | 60 | gbm_conformal | matched | margin | all | 20 | 20 | 2.14 | 1.115 | 1.025 | 1.015 | 1.038 | 1.907e-06 |
| precovid | 60 | gbm_conformal | matched | margin | winter | 20 | 20 | 2.14 | 1.116 | 1.028 | 1.013 | 1.038 | 1.907e-06 |
| precovid | 60 | gbm_conformal | matched | margin | rest | 20 | 20 | 2.134 | 1.114 | 1.019 | 1.01 | 1.038 | 1.907e-06 |
| main | 1440 | pwcf | matched* | skill | all | 20 | 20 | 0.8264 | 0.6377 | 0.1764 | 0.1577 | 0.2112 | 1.907e-06 |
| main | 1440 | pwcf | matched* | skill | winter | 19 | 19 | 0.8841 | 0.6475 | 0.2395 | 0.2124 | 0.2692 | 3.815e-06 |
| main | 1440 | pwcf | matched* | skill | rest | 20 | 20 | 0.7919 | 0.6315 | 0.1611 | 0.1431 | 0.1826 | 1.907e-06 |
| main | 1440 | pwcf | matched | relative_margin | all | 20 | 20 | 2.329 | 3 | -0.7612 | -1.509 | -0.133 | 0.002325 |
| main | 1440 | pwcf | matched | relative_margin | winter | 19 | 19 | 3.255 | 3.05 | -0.101 | -0.7904 | 0.4593 | 0.8288 |
| main | 1440 | pwcf | matched | relative_margin | rest | 20 | 20 | 2.139 | 2.948 | -0.8934 | -1.602 | -0.3501 | 0.0002098 |
| main | 1440 | pwcf | matched | margin | all | 20 | 20 | 1.775 | 0.9597 | 0.6391 | 0.4898 | 0.7696 | 1.907e-06 |
| main | 1440 | pwcf | matched | margin | winter | 19 | 19 | 2.068 | 0.9512 | 1.031 | 0.8697 | 1.409 | 3.815e-06 |
| main | 1440 | pwcf | matched | margin | rest | 20 | 20 | 1.666 | 0.961 | 0.5639 | 0.4114 | 0.7245 | 1.907e-06 |
| main | 1440 | gbm_quantile | 0.98 | skill | all | 20 | 20 | 0.775 | 0.7439 | 0.03849 | 0.01111 | 0.06341 | 8.202e-05 |
| main | 1440 | gbm_quantile | 0.98 | skill | winter | 19 | 19 | 0.8462 | 0.7608 | 0.09472 | 0.06515 | 0.1175 | 3.815e-06 |
| main | 1440 | gbm_quantile | 0.98 | skill | rest | 20 | 20 | 0.7568 | 0.7385 | 0.01422 | -0.0107 | 0.04338 | 0.06372 |
| main | 1440 | gbm_quantile | matched* | skill | all | 20 | 20 | 0.8294 | 0.7102 | 0.1164 | 0.1 | 0.1513 | 1.907e-06 |
| main | 1440 | gbm_quantile | matched* | skill | winter | 19 | 19 | 0.885 | 0.7311 | 0.1644 | 0.1342 | 0.1984 | 3.815e-06 |
| main | 1440 | gbm_quantile | matched* | skill | rest | 20 | 20 | 0.811 | 0.7078 | 0.09979 | 0.0815 | 0.1292 | 1.907e-06 |
| main | 1440 | gbm_quantile | matched | relative_margin | all | 20 | 20 | 2.743 | 2.901 | -0.375 | -0.9326 | -0.004074 | 0.009436 |
| main | 1440 | gbm_quantile | matched | relative_margin | winter | 19 | 19 | 3.897 | 2.943 | 0.3188 | -0.444 | 0.7497 | 0.3124 |
| main | 1440 | gbm_quantile | matched | relative_margin | rest | 20 | 20 | 2.51 | 2.905 | -0.4483 | -0.9843 | -0.09815 | 0.0004826 |
| main | 1440 | gbm_quantile | matched | margin | all | 20 | 20 | 1.758 | 0.9029 | 0.9049 | 0.6789 | 0.975 | 1.907e-06 |
| main | 1440 | gbm_quantile | matched | margin | winter | 19 | 19 | 2.37 | 0.9533 | 1.397 | 1.092 | 1.731 | 3.815e-06 |
| main | 1440 | gbm_quantile | matched | margin | rest | 20 | 20 | 1.669 | 0.896 | 0.8177 | 0.6212 | 0.902 | 1.907e-06 |
| main | 1440 | gbm_conformal | 0.98 | skill | all | 20 | 20 | 0.7292 | 0.6596 | 0.08179 | 0.07154 | 0.1123 | 3.815e-06 |
| main | 1440 | gbm_conformal | 0.98 | skill | winter | 19 | 19 | 0.8377 | 0.667 | 0.1669 | 0.137 | 0.2028 | 3.815e-06 |
| main | 1440 | gbm_conformal | 0.98 | skill | rest | 20 | 20 | 0.6912 | 0.6579 | 0.05378 | 0.03696 | 0.09293 | 0.0001678 |
| main | 1440 | gbm_conformal | matched* | skill | all | 20 | 20 | 0.7866 | 0.6176 | 0.1822 | 0.1622 | 0.2103 | 1.907e-06 |
| main | 1440 | gbm_conformal | matched* | skill | winter | 19 | 19 | 0.8731 | 0.6232 | 0.2492 | 0.2187 | 0.2775 | 3.815e-06 |
| main | 1440 | gbm_conformal | matched* | skill | rest | 20 | 20 | 0.7514 | 0.6155 | 0.1634 | 0.1411 | 0.197 | 1.907e-06 |
| main | 1440 | gbm_conformal | matched | relative_margin | all | 20 | 20 | 4.421 | 3.807 | -0.06528 | -0.9531 | 0.7045 | 0.5706 |
| main | 1440 | gbm_conformal | matched | relative_margin | winter | 19 | 19 | 4.462 | 3.914 | -0.174 | -1.065 | 0.661 | 0.5153 |
| main | 1440 | gbm_conformal | matched | relative_margin | rest | 20 | 20 | 4.424 | 3.806 | -0.0693 | -0.9556 | 0.7119 | 0.5459 |
| main | 1440 | gbm_conformal | matched | margin | all | 20 | 20 | 2.573 | 1.164 | 1.409 | 1.395 | 1.416 | 1.907e-06 |
| main | 1440 | gbm_conformal | matched | margin | winter | 19 | 19 | 2.577 | 1.162 | 1.414 | 1.398 | 1.435 | 3.815e-06 |
| main | 1440 | gbm_conformal | matched | margin | rest | 20 | 20 | 2.57 | 1.164 | 1.406 | 1.395 | 1.417 | 1.907e-06 |
| precovid | 1440 | pwcf | matched* | skill | all | 20 | 20 | 0.7894 | 0.6284 | 0.1519 | 0.1233 | 0.1954 | 1.907e-06 |
| precovid | 1440 | pwcf | matched* | skill | winter | 20 | 20 | 0.792 | 0.6311 | 0.1585 | 0.1342 | 0.2045 | 1.907e-06 |
| precovid | 1440 | pwcf | matched* | skill | rest | 20 | 20 | 0.772 | 0.6164 | 0.1479 | 0.1108 | 0.209 | 1.907e-06 |
| precovid | 1440 | pwcf | matched | relative_margin | all | 20 | 20 | 3.368 | 3.469 | 0.164 | -0.3809 | 0.7628 | 0.5459 |
| precovid | 1440 | pwcf | matched | relative_margin | winter | 20 | 20 | 3.295 | 3.431 | 0.1491 | -0.5184 | 0.8681 | 0.5958 |
| precovid | 1440 | pwcf | matched | relative_margin | rest | 20 | 20 | 3.862 | 3.386 | 0.2474 | -0.2838 | 0.6811 | 0.1536 |
| precovid | 1440 | pwcf | matched | margin | all | 20 | 20 | 2.305 | 0.9899 | 1.204 | 0.9377 | 1.654 | 1.907e-06 |
| precovid | 1440 | pwcf | matched | margin | winter | 20 | 20 | 2.174 | 1.005 | 1.235 | 0.9225 | 1.487 | 1.907e-06 |
| precovid | 1440 | pwcf | matched | margin | rest | 20 | 20 | 2.322 | 0.991 | 1.166 | 0.8181 | 2.087 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | 0.98 | skill | all | 20 | 20 | 0.8305 | 0.7477 | 0.09623 | 0.0707 | 0.1197 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | 0.98 | skill | winter | 20 | 20 | 0.8296 | 0.7518 | 0.102 | 0.06592 | 0.1247 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | 0.98 | skill | rest | 20 | 20 | 0.8337 | 0.7419 | 0.08993 | 0.05212 | 0.1402 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | matched* | skill | all | 20 | 20 | 0.789 | 0.7058 | 0.102 | 0.05916 | 0.124 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | matched* | skill | winter | 20 | 20 | 0.7881 | 0.708 | 0.1004 | 0.05319 | 0.1311 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | matched* | skill | rest | 20 | 20 | 0.7907 | 0.6936 | 0.09129 | 0.051 | 0.1498 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | matched | relative_margin | all | 20 | 20 | 3.569 | 3.075 | 0.4341 | -0.4353 | 0.9385 | 0.1054 |
| precovid | 1440 | gbm_quantile | matched | relative_margin | winter | 20 | 20 | 3.646 | 3.078 | 0.4941 | -0.3706 | 0.9004 | 0.114 |
| precovid | 1440 | gbm_quantile | matched | relative_margin | rest | 20 | 20 | 3.528 | 3.062 | 0.2148 | -0.3536 | 0.7439 | 0.33 |
| precovid | 1440 | gbm_quantile | matched | margin | all | 20 | 20 | 2.17 | 0.8928 | 1.282 | 1.101 | 1.498 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | matched | margin | winter | 20 | 20 | 2.212 | 0.888 | 1.299 | 1.116 | 1.55 | 1.907e-06 |
| precovid | 1440 | gbm_quantile | matched | margin | rest | 20 | 20 | 2.054 | 0.9086 | 1.178 | 0.9664 | 1.539 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | 0.98 | skill | all | 20 | 20 | 0.8244 | 0.6638 | 0.1518 | 0.1289 | 0.22 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | 0.98 | skill | winter | 20 | 20 | 0.8232 | 0.6647 | 0.1659 | 0.1389 | 0.2181 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | 0.98 | skill | rest | 20 | 20 | 0.8191 | 0.6612 | 0.1522 | 0.09966 | 0.2168 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | matched* | skill | all | 20 | 20 | 0.7819 | 0.606 | 0.1722 | 0.1378 | 0.245 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | matched* | skill | winter | 20 | 20 | 0.786 | 0.6101 | 0.1905 | 0.1525 | 0.2427 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | matched* | skill | rest | 20 | 20 | 0.7612 | 0.6039 | 0.1726 | 0.1088 | 0.2411 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | matched | relative_margin | all | 20 | 20 | 3.78 | 3.56 | -0.4535 | -1.203 | 0.2455 | 0.03277 |
| precovid | 1440 | gbm_conformal | matched | relative_margin | winter | 20 | 20 | 3.784 | 3.552 | -0.4575 | -1.211 | 0.2621 | 0.03623 |
| precovid | 1440 | gbm_conformal | matched | relative_margin | rest | 20 | 20 | 3.763 | 3.584 | -0.4402 | -1.177 | 0.1944 | 0.03999 |
| precovid | 1440 | gbm_conformal | matched | margin | all | 20 | 20 | 2.114 | 1.097 | 1.012 | 1.004 | 1.044 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | matched | margin | winter | 20 | 20 | 2.112 | 1.096 | 1.014 | 1.008 | 1.036 | 1.907e-06 |
| precovid | 1440 | gbm_conformal | matched | margin | rest | 20 | 20 | 2.099 | 1.099 | 0.9998 | 0.9881 | 1.035 | 1.907e-06 |

## Steps left out and training rows per fit

| target | horizon min | window | peak limit kW | val steps left out | test steps left out | GBM rows dropped (train/val/test) | train rows available | train rows used |
|---|---|---|---|---|---|---|---|---|
| transformer | 15 | main | 150.6 | 4 | 1282 | 11625/4/1282 | 46934 | 46934 |
| transformer | 15 | precovid | 101.3 | 0 | 143 | 11485/0/143 | 35362 | 35362 |
| home_total | 15 | main | - | 80 | 30146 | 235295/80/30146 | 935885 | 200000 |
| home_total | 15 | precovid | - | 0 | 2860 | 232495/0/2860 | 704445 | 200000 |
| home_household | 15 | main | - | 80 | 30146 | 235295/80/30146 | 935885 | 200000 |
| home_household | 15 | precovid | - | 0 | 2860 | 232495/0/2860 | 704445 | 200000 |
| heat_pump | 15 | main | - | 80 | 29184 | 235295/80/29184 | 935885 | 200000 |
| heat_pump | 15 | precovid | - | 0 | 2860 | 232495/0/2860 | 704445 | 200000 |
| transformer | 60 | main | 150.6 | 4 | 1280 | 11625/4/1280 | 46931 | 46931 |
| transformer | 60 | precovid | 101.3 | 0 | 143 | 11485/0/143 | 35359 | 35359 |
| home_total | 60 | main | - | 80 | 30108 | 235295/80/30108 | 935825 | 200000 |
| home_total | 60 | precovid | - | 0 | 2860 | 232495/0/2860 | 704385 | 200000 |
| home_household | 60 | main | - | 80 | 30108 | 235295/80/30108 | 935825 | 200000 |
| home_household | 60 | precovid | - | 0 | 2860 | 232495/0/2860 | 704385 | 200000 |
| heat_pump | 60 | main | - | 80 | 29146 | 235295/80/29146 | 935825 | 200000 |
| heat_pump | 60 | precovid | - | 0 | 2860 | 232495/0/2860 | 704385 | 200000 |
| transformer | 1440 | main | 150.6 | 4 | 1280 | 11625/4/1280 | 46839 | 46839 |
| transformer | 1440 | precovid | 101.3 | 0 | 143 | 11485/0/143 | 35267 | 35267 |
| home_total | 1440 | main | - | 80 | 30019 | 235295/80/30019 | 933985 | 200000 |
| home_total | 1440 | precovid | - | 0 | 2860 | 232495/0/2860 | 702545 | 200000 |
| home_household | 1440 | main | - | 80 | 30019 | 235295/80/30019 | 933985 | 200000 |
| home_household | 1440 | precovid | - | 0 | 2860 | 232495/0/2860 | 702545 | 200000 |
| heat_pump | 1440 | main | - | 80 | 29057 | 235295/80/29057 | 933985 | 200000 |
| heat_pump | 1440 | precovid | - | 0 | 2860 | 232495/0/2860 | 702545 | 200000 |

## Figures

![calibration](calibration.png)

Peak week: split main, horizon 15 min, seven days around the highest scored transformer value of the test part.

![peak week](peak_week.png)

Per-home skill of gbm_conformal at level 0.98 over all test steps, home_total against home_household.

![heat-pump skill](heatpump_skill.png)
