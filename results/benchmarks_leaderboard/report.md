# Forecast study: benchmarks_leaderboard

Config hash 9ee0a98fccb98fe441e5e24430136e8033fb996a1ce433c65c5ce5574b292ab9, runtime 952.1 s, seed 0. Datasets (source): urban6-ev00-s0 (simbench), urban6_2024-ev00-s0 (simbench), urban6_2034-ev00-s0 (simbench), rural3-ev00-s0 (simbench), rural3_2024-ev00-s0 (simbench), rural3_2034-ev00-s0 (simbench).

PWCF row: the published PWCF rule (thesis 2025, §4.2.1, Eqs. 4.1-4.17); rows at horizons above 1 step apply it beyond its 1-step definition

How to read this report:

- At the 60-min sampling interval every value is the worst value of each hour (the highest 15-min value, the lowest for v_lower), and the 1 h horizon forecasts the next hour block.
- Gradient boosting uses at most 200000 training rows per model: when a fit has more, a seeded random subsample is kept (the training-rows table lists rows available and used).
- Text values such as "n/a (0 events)" or "n/a (offset infinite: ...)" mean no number exists; they are shown as text, never as 0 or 1.
- Early warning: a violation is early when a forecast issued before it began flagged it (median lead in minutes over early violations), late when only forecasts issued at or after its start flagged it, missed when never flagged; onset unknown when it starts a series or follows a gap, so its lead cannot be judged. A false alarm is a run of warnings touching no violation step, counted per 30 days of scored steps.
- pwcf is the published PWCF rule and has no nominal level. Its row is labelled "matched": the other bounds are shifted on the validation period until their validation success equals pwcf's (level "matched"). The exceptions are the raw slot rules slot_extreme_28d (my own baseline: the per-slot maximum, or minimum, of the past 28 days) and slot_extreme_28d_daytype (the same over days of the target's day type): scored unshifted like the reference and also labelled "matched". pwcf_conformal, slot_extreme_28d_conformal and slot_extreme_28d_daytype_conformal are those rules shifted on validation.
- Success is the share of test steps where the truth stays inside the bound; margin is the mean unused headroom on the worst-case side (violated steps count 0).

## Verdict

A model beats pwcf only if, at the matched level, its test success is at least pwcf's and its mean margin is strictly smaller. Success and margin are pooled over every feeder and dataset.

| target | horizon min | interval min | window | pwcf success | pwcf margin | statement |
|---|---|---|---|---|---|---|
| v_upper | 15 | 15 | winter | 0.9951 | 0.002782 | gbm_quantile beats pwcf |
| v_upper | 15 | 15 | summer | 0.9985 | 0.001788 | gbm_quantile, pwcf_conformal beat pwcf |
| v_lower | 15 | 15 | winter | 0.9851 | 0.004235 | no model beats pwcf |
| v_lower | 15 | 15 | summer | 0.9941 | 0.003034 | gbm_quantile, pwcf_conformal beat pwcf |
| line_loading | 15 | 15 | winter | 0.9906 | 3.432 | no model beats pwcf |
| line_loading | 15 | 15 | summer | 0.9936 | 2.719 | gbm_conformal, gbm_quantile, pwcf_conformal beat pwcf |
| trafo_loading | 15 | 15 | winter | 0.9922 | 9.642 | no model beats pwcf |
| trafo_loading | 15 | 15 | summer | 0.9954 | 7.357 | gbm_quantile, pwcf_conformal beat pwcf |
| v_upper | 60 | 15 | winter | 0.9898 | 0.002845 | gbm_quantile, slot_extreme_28d_conformal, slot_extreme_28d_daytype_conformal beat pwcf |
| v_upper | 60 | 15 | summer | 0.9924 | 0.001791 | gbm_quantile beats pwcf |
| v_lower | 60 | 15 | winter | 0.9755 | 0.004252 | no model beats pwcf |
| v_lower | 60 | 15 | summer | 0.9911 | 0.003042 | gbm_quantile beats pwcf |
| line_loading | 60 | 15 | winter | 0.9794 | 3.447 | pwcf_conformal beats pwcf |
| line_loading | 60 | 15 | summer | 0.985 | 2.73 | gbm_quantile, pwcf_conformal, slot_extreme_28d_conformal, slot_extreme_28d_daytype_conformal beat pwcf |
| trafo_loading | 60 | 15 | winter | 0.9788 | 9.649 | pwcf_conformal beats pwcf |
| trafo_loading | 60 | 15 | summer | 0.9887 | 7.375 | gbm_quantile beats pwcf |
| v_upper | 1440 | 15 | winter | 0.9842 | 0.002809 | gbm_quantile, slot_extreme_28d, slot_extreme_28d_conformal, slot_extreme_28d_daytype, slot_extreme_28d_daytype_conformal beat pwcf |
| v_upper | 1440 | 15 | summer | 0.9576 | 0.001787 | gbm_quantile, slot_extreme_28d_daytype_conformal beat pwcf |
| v_lower | 1440 | 15 | winter | 0.9707 | 0.004212 | gbm_quantile beats pwcf |
| v_lower | 1440 | 15 | summer | 0.9871 | 0.003062 | no model beats pwcf |
| line_loading | 1440 | 15 | winter | 0.9706 | 3.425 | no model beats pwcf |
| line_loading | 1440 | 15 | summer | 0.9765 | 2.748 | no model beats pwcf |
| trafo_loading | 1440 | 15 | winter | 0.9686 | 9.6 | gbm_quantile beats pwcf |
| trafo_loading | 1440 | 15 | summer | 0.9788 | 7.411 | no model beats pwcf |
| v_upper | 60 | 60 | winter | 0.9867 | 0.002127 | gbm_quantile, slot_extreme_28d, slot_extreme_28d_conformal, slot_extreme_28d_daytype beat pwcf |
| v_upper | 60 | 60 | summer | 0.9809 | 0.001548 | gbm_quantile, pwcf_conformal, slot_extreme_28d_daytype_conformal beat pwcf |
| v_lower | 60 | 60 | winter | 0.971 | 0.004568 | gbm_quantile beats pwcf |
| v_lower | 60 | 60 | summer | 0.987 | 0.00369 | gbm_conformal, gbm_quantile, pwcf_conformal beat pwcf |
| line_loading | 60 | 60 | winter | 0.9743 | 3.707 | no model beats pwcf |
| line_loading | 60 | 60 | summer | 0.9753 | 3.242 | gbm_conformal, gbm_quantile, pwcf_conformal, slot_extreme_28d_daytype, slot_extreme_28d_daytype_conformal beat pwcf |
| trafo_loading | 60 | 60 | winter | 0.9755 | 10.16 | no model beats pwcf |
| trafo_loading | 60 | 60 | summer | 0.9814 | 8.365 | slot_extreme_28d_daytype beats pwcf |
| v_upper | 1440 | 60 | winter | 0.9784 | 0.002149 | gbm_quantile, slot_extreme_28d, slot_extreme_28d_conformal, slot_extreme_28d_daytype, slot_extreme_28d_daytype_conformal beat pwcf |
| v_upper | 1440 | 60 | summer | 0.9473 | 0.001541 | gbm_quantile, slot_extreme_28d_daytype_conformal beat pwcf |
| v_lower | 1440 | 60 | winter | 0.9664 | 0.004517 | gbm_quantile beats pwcf |
| v_lower | 1440 | 60 | summer | 0.9848 | 0.003713 | pwcf_conformal beats pwcf |
| line_loading | 1440 | 60 | winter | 0.9663 | 3.679 | no model beats pwcf |
| line_loading | 1440 | 60 | summer | 0.9699 | 3.256 | gbm_conformal, slot_extreme_28d, slot_extreme_28d_daytype beat pwcf |
| trafo_loading | 1440 | 60 | winter | 0.9654 | 10.04 | no model beats pwcf |
| trafo_loading | 1440 | 60 | summer | 0.9759 | 8.4 | gbm_conformal, pwcf_conformal, slot_extreme_28d_daytype beat pwcf |

## Window winter

Point baselines show MAE and RMSE; bounds show success, margin, pinball and CRPS (CRPS only for offset models). Feeder wins: series where the matched bound has success at least and margin below pwcf's.

| target | horizon min | interval min | model | level | success | margin | pinball | CRPS | offset | MAE | RMSE | events | recall | precision | early | late | missed | onset unknown | median lead min | false alarms per 30 d | feeder wins |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| line_loading | 15 | 15 | persistence | point | - | - | - | - | - | 0.6878 | 1.494 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 15 | 15 | seasonal_week | point | - | - | - | - | - | 1.312 | 2.658 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 15 | 15 | pwcf | matched | 0.9906 | 3.432 | 0.04431 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d | matched | 0.9367 | 2.646 | 0.08136 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 15 | 15 | slot_extreme_28d_daytype | matched | 0.9083 | 2.287 | 0.1131 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 15 | 15 | gbm_quantile | 0.98 | 0.9681 | 1.783 | 0.05537 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_quantile | 0.95 | 0.9336 | 1.333 | 0.1061 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_quantile | matched | 0.986 | 2.119 | 0.03464 | n/a | 0.3431 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 12 of 48 |
| line_loading | 15 | 15 | gbm_conformal | 0.98 | 0.9634 | 2.04 | 0.0988 | 0.5298 | 1.997 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_conformal | 0.95 | 0.9212 | 1.251 | 0.1616 | 0.5298 | 1.163 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_conformal | matched | 0.979 | 2.764 | 0.0664 | 0.5298 | 2.741 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| line_loading | 15 | 15 | pwcf_conformal | 0.98 | 0.9828 | 3.173 | 0.07581 | 1.677 | -0.2625 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | pwcf_conformal | 0.95 | 0.9558 | 2.966 | 0.1664 | 1.677 | -0.4761 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | pwcf_conformal | matched | 0.9906 | 3.432 | 0.04431 | 1.677 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.971 | 3.105 | 0.09633 | 1.66 | 0.479 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9352 | 2.641 | 0.1845 | 1.66 | -0.005 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9852 | 3.766 | 0.05927 | 1.66 | 1.154 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9656 | 2.988 | 0.1094 | 1.53 | 0.741 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.92 | 2.338 | 0.1985 | 1.53 | 0.056 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9812 | 3.715 | 0.0694 | 1.53 | 1.487 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 60 | 15 | persistence | point | - | - | - | - | - | 1.39 | 3.211 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 15 | seasonal_week | point | - | - | - | - | - | 1.313 | 2.659 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 15 | pwcf | matched | 0.9794 | 3.447 | 0.09566 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d | matched | 0.9367 | 2.647 | 0.1092 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| line_loading | 60 | 15 | slot_extreme_28d_daytype | matched | 0.9082 | 2.288 | 0.1367 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| line_loading | 60 | 15 | gbm_quantile | 0.98 | 0.9661 | 2.721 | 0.08417 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_quantile | 0.95 | 0.925 | 2.04 | 0.1666 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_quantile | matched | 0.9731 | 2.807 | 0.08596 | n/a | 0.08845 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| line_loading | 60 | 15 | gbm_conformal | 0.98 | 0.9647 | 3.213 | 0.1641 | 0.83 | 3.176 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_conformal | 0.95 | 0.9214 | 1.945 | 0.2615 | 0.83 | 1.838 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_conformal | matched | 0.9632 | 3.137 | 0.1683 | 0.83 | 3.098 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 60 | 15 | pwcf_conformal | 0.98 | 0.9803 | 3.474 | 0.09239 | 1.765 | 0.02695 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | pwcf_conformal | 0.95 | 0.9525 | 3.091 | 0.1877 | 1.765 | -0.367 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | pwcf_conformal | matched | 0.9794 | 3.447 | 0.09566 | 1.765 | -0.0002093 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| line_loading | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9711 | 3.107 | 0.09635 | 1.66 | 0.48 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9352 | 2.642 | 0.1845 | 1.66 | -0.005 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9699 | 3.073 | 0.09958 | 1.66 | 0.445 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| line_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9657 | 2.99 | 0.1095 | 1.53 | 0.742 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9201 | 2.34 | 0.1985 | 1.53 | 0.057 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9644 | 2.951 | 0.1128 | 1.53 | 0.702 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 48 |
| line_loading | 1440 | 15 | persistence | point | - | - | - | - | - | 1.328 | 2.613 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 1.312 | 2.66 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 15 | pwcf | matched | 0.9706 | 3.425 | 0.1363 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d | matched | 0.9362 | 2.643 | 0.1337 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.9074 | 2.279 | 0.1579 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 1440 | 15 | gbm_quantile | 0.98 | 0.9596 | 2.982 | 0.09737 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_quantile | 0.95 | 0.9192 | 2.235 | 0.1905 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_quantile | matched | 0.9547 | 2.951 | 0.128 | n/a | -0.03199 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| line_loading | 1440 | 15 | gbm_conformal | 0.98 | 0.9642 | 3.747 | 0.18 | 0.9443 | 3.788 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_conformal | 0.95 | 0.9229 | 2.345 | 0.2932 | 0.9443 | 2.307 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_conformal | matched | 0.9495 | 3.052 | 0.2263 | 0.9443 | 3.062 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 1440 | 15 | pwcf_conformal | 0.98 | 0.9797 | 3.727 | 0.1001 | 1.801 | 0.3094 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | pwcf_conformal | 0.95 | 0.9534 | 3.141 | 0.1993 | 1.801 | -0.2947 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | pwcf_conformal | matched | 0.9706 | 3.425 | 0.1363 | 1.801 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9717 | 3.127 | 0.09637 | 1.66 | 0.505 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9357 | 2.642 | 0.1848 | 1.66 | -0.001 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.958 | 2.845 | 0.1292 | 1.66 | 0.213 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 6 of 48 |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9662 | 3.009 | 0.1095 | 1.528 | 0.771 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9212 | 2.343 | 0.1986 | 1.528 | 0.07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9514 | 2.659 | 0.1436 | 1.528 | 0.406 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 6 of 48 |
| line_loading | 60 | 60 | persistence | point | - | - | - | - | - | 1.436 | 3.29 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 60 | seasonal_week | point | - | - | - | - | - | 1.484 | 2.979 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 60 | pwcf | matched | 0.9743 | 3.707 | 0.1347 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d | matched | 0.9358 | 2.837 | 0.1416 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| line_loading | 60 | 60 | slot_extreme_28d_daytype | matched | 0.9078 | 2.461 | 0.1657 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| line_loading | 60 | 60 | gbm_quantile | 0.98 | 0.9641 | 2.795 | 0.08411 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_quantile | 0.95 | 0.9255 | 2.147 | 0.17 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_quantile | matched | 0.9648 | 2.798 | 0.1119 | n/a | 0.002705 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| line_loading | 60 | 60 | gbm_conformal | 0.98 | 0.9658 | 3.527 | 0.1692 | 0.9025 | 3.475 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_conformal | 0.95 | 0.927 | 2.159 | 0.2721 | 0.9025 | 2.034 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_conformal | matched | 0.9522 | 2.856 | 0.211 | 0.9025 | 2.774 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| line_loading | 60 | 60 | pwcf_conformal | 0.98 | 0.9839 | 3.993 | 0.09754 | 1.895 | 0.292 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | pwcf_conformal | 0.95 | 0.9562 | 3.424 | 0.2033 | 1.895 | -0.2929 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | pwcf_conformal | matched | 0.9743 | 3.707 | 0.1347 | 1.895 | -0.0003077 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 47 of 48 |
| line_loading | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9719 | 3.367 | 0.102 | 1.745 | 0.553 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9358 | 2.837 | 0.197 | 1.745 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_conformal | matched | 0.959 | 3.065 | 0.1367 | 1.745 | 0.24 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 48 |
| line_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9666 | 3.236 | 0.1145 | 1.613 | 0.819 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9241 | 2.545 | 0.2099 | 1.613 | 0.091 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9515 | 2.877 | 0.1503 | 1.613 | 0.444 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| line_loading | 1440 | 60 | persistence | point | - | - | - | - | - | 1.464 | 2.858 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 1.483 | 2.982 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 60 | pwcf | matched | 0.9663 | 3.679 | 0.1745 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d | matched | 0.9351 | 2.831 | 0.1643 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.9069 | 2.45 | 0.1853 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 1440 | 60 | gbm_quantile | 0.98 | 0.9592 | 3.205 | 0.09953 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_quantile | 0.95 | 0.9169 | 2.432 | 0.2022 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_quantile | matched | 0.9482 | 3.12 | 0.1575 | n/a | -0.08904 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 9 of 48 |
| line_loading | 1440 | 60 | gbm_conformal | 0.98 | 0.9681 | 4.335 | 0.1919 | 1.05 | 4.407 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_conformal | 0.95 | 0.9264 | 2.674 | 0.317 | 1.05 | 2.659 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_conformal | matched | 0.9433 | 3.129 | 0.2745 | 1.05 | 3.146 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 1440 | 60 | pwcf_conformal | 0.98 | 0.9804 | 4.156 | 0.106 | 1.92 | 0.4899 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | pwcf_conformal | 0.95 | 0.9559 | 3.495 | 0.2158 | 1.92 | -0.1914 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | pwcf_conformal | matched | 0.9663 | 3.679 | 0.1745 | 1.92 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9727 | 3.4 | 0.1019 | 1.744 | 0.593 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9352 | 2.832 | 0.1973 | 1.744 | 0.001 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9494 | 2.943 | 0.1621 | 1.744 | 0.119 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 8 of 48 |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9671 | 3.255 | 0.1145 | 1.609 | 0.85 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9249 | 2.548 | 0.2099 | 1.609 | 0.107 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9423 | 2.713 | 0.1756 | 1.609 | 0.283 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 48 |
| trafo_loading | 15 | 15 | persistence | point | - | - | - | - | - | 2.152 | 3.288 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 15 | 15 | seasonal_week | point | - | - | - | - | - | 4.034 | 6.005 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 15 | 15 | pwcf | matched | 0.9922 | 9.642 | 0.1305 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d | matched | 0.9223 | 7.107 | 0.2572 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype | matched | 0.877 | 5.923 | 0.3822 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 15 | 15 | gbm_quantile | 0.98 | 0.9711 | 5.235 | 0.1497 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_quantile | 0.95 | 0.9358 | 3.925 | 0.2961 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_quantile | matched | 0.9845 | 6.172 | 0.09903 | n/a | 0.9581 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 15 | 15 | gbm_conformal | 0.98 | 0.9582 | 5.116 | 0.1937 | 1.484 | 5.12 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_conformal | 0.95 | 0.9112 | 3.542 | 0.3663 | 1.484 | 3.44 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_conformal | matched | 0.9756 | 6.277 | 0.1287 | 1.484 | 6.32 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 6 |
| trafo_loading | 15 | 15 | pwcf_conformal | 0.98 | 0.9866 | 8.662 | 0.1985 | 3.303 | -0.9894 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | pwcf_conformal | 0.95 | 0.9666 | 7.089 | 0.4122 | 3.303 | -2.598 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | pwcf_conformal | matched | 0.9921 | 9.635 | 0.1305 | 3.303 | -0.00684 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 6 |
| trafo_loading | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9748 | 9.38 | 0.252 | 3.716 | 2.381 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9336 | 7.387 | 0.5145 | 3.716 | 0.301 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9854 | 10.67 | 0.1672 | 3.716 | 3.695 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.966 | 8.781 | 0.2815 | 3.481 | 3.066 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9209 | 6.776 | 0.5493 | 3.481 | 0.947 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9789 | 10.13 | 0.1912 | 3.481 | 4.455 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | persistence | point | - | - | - | - | - | 4.422 | 6.783 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 15 | seasonal_week | point | - | - | - | - | - | 4.035 | 6.007 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 15 | pwcf | matched | 0.9788 | 9.649 | 0.3084 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d | matched | 0.9222 | 7.109 | 0.3616 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype | matched | 0.8769 | 5.924 | 0.4668 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | gbm_quantile | 0.98 | 0.9637 | 7.628 | 0.2376 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_quantile | 0.95 | 0.9262 | 5.845 | 0.4625 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_quantile | matched | 0.9741 | 8.315 | 0.2876 | n/a | 0.7086 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | gbm_conformal | 0.98 | 0.9637 | 8.641 | 0.3066 | 2.316 | 8.756 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_conformal | 0.95 | 0.9135 | 5.651 | 0.5858 | 2.316 | 5.583 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_conformal | matched | 0.9522 | 7.653 | 0.3811 | 2.316 | 7.725 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 6 |
| trafo_loading | 60 | 15 | pwcf_conformal | 0.98 | 0.9856 | 10.52 | 0.2435 | 3.665 | 0.8825 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | pwcf_conformal | 0.95 | 0.9601 | 8.142 | 0.4974 | 3.665 | -1.553 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | pwcf_conformal | matched | 0.9788 | 9.649 | 0.3084 | 3.665 | -2.507e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 6 of 6 |
| trafo_loading | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9748 | 9.382 | 0.2521 | 3.717 | 2.381 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9336 | 7.391 | 0.5146 | 3.717 | 0.303 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9644 | 8.63 | 0.3195 | 3.717 | 1.606 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9662 | 8.793 | 0.2815 | 3.481 | 3.076 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9209 | 6.781 | 0.5493 | 3.481 | 0.951 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9552 | 8.135 | 0.3502 | 3.481 | 2.392 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 15 | persistence | point | - | - | - | - | - | 3.994 | 5.857 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 4.033 | 6.005 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 15 | pwcf | matched | 0.9686 | 9.6 | 0.4008 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d | matched | 0.9212 | 7.093 | 0.4037 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.8753 | 5.892 | 0.5026 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 15 | gbm_quantile | 0.98 | 0.9571 | 8.086 | 0.2622 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_quantile | 0.95 | 0.9072 | 6.073 | 0.5136 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_quantile | matched | 0.9694 | 8.749 | 0.3621 | n/a | 0.6879 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 6 |
| trafo_loading | 1440 | 15 | gbm_conformal | 0.98 | 0.9588 | 9.027 | 0.3344 | 2.607 | 9.444 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_conformal | 0.95 | 0.9095 | 6.13 | 0.6416 | 2.607 | 6.352 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_conformal | matched | 0.9356 | 7.407 | 0.4817 | 2.607 | 7.734 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 15 | pwcf_conformal | 0.98 | 0.9789 | 10.64 | 0.2727 | 3.822 | 1.067 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | pwcf_conformal | 0.95 | 0.956 | 8.677 | 0.552 | 3.822 | -0.9585 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | pwcf_conformal | matched | 0.9686 | 9.596 | 0.4007 | 3.822 | -0.003948 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 6 |
| trafo_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9757 | 9.461 | 0.2521 | 3.723 | 2.481 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9348 | 7.428 | 0.5147 | 3.723 | 0.361 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.9575 | 8.236 | 0.3724 | 3.723 | 1.214 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9667 | 8.831 | 0.2813 | 3.48 | 3.152 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.922 | 6.802 | 0.5489 | 3.48 | 1.011 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9473 | 7.748 | 0.4037 | 3.48 | 2.022 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 60 | persistence | point | - | - | - | - | - | 4.432 | 6.658 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 60 | seasonal_week | point | - | - | - | - | - | 4.415 | 6.46 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 60 | pwcf | matched | 0.9755 | 10.16 | 0.458 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d | matched | 0.9245 | 7.394 | 0.4659 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype | matched | 0.8755 | 6.158 | 0.5574 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 60 | gbm_quantile | 0.98 | 0.9497 | 7.113 | 0.2624 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_quantile | 0.95 | 0.9134 | 5.704 | 0.4844 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_quantile | matched | 0.9572 | 7.471 | 0.3959 | n/a | 0.3759 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 60 | gbm_conformal | 0.98 | 0.9678 | 9.153 | 0.3 | 2.446 | 9.257 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_conformal | 0.95 | 0.9141 | 5.967 | 0.5851 | 2.446 | 5.889 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_conformal | matched | 0.9359 | 6.914 | 0.4898 | 2.446 | 6.911 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 6 |
| trafo_loading | 60 | 60 | pwcf_conformal | 0.98 | 0.9887 | 11.94 | 0.2655 | 3.961 | 1.81 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | pwcf_conformal | 0.95 | 0.9666 | 9.489 | 0.5497 | 3.961 | -0.6881 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | pwcf_conformal | matched | 0.9748 | 10.11 | 0.4573 | 3.961 | -0.04784 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 6 |
| trafo_loading | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9743 | 9.933 | 0.2599 | 3.792 | 2.658 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9387 | 7.811 | 0.534 | 3.792 | 0.447 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_conformal | matched | 0.9515 | 8.28 | 0.4459 | 3.792 | 0.943 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9685 | 9.473 | 0.2848 | 3.573 | 3.545 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9189 | 7.039 | 0.5687 | 3.573 | 0.98 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9371 | 7.623 | 0.477 | 3.573 | 1.609 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 60 | persistence | point | - | - | - | - | - | 4.244 | 6.177 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 4.414 | 6.466 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 60 | pwcf | matched | 0.9654 | 10.04 | 0.4908 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d | matched | 0.9233 | 7.371 | 0.4735 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.8735 | 6.116 | 0.5653 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 60 | gbm_quantile | 0.98 | 0.945 | 7.707 | 0.299 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_quantile | 0.95 | 0.8962 | 6.049 | 0.5545 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_quantile | matched | 0.963 | 8.574 | 0.4476 | n/a | 0.9078 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 6 |
| trafo_loading | 1440 | 60 | gbm_conformal | 0.98 | 0.9696 | 10.61 | 0.3217 | 2.82 | 11.19 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_conformal | 0.95 | 0.9156 | 6.859 | 0.6463 | 2.82 | 7.222 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_conformal | matched | 0.9318 | 7.611 | 0.5536 | 2.82 | 8.035 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 6 |
| trafo_loading | 1440 | 60 | pwcf_conformal | 0.98 | 0.9796 | 11.5 | 0.2788 | 4.031 | 1.492 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | pwcf_conformal | 0.95 | 0.9567 | 9.458 | 0.5807 | 4.031 | -0.6093 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | pwcf_conformal | matched | 0.9651 | 10.02 | 0.4907 | 4.031 | -0.02162 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 6 |
| trafo_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9745 | 9.944 | 0.2601 | 3.797 | 2.694 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9397 | 7.849 | 0.5344 | 3.797 | 0.513 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9509 | 8.261 | 0.4532 | 3.797 | 0.948 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9684 | 9.447 | 0.2852 | 3.566 | 3.565 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9208 | 7.091 | 0.5668 | 3.566 | 1.084 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9366 | 7.611 | 0.4831 | 3.566 | 1.643 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| v_lower | 15 | 15 | persistence | point | - | - | - | - | - | 0.001021 | 0.001673 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.001646 | 0.002695 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 15 | 15 | pwcf | matched | 0.9851 | 0.004235 | 7.432e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d | matched | 0.9376 | 0.003323 | 0.0001156 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | slot_extreme_28d_daytype | matched | 0.9032 | 0.002788 | 0.0001616 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | gbm_quantile | 0.98 | 0.9705 | 0.002734 | 8.182e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_quantile | 0.95 | 0.9355 | 0.001961 | 0.0001545 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_quantile | matched | 0.9798 | 0.002997 | 6.251e-05 | n/a | 0.0002696 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 9 of 48 |
| v_lower | 15 | 15 | gbm_conformal | 0.98 | 0.955 | 0.002497 | 0.0001148 | 0.0007064 | 0.002468 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_conformal | 0.95 | 0.9049 | 0.00158 | 0.000204 | 0.0007064 | 0.001486 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_conformal | matched | 0.9662 | 0.002869 | 9.016e-05 | 0.0007064 | 0.002856 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | pwcf_conformal | 0.98 | 0.9797 | 0.003916 | 9.926e-05 | 0.001699 | -0.0003243 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | pwcf_conformal | 0.95 | 0.9603 | 0.003307 | 0.0002026 | 0.001699 | -0.000951 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | pwcf_conformal | matched | 0.9851 | 0.004235 | 7.432e-05 | 0.001699 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9757 | 0.004197 | 0.000118 | 0.001804 | 0.00091 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9441 | 0.003408 | 0.0002322 | 0.001804 | 9e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9825 | 0.004628 | 8.96e-05 | 0.001804 | 0.00135 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9707 | 0.004094 | 0.0001312 | 0.001693 | 0.00138 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.933 | 0.003119 | 0.0002467 | 0.001693 | 0.00036 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9777 | 0.004503 | 0.0001015 | 0.001693 | 0.0018 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | persistence | point | - | - | - | - | - | 0.00197 | 0.003265 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.001646 | 0.002695 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 15 | pwcf | matched | 0.9755 | 0.004252 | 0.0001465 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d | matched | 0.9376 | 0.003324 | 0.0001592 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | slot_extreme_28d_daytype | matched | 0.9031 | 0.002789 | 0.0001973 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | gbm_quantile | 0.98 | 0.9662 | 0.003649 | 0.0001125 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_quantile | 0.95 | 0.9293 | 0.00271 | 0.000219 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_quantile | matched | 0.9729 | 0.003847 | 0.0001382 | n/a | 0.0002043 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_lower | 60 | 15 | gbm_conformal | 0.98 | 0.9627 | 0.003976 | 0.0001589 | 0.001017 | 0.003973 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_conformal | 0.95 | 0.909 | 0.002379 | 0.0002928 | 0.001017 | 0.002274 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_conformal | matched | 0.9487 | 0.003387 | 0.0001974 | 0.001017 | 0.003357 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | pwcf_conformal | 0.98 | 0.9829 | 0.004678 | 0.0001156 | 0.00183 | 0.0004345 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | pwcf_conformal | 0.95 | 0.9561 | 0.003651 | 0.0002319 | 0.00183 | -0.000621 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | pwcf_conformal | matched | 0.9755 | 0.004252 | 0.0001465 | 0.00183 | -2.068e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 44 of 48 |
| v_lower | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9757 | 0.004198 | 0.000118 | 0.001805 | 0.00091 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9441 | 0.003408 | 0.0002323 | 0.001805 | 9e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9673 | 0.003887 | 0.0001487 | 0.001805 | 0.00059 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 48 |
| v_lower | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9708 | 0.004095 | 0.0001312 | 0.001692 | 0.00138 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.933 | 0.00312 | 0.0002468 | 0.001692 | 0.00036 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.962 | 0.003737 | 0.0001629 | 0.001692 | 0.00101 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 1440 | 15 | persistence | point | - | - | - | - | - | 0.001651 | 0.002636 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.001646 | 0.002697 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 15 | pwcf | matched | 0.9707 | 0.004212 | 0.0001576 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d | matched | 0.9368 | 0.003319 | 0.0001631 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.9019 | 0.002777 | 0.0002012 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 1440 | 15 | gbm_quantile | 0.98 | 0.9638 | 0.003785 | 0.0001183 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_quantile | 0.95 | 0.9226 | 0.002805 | 0.0002312 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_quantile | matched | 0.9714 | 0.004012 | 0.0001483 | n/a | 0.0002349 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 18 of 48 |
| v_lower | 1440 | 15 | gbm_conformal | 0.98 | 0.9603 | 0.004137 | 0.0001689 | 0.001078 | 0.004239 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_conformal | 0.95 | 0.9108 | 0.002606 | 0.0003083 | 0.001078 | 0.002609 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_conformal | matched | 0.9463 | 0.003544 | 0.0002135 | 0.001078 | 0.003618 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| v_lower | 1440 | 15 | pwcf_conformal | 0.98 | 0.9779 | 0.004583 | 0.000121 | 0.00183 | 0.0003811 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | pwcf_conformal | 0.95 | 0.9547 | 0.003732 | 0.0002416 | 0.00183 | -0.0004976 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | pwcf_conformal | matched | 0.9707 | 0.004211 | 0.0001576 | 0.00183 | -7.887e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 43 of 48 |
| v_lower | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9759 | 0.004222 | 0.0001183 | 0.001808 | 0.00094 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9449 | 0.003422 | 0.0002327 | 0.001808 | 0.00011 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.967 | 0.003882 | 0.0001528 | 0.001808 | 0.00059 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 48 |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9711 | 0.00412 | 0.0001313 | 0.001694 | 0.00142 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9339 | 0.003135 | 0.000247 | 0.001694 | 0.00039 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9615 | 0.003724 | 0.0001671 | 0.001694 | 0.00101 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_lower | 60 | 60 | persistence | point | - | - | - | - | - | 0.002042 | 0.003279 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 60 | seasonal_week | point | - | - | - | - | - | 0.001888 | 0.003009 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 60 | pwcf | matched | 0.971 | 0.004568 | 0.0001831 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d | matched | 0.9352 | 0.003539 | 0.0001914 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 60 | slot_extreme_28d_daytype | matched | 0.9022 | 0.00303 | 0.0002318 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 60 | gbm_quantile | 0.98 | 0.9669 | 0.004147 | 0.0001166 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_quantile | 0.95 | 0.9271 | 0.003086 | 0.0002327 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_quantile | matched | 0.9711 | 0.004272 | 0.0001737 | n/a | 0.0001289 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| v_lower | 60 | 60 | gbm_conformal | 0.98 | 0.9649 | 0.0044 | 0.0001525 | 0.001143 | 0.004415 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_conformal | 0.95 | 0.9179 | 0.002883 | 0.0002905 | 0.001143 | 0.00281 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_conformal | matched | 0.943 | 0.003499 | 0.000223 | 0.001143 | 0.003471 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| v_lower | 60 | 60 | pwcf_conformal | 0.98 | 0.9853 | 0.005258 | 0.00012 | 0.001957 | 0.0007044 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | pwcf_conformal | 0.95 | 0.9526 | 0.0041 | 0.0002506 | 0.001957 | -0.000486 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | pwcf_conformal | matched | 0.971 | 0.004568 | 0.0001831 | 0.001957 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9764 | 0.004586 | 0.0001221 | 0.001832 | 0.00109 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9435 | 0.003652 | 0.0002463 | 0.001832 | 0.00012 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_conformal | matched | 0.959 | 0.003966 | 0.0001834 | 0.001832 | 0.00045 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| v_lower | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.968 | 0.004436 | 0.0001375 | 0.001746 | 0.00149 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9299 | 0.00337 | 0.0002667 | 0.001746 | 0.00037 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9505 | 0.003802 | 0.000202 | 0.001746 | 0.00083 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| v_lower | 1440 | 60 | persistence | point | - | - | - | - | - | 0.001859 | 0.002884 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 0.00189 | 0.003015 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 60 | pwcf | matched | 0.9664 | 0.004517 | 0.0001966 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d | matched | 0.9342 | 0.003529 | 0.0001973 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.9007 | 0.003013 | 0.0002375 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 1440 | 60 | gbm_quantile | 0.98 | 0.9613 | 0.004025 | 0.0001219 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_quantile | 0.95 | 0.915 | 0.003046 | 0.0002499 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_quantile | matched | 0.9676 | 0.004192 | 0.0001827 | n/a | 0.0001731 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| v_lower | 1440 | 60 | gbm_conformal | 0.98 | 0.9695 | 0.005002 | 0.0001671 | 0.001237 | 0.005196 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_conformal | 0.95 | 0.915 | 0.003116 | 0.0003203 | 0.001237 | 0.003205 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_conformal | matched | 0.941 | 0.003741 | 0.0002525 | 0.001237 | 0.003879 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_lower | 1440 | 60 | pwcf_conformal | 0.98 | 0.9815 | 0.005176 | 0.0001247 | 0.001942 | 0.0006755 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | pwcf_conformal | 0.95 | 0.9533 | 0.004137 | 0.0002585 | 0.001942 | -0.0003966 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | pwcf_conformal | matched | 0.9664 | 0.004515 | 0.0001966 | 0.001942 | -2.741e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 46 of 48 |
| v_lower | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9766 | 0.004614 | 0.0001222 | 0.001834 | 0.00113 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9439 | 0.00367 | 0.0002466 | 0.001834 | 0.00015 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9583 | 0.003946 | 0.0001897 | 0.001834 | 0.00044 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9682 | 0.004456 | 0.0001374 | 0.001744 | 0.00153 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9308 | 0.00338 | 0.0002667 | 0.001744 | 0.0004 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.949 | 0.003765 | 0.0002083 | 0.001744 | 0.00081 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_upper | 15 | 15 | persistence | point | - | - | - | - | - | 0.0008614 | 0.00136 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.001349 | 0.00212 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 15 | 15 | pwcf | matched | 0.9951 | 0.002782 | 7.479e-06 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d | matched | 0.9857 | 0.002464 | 8.435e-06 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 15 | 15 | slot_extreme_28d_daytype | matched | 0.9853 | 0.002639 | 9.234e-06 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 48 |
| v_upper | 15 | 15 | gbm_quantile | 0.98 | 0.9793 | 0.001781 | 4.091e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_quantile | 0.95 | 0.9453 | 0.001407 | 8.558e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_quantile | matched | 0.9977 | 0.002357 | 5.369e-06 | n/a | 0.0005804 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 39 of 48 |
| v_upper | 15 | 15 | gbm_conformal | 0.98 | 0.9472 | 0.001505 | 6.941e-05 | 0.0005792 | 0.001432 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_conformal | 0.95 | 0.897 | 0.001098 | 0.0001243 | 0.0005792 | 0.0009913 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_conformal | matched | 0.9922 | 0.002935 | 1.272e-05 | 0.0005792 | 0.002894 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 15 | 15 | pwcf_conformal | 0.98 | 0.9811 | 0.00222 | 5.26e-05 | 0.001064 | -0.0005685 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | pwcf_conformal | 0.95 | 0.9654 | 0.001997 | 0.0001134 | 0.001064 | -0.0007972 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | pwcf_conformal | matched | 0.995 | 0.002778 | 7.492e-06 | 0.001064 | -4.063e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 33 of 48 |
| v_upper | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.989 | 0.002514 | 5.352e-05 | 0.001272 | 5e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9766 | 0.002376 | 0.0001242 | 0.001272 | -9e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9974 | 0.002901 | 6.462e-06 | 0.001272 | 0.00044 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 10 of 48 |
| v_upper | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9839 | 0.002619 | 5.705e-05 | 0.001404 | -2e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9732 | 0.002502 | 0.000132 | 0.001404 | -0.00014 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9943 | 0.002887 | 7.346e-06 | 0.001404 | 0.00025 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | persistence | point | - | - | - | - | - | 0.001639 | 0.002594 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.00135 | 0.00212 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 15 | pwcf | matched | 0.9898 | 0.002845 | 1.959e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d | matched | 0.9857 | 0.002465 | 1.659e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 12 of 48 |
| v_upper | 60 | 15 | slot_extreme_28d_daytype | matched | 0.9853 | 0.00264 | 1.796e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 12 of 48 |
| v_upper | 60 | 15 | gbm_quantile | 0.98 | 0.9778 | 0.002189 | 4.922e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_quantile | 0.95 | 0.9457 | 0.001842 | 0.0001074 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_quantile | matched | 0.9957 | 0.00255 | 1.495e-05 | n/a | 0.0003651 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 37 of 48 |
| v_upper | 60 | 15 | gbm_conformal | 0.98 | 0.944 | 0.002087 | 0.0001005 | 0.0008257 | 0.001978 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_conformal | 0.95 | 0.8909 | 0.001512 | 0.0001795 | 0.0008257 | 0.001354 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_conformal | matched | 0.9806 | 0.003179 | 3.728e-05 | 0.0008257 | 0.003109 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | pwcf_conformal | 0.98 | 0.9768 | 0.002461 | 6.028e-05 | 0.001159 | -0.0003907 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | pwcf_conformal | 0.95 | 0.9596 | 0.002184 | 0.0001283 | 0.001159 | -0.0006763 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | pwcf_conformal | matched | 0.9898 | 0.002845 | 1.959e-05 | 0.001159 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.989 | 0.002515 | 5.354e-05 | 0.001272 | 5e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9766 | 0.002377 | 0.0001242 | 0.001272 | -9e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9953 | 0.002713 | 1.577e-05 | 0.001272 | 0.00025 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 30 of 48 |
| v_upper | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9839 | 0.002621 | 5.707e-05 | 0.001404 | -2e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9731 | 0.002503 | 0.0001321 | 0.001404 | -0.00014 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.992 | 0.002789 | 1.707e-05 | 0.001404 | 0.00015 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_upper | 1440 | 15 | persistence | point | - | - | - | - | - | 0.001352 | 0.002075 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.00135 | 0.002123 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 15 | pwcf | matched | 0.9842 | 0.002809 | 5.709e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d | matched | 0.9856 | 0.002479 | 4.767e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 30 of 48 |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.9871 | 0.002663 | 5.091e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 21 of 48 |
| v_upper | 1440 | 15 | gbm_quantile | 0.98 | 0.9808 | 0.002469 | 5.309e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_quantile | 0.95 | 0.9455 | 0.002059 | 0.0001167 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_quantile | matched | 0.9863 | 0.00252 | 4.735e-05 | n/a | 5.122e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 27 of 48 |
| v_upper | 1440 | 15 | gbm_conformal | 0.98 | 0.957 | 0.002469 | 9.521e-05 | 0.0008758 | 0.002286 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_conformal | 0.95 | 0.9063 | 0.001757 | 0.000179 | 0.0008758 | 0.001526 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_conformal | matched | 0.9609 | 0.002558 | 8.732e-05 | 0.0008758 | 0.00238 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_upper | 1440 | 15 | pwcf_conformal | 0.98 | 0.9821 | 0.002754 | 6.351e-05 | 0.001146 | -5.615e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | pwcf_conformal | 0.95 | 0.9598 | 0.002359 | 0.0001371 | 0.001146 | -0.0004631 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | pwcf_conformal | matched | 0.9842 | 0.002809 | 5.709e-05 | 0.001146 | -1.124e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 45 of 48 |
| v_upper | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9885 | 0.002528 | 5.385e-05 | 0.001274 | 5e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9759 | 0.002381 | 0.0001247 | 0.001274 | -0.0001 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.9897 | 0.002548 | 4.804e-05 | 0.001274 | 7e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 46 of 48 |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9847 | 0.002633 | 5.7e-05 | 0.001406 | -3e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9745 | 0.002516 | 0.0001322 | 0.001406 | -0.00015 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9857 | 0.002643 | 5.083e-05 | 0.001406 | -2e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 18 of 48 |
| v_upper | 60 | 60 | persistence | point | - | - | - | - | - | 0.001071 | 0.001867 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 60 | seasonal_week | point | - | - | - | - | - | 0.0009208 | 0.001484 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 60 | pwcf | matched | 0.9867 | 0.002127 | 1.688e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d | matched | 0.9893 | 0.001901 | 1.281e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 17 of 48 |
| v_upper | 60 | 60 | slot_extreme_28d_daytype | matched | 0.9876 | 0.002041 | 1.503e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 48 |
| v_upper | 60 | 60 | gbm_quantile | 0.98 | 0.973 | 0.001544 | 3.645e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_quantile | 0.95 | 0.9406 | 0.001272 | 7.705e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_quantile | matched | 0.9939 | 0.001841 | 1.215e-05 | n/a | 0.0003014 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 33 of 48 |
| v_upper | 60 | 60 | gbm_conformal | 0.98 | 0.9451 | 0.001421 | 7.348e-05 | 0.0005683 | 0.00133 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_conformal | 0.95 | 0.8952 | 0.001044 | 0.0001254 | 0.0005683 | 0.0009218 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_conformal | matched | 0.9803 | 0.002154 | 3.232e-05 | 0.0005683 | 0.002089 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_upper | 60 | 60 | pwcf_conformal | 0.98 | 0.9703 | 0.001821 | 4.754e-05 | 0.0008468 | -0.0003118 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | pwcf_conformal | 0.95 | 0.9498 | 0.001624 | 9.958e-05 | 0.0008468 | -0.000517 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | pwcf_conformal | matched | 0.9866 | 0.002126 | 1.689e-05 | 0.0008468 | -7.47e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 43 of 48 |
| v_upper | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9929 | 0.001951 | 4.065e-05 | 0.0009814 | 5e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9784 | 0.001823 | 9.438e-05 | 0.0009814 | -8e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_conformal | matched | 0.9966 | 0.0021 | 1.28e-05 | 0.0009814 | 0.0002 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 35 of 48 |
| v_upper | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9872 | 0.002031 | 4.422e-05 | 0.001068 | -1e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9784 | 0.001933 | 0.0001018 | 0.001068 | -0.00011 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9917 | 0.00216 | 1.447e-05 | 0.001068 | 0.00012 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 1440 | 60 | persistence | point | - | - | - | - | - | 0.0009338 | 0.001453 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 0.0009169 | 0.001477 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 60 | pwcf | matched | 0.9784 | 0.002149 | 5.059e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d | matched | 0.9891 | 0.001911 | 3.981e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 45 of 48 |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.9887 | 0.002059 | 4.391e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 31 of 48 |
| v_upper | 1440 | 60 | gbm_quantile | 0.98 | 0.9766 | 0.001927 | 4.32e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_quantile | 0.95 | 0.9374 | 0.001512 | 9.157e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_quantile | matched | 0.9813 | 0.001964 | 4.265e-05 | n/a | 3.746e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 20 of 48 |
| v_upper | 1440 | 60 | gbm_conformal | 0.98 | 0.9707 | 0.001987 | 6.726e-05 | 0.0006048 | 0.001843 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_conformal | 0.95 | 0.9185 | 0.001292 | 0.0001267 | 0.0006048 | 0.001111 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_conformal | matched | 0.9712 | 0.002002 | 6.659e-05 | 0.0006048 | 0.001859 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| v_upper | 1440 | 60 | pwcf_conformal | 0.98 | 0.9782 | 0.002143 | 5.117e-05 | 0.0008745 | -5.497e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | pwcf_conformal | 0.95 | 0.9553 | 0.001806 | 0.000109 | 0.0008745 | -0.0003538 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | pwcf_conformal | matched | 0.9783 | 0.002146 | 5.06e-05 | 0.0008745 | -2.53e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 40 of 48 |
| v_upper | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9923 | 0.001951 | 4.074e-05 | 0.0009833 | 4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9764 | 0.001823 | 9.465e-05 | 0.0009833 | -9e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9927 | 0.001951 | 4.022e-05 | 0.0009833 | 4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9873 | 0.002029 | 4.422e-05 | 0.00107 | -3e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9789 | 0.001941 | 0.000102 | 0.00107 | -0.00012 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9873 | 0.002029 | 4.368e-05 | 0.00107 | -3e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 33 of 48 |

## Window summer

Point baselines show MAE and RMSE; bounds show success, margin, pinball and CRPS (CRPS only for offset models). Feeder wins: series where the matched bound has success at least and margin below pwcf's.

| target | horizon min | interval min | model | level | success | margin | pinball | CRPS | offset | MAE | RMSE | events | recall | precision | early | late | missed | onset unknown | median lead min | false alarms per 30 d | feeder wins |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| line_loading | 15 | 15 | persistence | point | - | - | - | - | - | 0.3506 | 0.7349 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.9019 | 1.797 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 15 | 15 | pwcf | matched | 0.9936 | 2.719 | 0.02593 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d | matched | 0.9708 | 2.358 | 0.03478 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 15 | 15 | slot_extreme_28d_daytype | matched | 0.9766 | 2.373 | 0.0309 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 15 | 15 | gbm_quantile | 0.98 | 0.9845 | 1.423 | 0.03693 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_quantile | 0.95 | 0.9613 | 0.9318 | 0.06441 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_quantile | matched | 0.9937 | 1.733 | 0.01785 | n/a | 0.3125 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| line_loading | 15 | 15 | gbm_conformal | 0.98 | 0.9829 | 1.659 | 0.05102 | 0.2847 | 1.627 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_conformal | 0.95 | 0.9579 | 1.027 | 0.08549 | 0.2847 | 0.9776 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | gbm_conformal | matched | 0.9941 | 2.582 | 0.02671 | 0.2847 | 2.56 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 6 of 48 |
| line_loading | 15 | 15 | pwcf_conformal | 0.98 | 0.9788 | 2.37 | 0.0581 | 1.188 | -0.3536 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | pwcf_conformal | 0.95 | 0.9352 | 2.205 | 0.1271 | 1.188 | -0.5249 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | pwcf_conformal | matched | 0.9936 | 2.719 | 0.02593 | 1.188 | -0.0003496 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| line_loading | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9804 | 2.463 | 0.06479 | 1.434 | 0.107 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9418 | 2.323 | 0.1351 | 1.434 | -0.037 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9939 | 3.18 | 0.03036 | 1.434 | 0.832 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| line_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9796 | 2.398 | 0.06149 | 1.449 | 0.025 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9389 | 2.331 | 0.1319 | 1.449 | -0.044 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9931 | 2.896 | 0.02829 | 1.449 | 0.529 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| line_loading | 60 | 15 | persistence | point | - | - | - | - | - | 0.7128 | 1.393 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.9026 | 1.798 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 15 | pwcf | matched | 0.985 | 2.73 | 0.05298 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d | matched | 0.9707 | 2.359 | 0.0509 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| line_loading | 60 | 15 | slot_extreme_28d_daytype | matched | 0.9766 | 2.375 | 0.04716 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 48 |
| line_loading | 60 | 15 | gbm_quantile | 0.98 | 0.9851 | 2.502 | 0.06275 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_quantile | 0.95 | 0.9636 | 1.738 | 0.1146 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_quantile | matched | 0.9893 | 2.642 | 0.04773 | n/a | 0.1417 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| line_loading | 60 | 15 | gbm_conformal | 0.98 | 0.984 | 2.937 | 0.08929 | 0.4933 | 2.866 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_conformal | 0.95 | 0.957 | 1.783 | 0.1487 | 0.4933 | 1.681 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | gbm_conformal | matched | 0.9889 | 3.435 | 0.0718 | 0.4933 | 3.371 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| line_loading | 60 | 15 | pwcf_conformal | 0.98 | 0.9777 | 2.556 | 0.06925 | 1.242 | -0.1774 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | pwcf_conformal | 0.95 | 0.9396 | 2.283 | 0.1416 | 1.242 | -0.4609 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | pwcf_conformal | matched | 0.985 | 2.73 | 0.05298 | 1.242 | -0.0002099 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| line_loading | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9804 | 2.465 | 0.06483 | 1.435 | 0.108 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9418 | 2.324 | 0.1351 | 1.435 | -0.037 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9868 | 2.649 | 0.04949 | 1.435 | 0.295 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 12 of 48 |
| line_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9796 | 2.4 | 0.06152 | 1.449 | 0.026 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.939 | 2.332 | 0.1319 | 1.449 | -0.044 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9857 | 2.513 | 0.0466 | 1.449 | 0.141 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 13 of 48 |
| line_loading | 1440 | 15 | persistence | point | - | - | - | - | - | 0.8747 | 1.732 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.9027 | 1.803 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 15 | pwcf | matched | 0.9765 | 2.748 | 0.1054 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d | matched | 0.9702 | 2.353 | 0.08831 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 13 of 48 |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.9762 | 2.365 | 0.08467 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 15 of 48 |
| line_loading | 1440 | 15 | gbm_quantile | 0.98 | 0.986 | 2.98 | 0.07129 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_quantile | 0.95 | 0.9637 | 2.063 | 0.1324 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_quantile | matched | 0.9822 | 2.894 | 0.09897 | n/a | -0.0872 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| line_loading | 1440 | 15 | gbm_conformal | 0.98 | 0.9854 | 3.848 | 0.1079 | 0.6298 | 3.717 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_conformal | 0.95 | 0.9563 | 2.279 | 0.1843 | 0.6298 | 2.106 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | gbm_conformal | matched | 0.9761 | 3.113 | 0.137 | 0.6298 | 2.967 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| line_loading | 1440 | 15 | pwcf_conformal | 0.98 | 0.9852 | 3.066 | 0.07937 | 1.304 | 0.3236 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | pwcf_conformal | 0.95 | 0.9539 | 2.432 | 0.1549 | 1.304 | -0.327 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | pwcf_conformal | matched | 0.9765 | 2.748 | 0.1054 | 1.304 | -0.0004561 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 42 of 48 |
| line_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9797 | 2.454 | 0.06516 | 1.434 | 0.104 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9411 | 2.318 | 0.1353 | 1.434 | -0.037 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.9683 | 2.349 | 0.08831 | 1.434 | -0.004 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9792 | 2.391 | 0.06173 | 1.446 | 0.026 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.938 | 2.323 | 0.1319 | 1.446 | -0.044 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9675 | 2.349 | 0.08465 | 1.446 | -0.017 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 11 of 48 |
| line_loading | 60 | 60 | persistence | point | - | - | - | - | - | 0.7765 | 1.603 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 60 | seasonal_week | point | - | - | - | - | - | 1.068 | 2.169 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 60 | 60 | pwcf | matched | 0.9753 | 3.242 | 0.09369 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d | matched | 0.9709 | 2.803 | 0.08328 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 13 of 48 |
| line_loading | 60 | 60 | slot_extreme_28d_daytype | matched | 0.978 | 2.802 | 0.07883 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 18 of 48 |
| line_loading | 60 | 60 | gbm_quantile | 0.98 | 0.9833 | 2.705 | 0.06929 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_quantile | 0.95 | 0.9581 | 1.872 | 0.1246 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_quantile | matched | 0.9826 | 2.697 | 0.07488 | n/a | -0.00869 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 26 of 48 |
| line_loading | 60 | 60 | gbm_conformal | 0.98 | 0.9838 | 2.992 | 0.09543 | 0.5746 | 2.873 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_conformal | 0.95 | 0.9568 | 1.91 | 0.1589 | 0.5746 | 1.76 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | gbm_conformal | matched | 0.982 | 2.859 | 0.1009 | 0.5746 | 2.737 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 9 of 48 |
| line_loading | 60 | 60 | pwcf_conformal | 0.98 | 0.9781 | 3.314 | 0.08672 | 1.601 | 0.0741 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | pwcf_conformal | 0.95 | 0.9427 | 2.832 | 0.1781 | 1.601 | -0.4251 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | pwcf_conformal | matched | 0.9753 | 3.24 | 0.09369 | 1.601 | -0.001842 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| line_loading | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.978 | 2.89 | 0.07701 | 1.738 | 0.089 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9365 | 2.758 | 0.1607 | 1.738 | -0.047 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_conformal | matched | 0.9742 | 2.836 | 0.08311 | 1.738 | 0.034 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 16 of 48 |
| line_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9792 | 2.811 | 0.07298 | 1.728 | 0.01 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9394 | 2.752 | 0.156 | 1.728 | -0.052 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9766 | 2.8 | 0.07883 | 1.728 | -0.002 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 15 of 48 |
| line_loading | 1440 | 60 | persistence | point | - | - | - | - | - | 1.038 | 2.095 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 1.071 | 2.18 | - | - | - | - | - | - | - | - | - | - |
| line_loading | 1440 | 60 | pwcf | matched | 0.9699 | 3.256 | 0.146 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d | matched | 0.9703 | 2.797 | 0.1213 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 19 of 48 |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.9774 | 2.794 | 0.1167 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 27 of 48 |
| line_loading | 1440 | 60 | gbm_quantile | 0.98 | 0.9849 | 3.532 | 0.08576 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_quantile | 0.95 | 0.9626 | 2.5 | 0.1609 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_quantile | matched | 0.9771 | 3.388 | 0.1381 | n/a | -0.1461 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 14 of 48 |
| line_loading | 1440 | 60 | gbm_conformal | 0.98 | 0.9855 | 4.349 | 0.1293 | 0.7609 | 4.158 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_conformal | 0.95 | 0.9558 | 2.6 | 0.2167 | 0.7609 | 2.361 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | gbm_conformal | matched | 0.9704 | 3.242 | 0.1797 | 0.7609 | 3.028 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| line_loading | 1440 | 60 | pwcf_conformal | 0.98 | 0.9868 | 3.868 | 0.09552 | 1.652 | 0.6248 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | pwcf_conformal | 0.95 | 0.9534 | 3.007 | 0.1892 | 1.652 | -0.2587 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | pwcf_conformal | matched | 0.9698 | 3.255 | 0.146 | 1.652 | -0.001116 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 46 of 48 |
| line_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9775 | 2.886 | 0.07748 | 1.739 | 0.091 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9353 | 2.752 | 0.1611 | 1.739 | -0.048 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9519 | 2.772 | 0.1214 | 1.739 | -0.026 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 12 of 48 |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9787 | 2.804 | 0.07335 | 1.726 | 0.011 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9382 | 2.744 | 0.1561 | 1.726 | -0.052 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| line_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9556 | 2.762 | 0.1166 | 1.726 | -0.033 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 19 of 48 |
| trafo_loading | 15 | 15 | persistence | point | - | - | - | - | - | 1.05 | 1.65 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 15 | 15 | seasonal_week | point | - | - | - | - | - | 2.51 | 3.966 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 15 | 15 | pwcf | matched | 0.9954 | 7.357 | 0.05758 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d | matched | 0.9733 | 6.395 | 0.0891 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype | matched | 0.979 | 6.503 | 0.07053 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 15 | 15 | gbm_quantile | 0.98 | 0.9708 | 3.383 | 0.09207 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_quantile | 0.95 | 0.945 | 2.437 | 0.1712 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_quantile | matched | 0.9958 | 4.941 | 0.03737 | n/a | 1.574 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 6 |
| trafo_loading | 15 | 15 | gbm_conformal | 0.98 | 0.9829 | 4.02 | 0.1108 | 0.7922 | 3.935 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_conformal | 0.95 | 0.9562 | 2.832 | 0.2042 | 0.7922 | 2.712 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | gbm_conformal | matched | 0.9947 | 6.144 | 0.047 | 0.7922 | 6.081 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 6 |
| trafo_loading | 15 | 15 | pwcf_conformal | 0.98 | 0.9819 | 5.396 | 0.1404 | 1.769 | -1.981 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | pwcf_conformal | 0.95 | 0.952 | 4.134 | 0.2765 | 1.769 | -3.283 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | pwcf_conformal | matched | 0.9954 | 7.353 | 0.05758 | 1.769 | -0.00421 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 6 of 6 |
| trafo_loading | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9824 | 6.992 | 0.1772 | 2.86 | 0.61 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9607 | 5.985 | 0.361 | 2.86 | -0.423 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9936 | 8.816 | 0.06971 | 2.86 | 2.455 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9776 | 6.455 | 0.1616 | 2.98 | -0.049 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9428 | 5.945 | 0.3468 | 2.98 | -0.578 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.995 | 8.311 | 0.06157 | 2.98 | 1.828 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | persistence | point | - | - | - | - | - | 2.046 | 3.122 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 15 | seasonal_week | point | - | - | - | - | - | 2.512 | 3.968 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 15 | pwcf | matched | 0.9887 | 7.375 | 0.1076 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d | matched | 0.9733 | 6.398 | 0.1212 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype | matched | 0.979 | 6.506 | 0.1033 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | gbm_quantile | 0.98 | 0.979 | 5.496 | 0.1549 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_quantile | 0.95 | 0.9517 | 4.09 | 0.2898 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_quantile | matched | 0.9901 | 6.807 | 0.1013 | n/a | 1.33 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 6 |
| trafo_loading | 60 | 15 | gbm_conformal | 0.98 | 0.9834 | 7.104 | 0.1906 | 1.295 | 6.873 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_conformal | 0.95 | 0.9559 | 4.64 | 0.3453 | 1.295 | 4.339 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | gbm_conformal | matched | 0.992 | 8.769 | 0.1258 | 1.295 | 8.558 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | pwcf_conformal | 0.98 | 0.9774 | 6.276 | 0.1694 | 1.987 | -1.116 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | pwcf_conformal | 0.95 | 0.9505 | 4.885 | 0.3337 | 1.987 | -2.557 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | pwcf_conformal | matched | 0.9887 | 7.37 | 0.1076 | 1.987 | -0.004676 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 6 |
| trafo_loading | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9824 | 6.994 | 0.1773 | 2.861 | 0.61 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9607 | 5.988 | 0.3612 | 2.861 | -0.423 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9893 | 7.895 | 0.1121 | 2.861 | 1.523 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9777 | 6.463 | 0.1617 | 2.981 | -0.044 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9429 | 5.949 | 0.347 | 2.981 | -0.577 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9886 | 7.215 | 0.09973 | 2.981 | 0.72 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 6 |
| trafo_loading | 1440 | 15 | persistence | point | - | - | - | - | - | 2.452 | 3.814 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 2.502 | 3.962 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 15 | pwcf | matched | 0.9788 | 7.411 | 0.2283 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d | matched | 0.9726 | 6.374 | 0.2089 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.9784 | 6.473 | 0.1919 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 6 |
| trafo_loading | 1440 | 15 | gbm_quantile | 0.98 | 0.9711 | 6.514 | 0.1781 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_quantile | 0.95 | 0.9416 | 4.627 | 0.3392 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_quantile | matched | 0.9768 | 6.787 | 0.2078 | n/a | 0.2804 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 6 |
| trafo_loading | 1440 | 15 | gbm_conformal | 0.98 | 0.9825 | 8.626 | 0.2231 | 1.58 | 8.302 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_conformal | 0.95 | 0.9556 | 5.632 | 0.414 | 1.58 | 5.22 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | gbm_conformal | matched | 0.9788 | 7.928 | 0.2592 | 1.58 | 7.59 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 15 | pwcf_conformal | 0.98 | 0.9822 | 7.882 | 0.1942 | 2.187 | 0.4804 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | pwcf_conformal | 0.95 | 0.9542 | 5.862 | 0.3855 | 2.187 | -1.599 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | pwcf_conformal | matched | 0.9787 | 7.409 | 0.2283 | 2.187 | -0.001905 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 6 |
| trafo_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9821 | 6.985 | 0.1781 | 2.856 | 0.625 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9603 | 5.969 | 0.3619 | 2.856 | -0.418 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.9781 | 6.665 | 0.2088 | 2.856 | 0.299 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 6 |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9774 | 6.432 | 0.162 | 2.978 | -0.042 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9429 | 5.912 | 0.3464 | 2.978 | -0.581 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9725 | 6.273 | 0.1919 | 2.978 | -0.205 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 60 | 60 | persistence | point | - | - | - | - | - | 2.163 | 3.379 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 60 | seasonal_week | point | - | - | - | - | - | 2.86 | 4.467 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 60 | 60 | pwcf | matched | 0.9814 | 8.365 | 0.2222 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d | matched | 0.972 | 7.327 | 0.2268 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 6 |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype | matched | 0.9841 | 7.382 | 0.2012 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 6 |
| trafo_loading | 60 | 60 | gbm_quantile | 0.98 | 0.9729 | 5.934 | 0.1691 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_quantile | 0.95 | 0.9403 | 4.256 | 0.3135 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_quantile | matched | 0.974 | 6.01 | 0.1831 | n/a | 0.07829 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 6 |
| trafo_loading | 60 | 60 | gbm_conformal | 0.98 | 0.9823 | 6.887 | 0.1923 | 1.48 | 6.521 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_conformal | 0.95 | 0.9538 | 4.796 | 0.3523 | 1.48 | 4.367 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | gbm_conformal | matched | 0.9798 | 6.552 | 0.2077 | 1.48 | 6.181 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 6 |
| trafo_loading | 60 | 60 | pwcf_conformal | 0.98 | 0.9832 | 8.52 | 0.2023 | 2.568 | 0.1583 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | pwcf_conformal | 0.95 | 0.9529 | 6.545 | 0.4168 | 2.568 | -1.878 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | pwcf_conformal | matched | 0.9812 | 8.353 | 0.2221 | 2.568 | -0.01174 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 6 |
| trafo_loading | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9787 | 7.665 | 0.2078 | 3.358 | 0.347 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9522 | 6.772 | 0.419 | 3.358 | -0.575 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_conformal | matched | 0.9767 | 7.509 | 0.2263 | 3.358 | 0.187 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 6 |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.976 | 7.153 | 0.1833 | 3.438 | -0.234 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9251 | 6.634 | 0.3932 | 3.438 | -0.777 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9722 | 7.047 | 0.2009 | 3.438 | -0.343 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 60 | persistence | point | - | - | - | - | - | 2.751 | 4.245 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 2.857 | 4.467 | - | - | - | - | - | - | - | - | - | - |
| trafo_loading | 1440 | 60 | pwcf | matched | 0.9759 | 8.4 | 0.2891 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d | matched | 0.9711 | 7.302 | 0.2702 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 6 |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.9836 | 7.35 | 0.2441 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 6 |
| trafo_loading | 1440 | 60 | gbm_quantile | 0.98 | 0.966 | 7.095 | 0.2195 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_quantile | 0.95 | 0.9315 | 5.325 | 0.4077 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_quantile | matched | 0.9671 | 7.251 | 0.2765 | n/a | 0.1614 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 60 | gbm_conformal | 0.98 | 0.9812 | 9.466 | 0.2511 | 1.823 | 8.882 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_conformal | 0.95 | 0.9576 | 6.424 | 0.4632 | 1.823 | 5.754 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | gbm_conformal | matched | 0.9766 | 8.368 | 0.3202 | 1.823 | 7.76 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| trafo_loading | 1440 | 60 | pwcf_conformal | 0.98 | 0.9836 | 9.176 | 0.2204 | 2.689 | 0.7915 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | pwcf_conformal | 0.95 | 0.9528 | 7.153 | 0.4514 | 2.689 | -1.293 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | pwcf_conformal | matched | 0.9759 | 8.397 | 0.2891 | 2.689 | -0.003208 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 6 of 6 |
| trafo_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.978 | 7.663 | 0.209 | 3.353 | 0.37 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9512 | 6.756 | 0.4202 | 3.353 | -0.567 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9708 | 7.285 | 0.2703 | 3.353 | -0.017 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 6 |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9764 | 7.137 | 0.1839 | 3.435 | -0.217 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9243 | 6.592 | 0.3931 | 3.435 | -0.787 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| trafo_loading | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9616 | 6.887 | 0.2426 | 3.435 | -0.475 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 6 |
| v_lower | 15 | 15 | persistence | point | - | - | - | - | - | 0.0004654 | 0.0007549 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.0008979 | 0.001476 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 15 | 15 | pwcf | matched | 0.9941 | 0.003034 | 3.539e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d | matched | 0.9767 | 0.002738 | 4.182e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | slot_extreme_28d_daytype | matched | 0.9799 | 0.002804 | 3.895e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | gbm_quantile | 0.98 | 0.9825 | 0.001653 | 4.358e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_quantile | 0.95 | 0.9567 | 0.001126 | 7.83e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_quantile | matched | 0.9942 | 0.00221 | 2.508e-05 | n/a | 0.0005628 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 22 of 48 |
| v_lower | 15 | 15 | gbm_conformal | 0.98 | 0.9854 | 0.0019 | 5.286e-05 | 0.0003402 | 0.001857 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_conformal | 0.95 | 0.9596 | 0.001155 | 8.998e-05 | 0.0003402 | 0.001093 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | gbm_conformal | matched | 0.9937 | 0.002733 | 3.161e-05 | 0.0003402 | 0.002699 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 8 of 48 |
| v_lower | 15 | 15 | pwcf_conformal | 0.98 | 0.9842 | 0.002485 | 6.286e-05 | 0.0009786 | -0.0005549 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | pwcf_conformal | 0.95 | 0.9511 | 0.00199 | 0.0001265 | 0.0009786 | -0.001065 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | pwcf_conformal | matched | 0.9941 | 0.003033 | 3.539e-05 | 0.0009786 | -1.635e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| v_lower | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.99 | 0.003102 | 7.326e-05 | 0.001364 | 0.00037 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9651 | 0.002612 | 0.0001505 | 0.001364 | -0.00013 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9954 | 0.003768 | 4.113e-05 | 0.001364 | 0.00104 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9883 | 0.002991 | 7.028e-05 | 0.0014 | 0.00019 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9572 | 0.00261 | 0.0001491 | 0.0014 | -0.0002 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9959 | 0.003617 | 3.905e-05 | 0.0014 | 0.00082 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | persistence | point | - | - | - | - | - | 0.0007463 | 0.001218 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.0008984 | 0.001476 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 15 | pwcf | matched | 0.9911 | 0.003042 | 5.324e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d | matched | 0.9767 | 0.002739 | 5.509e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | slot_extreme_28d_daytype | matched | 0.9799 | 0.002806 | 5.256e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | gbm_quantile | 0.98 | 0.9858 | 0.00246 | 6.443e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_quantile | 0.95 | 0.9562 | 0.00162 | 0.0001143 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_quantile | matched | 0.9921 | 0.002837 | 5.101e-05 | n/a | 0.0003808 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 8 of 48 |
| v_lower | 60 | 15 | gbm_conformal | 0.98 | 0.9878 | 0.002849 | 7.8e-05 | 0.0004767 | 0.002759 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_conformal | 0.95 | 0.9628 | 0.00171 | 0.0001302 | 0.0004767 | 0.001595 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | gbm_conformal | matched | 0.9921 | 0.003387 | 6.301e-05 | 0.0004767 | 0.003303 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 2 of 48 |
| v_lower | 60 | 15 | pwcf_conformal | 0.98 | 0.9857 | 0.002785 | 6.94e-05 | 0.001018 | -0.0002598 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | pwcf_conformal | 0.95 | 0.9552 | 0.002181 | 0.0001382 | 0.001018 | -0.0008811 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | pwcf_conformal | matched | 0.9911 | 0.003042 | 5.324e-05 | 0.001018 | -1.101e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 47 of 48 |
| v_lower | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9901 | 0.003113 | 7.339e-05 | 0.001364 | 0.00038 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.965 | 0.002613 | 0.0001505 | 0.001364 | -0.00013 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9937 | 0.003411 | 5.633e-05 | 0.001364 | 0.00068 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9883 | 0.002993 | 7.032e-05 | 0.001401 | 0.00019 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9576 | 0.002612 | 0.0001492 | 0.001401 | -0.0002 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9931 | 0.00326 | 5.356e-05 | 0.001401 | 0.00046 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_lower | 1440 | 15 | persistence | point | - | - | - | - | - | 0.0009411 | 0.001507 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.0008919 | 0.00147 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 15 | pwcf | matched | 0.9871 | 0.003062 | 9.605e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d | matched | 0.9765 | 0.002734 | 9.073e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.9799 | 0.0028 | 8.899e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_lower | 1440 | 15 | gbm_quantile | 0.98 | 0.9858 | 0.002751 | 6.917e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_quantile | 0.95 | 0.9559 | 0.001848 | 0.0001268 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_quantile | matched | 0.9834 | 0.002677 | 8.722e-05 | n/a | -7.517e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 5 of 48 |
| v_lower | 1440 | 15 | gbm_conformal | 0.98 | 0.9894 | 0.003457 | 8.718e-05 | 0.0005695 | 0.003327 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_conformal | 0.95 | 0.9693 | 0.002194 | 0.0001498 | 0.0005695 | 0.00204 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | gbm_conformal | matched | 0.985 | 0.003021 | 0.0001047 | 0.0005695 | 0.002885 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| v_lower | 1440 | 15 | pwcf_conformal | 0.98 | 0.991 | 0.003334 | 7.753e-05 | 0.00107 | 0.0002755 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | pwcf_conformal | 0.95 | 0.967 | 0.002507 | 0.0001502 | 0.00107 | -0.000567 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | pwcf_conformal | matched | 0.9871 | 0.003062 | 9.605e-05 | 0.00107 | -3.72e-08 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 47 of 48 |
| v_lower | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9899 | 0.003108 | 7.362e-05 | 0.001363 | 0.00038 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9647 | 0.002608 | 0.0001507 | 0.001363 | -0.00013 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.9844 | 0.002901 | 9.202e-05 | 0.001363 | 0.00017 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 10 of 48 |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9881 | 0.002987 | 7.051e-05 | 0.0014 | 0.00019 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9561 | 0.002597 | 0.0001492 | 0.0014 | -0.00021 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9807 | 0.00282 | 8.913e-05 | 0.0014 | 2e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_lower | 60 | 60 | persistence | point | - | - | - | - | - | 0.0008307 | 0.001424 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 60 | seasonal_week | point | - | - | - | - | - | 0.001064 | 0.00183 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 60 | 60 | pwcf | matched | 0.987 | 0.00369 | 8.886e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d | matched | 0.9757 | 0.003362 | 8.947e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 48 |
| v_lower | 60 | 60 | slot_extreme_28d_daytype | matched | 0.9788 | 0.003465 | 8.921e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_lower | 60 | 60 | gbm_quantile | 0.98 | 0.9841 | 0.002919 | 7.389e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_quantile | 0.95 | 0.9517 | 0.001999 | 0.0001332 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_quantile | matched | 0.9888 | 0.003129 | 7.599e-05 | n/a | 0.0002123 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 18 of 48 |
| v_lower | 60 | 60 | gbm_conformal | 0.98 | 0.9882 | 0.003415 | 9.074e-05 | 0.0005827 | 0.00331 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_conformal | 0.95 | 0.9611 | 0.002017 | 0.0001519 | 0.0005827 | 0.001881 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | gbm_conformal | matched | 0.9882 | 0.003395 | 9.14e-05 | 0.0005827 | 0.003289 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_lower | 60 | 60 | pwcf_conformal | 0.98 | 0.9871 | 0.003698 | 8.802e-05 | 0.001327 | 8.051e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | pwcf_conformal | 0.95 | 0.9613 | 0.002942 | 0.0001779 | 0.001327 | -0.0007664 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | pwcf_conformal | matched | 0.987 | 0.003689 | 8.885e-05 | 0.001327 | -8.929e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| v_lower | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9892 | 0.003786 | 9.048e-05 | 0.00169 | 0.00043 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9543 | 0.003179 | 0.0001857 | 0.00169 | -0.00019 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_conformal | matched | 0.989 | 0.003766 | 9.121e-05 | 0.00169 | 0.00041 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| v_lower | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9856 | 0.003622 | 8.872e-05 | 0.00172 | 0.00016 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9437 | 0.003215 | 0.000188 | 0.00172 | -0.00026 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9851 | 0.003613 | 8.955e-05 | 0.00172 | 0.00015 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 4 of 48 |
| v_lower | 1440 | 60 | persistence | point | - | - | - | - | - | 0.001091 | 0.001817 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 0.001057 | 0.00183 | - | - | - | - | - | - | - | - | - | - |
| v_lower | 1440 | 60 | pwcf | matched | 0.9848 | 0.003713 | 0.0001212 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d | matched | 0.9754 | 0.003357 | 0.0001161 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.9781 | 0.003463 | 0.0001167 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 11 of 48 |
| v_lower | 1440 | 60 | gbm_quantile | 0.98 | 0.9843 | 0.003409 | 8.995e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_quantile | 0.95 | 0.9582 | 0.00234 | 0.0001635 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_quantile | matched | 0.9837 | 0.003372 | 0.0001168 | n/a | -3.79e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 13 of 48 |
| v_lower | 1440 | 60 | gbm_conformal | 0.98 | 0.989 | 0.004265 | 0.0001115 | 0.0006815 | 0.004098 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_conformal | 0.95 | 0.9676 | 0.00263 | 0.0001871 | 0.0006815 | 0.002431 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | gbm_conformal | matched | 0.984 | 0.003595 | 0.0001356 | 0.0006815 | 0.003419 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_lower | 1440 | 60 | pwcf_conformal | 0.98 | 0.9889 | 0.003999 | 9.337e-05 | 0.001362 | 0.0002896 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | pwcf_conformal | 0.95 | 0.9672 | 0.003149 | 0.0001864 | 0.001362 | -0.0005771 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | pwcf_conformal | matched | 0.9848 | 0.003712 | 0.0001211 | 0.001362 | -8.185e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| v_lower | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9891 | 0.0038 | 9.101e-05 | 0.00169 | 0.00045 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.955 | 0.003183 | 0.0001862 | 0.00169 | -0.00018 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9801 | 0.003435 | 0.0001166 | 0.00169 | 8e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 13 of 48 |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9853 | 0.003629 | 8.923e-05 | 0.00172 | 0.00017 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9432 | 0.003212 | 0.0001886 | 0.00172 | -0.00026 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_lower | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9725 | 0.003394 | 0.0001165 | 0.00172 | -7e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_upper | 15 | 15 | persistence | point | - | - | - | - | - | 0.0004239 | 0.0006642 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 15 | 15 | seasonal_week | point | - | - | - | - | - | 0.0008753 | 0.001494 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 15 | 15 | pwcf | matched | 0.9985 | 0.001788 | 2.595e-06 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d | matched | 0.9383 | 0.001341 | 1.883e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 15 | 15 | slot_extreme_28d_daytype | matched | 0.9392 | 0.001161 | 1.202e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 15 | 15 | gbm_quantile | 0.98 | 0.972 | 0.0009145 | 2.274e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_quantile | 0.95 | 0.9407 | 0.0007471 | 4.674e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_quantile | matched | 0.999 | 0.00153 | 2.158e-06 | n/a | 0.0006196 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 29 of 48 |
| v_upper | 15 | 15 | gbm_conformal | 0.98 | 0.9825 | 0.001292 | 3.552e-05 | 0.0003149 | 0.001313 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_conformal | 0.95 | 0.9552 | 0.0008909 | 6.491e-05 | 0.0003149 | 0.0009003 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | gbm_conformal | matched | 0.9991 | 0.002928 | 3.86e-06 | 0.0003149 | 0.002959 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 15 | 15 | pwcf_conformal | 0.98 | 0.9769 | 0.001227 | 2.93e-05 | 0.0005415 | -0.0005657 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | pwcf_conformal | 0.95 | 0.9387 | 0.00103 | 6.375e-05 | 0.0005415 | -0.0007708 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | pwcf_conformal | matched | 0.9985 | 0.001788 | 2.595e-06 | 0.0005415 | -9.97e-08 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| v_upper | 15 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9535 | 0.001398 | 4.165e-05 | 0.0008097 | 6e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9119 | 0.001277 | 8.528e-05 | 0.0008097 | -7e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_conformal | matched | 0.9867 | 0.0017 | 7.814e-06 | 0.0008097 | 0.00037 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9664 | 0.001257 | 3.098e-05 | 0.0007189 | 0.0001 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9219 | 0.001124 | 6.902e-05 | 0.0007189 | -4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 15 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9963 | 0.001641 | 2.79e-06 | 0.0007189 | 0.00049 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 10 of 48 |
| v_upper | 60 | 15 | persistence | point | - | - | - | - | - | 0.0006897 | 0.001099 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 15 | seasonal_week | point | - | - | - | - | - | 0.0008758 | 0.001495 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 15 | pwcf | matched | 0.9924 | 0.001791 | 1.207e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d | matched | 0.9382 | 0.001342 | 2.368e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | slot_extreme_28d_daytype | matched | 0.9391 | 0.001162 | 1.624e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | gbm_quantile | 0.98 | 0.9586 | 0.001136 | 3.194e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_quantile | 0.95 | 0.9205 | 0.0009161 | 6.376e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_quantile | matched | 0.9947 | 0.00155 | 9.916e-06 | n/a | 0.000421 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 33 of 48 |
| v_upper | 60 | 15 | gbm_conformal | 0.98 | 0.9805 | 0.00174 | 4.987e-05 | 0.0004403 | 0.001803 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_conformal | 0.95 | 0.9527 | 0.001223 | 9.124e-05 | 0.0004403 | 0.00127 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | gbm_conformal | matched | 0.9956 | 0.00287 | 1.792e-05 | 0.0004403 | 0.002945 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | pwcf_conformal | 0.98 | 0.9709 | 0.001407 | 3.79e-05 | 0.0005965 | -0.00039 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | pwcf_conformal | 0.95 | 0.9313 | 0.00115 | 7.873e-05 | 0.0005965 | -0.0006598 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | pwcf_conformal | matched | 0.9924 | 0.001791 | 1.207e-05 | 0.0005965 | 0 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9535 | 0.001399 | 4.168e-05 | 0.0008103 | 6e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9118 | 0.001277 | 8.535e-05 | 0.0008103 | -7e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_conformal | matched | 0.9778 | 0.001573 | 1.564e-05 | 0.0008103 | 0.00024 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9664 | 0.001257 | 3.1e-05 | 0.0007193 | 0.0001 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9218 | 0.001125 | 6.906e-05 | 0.0007193 | -4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.991 | 0.001473 | 8.997e-06 | 0.0007193 | 0.00032 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 12 of 48 |
| v_upper | 1440 | 15 | persistence | point | - | - | - | - | - | 0.000884 | 0.001439 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 15 | seasonal_week | point | - | - | - | - | - | 0.0008711 | 0.001493 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 15 | pwcf | matched | 0.9576 | 0.001787 | 6.682e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d | matched | 0.9363 | 0.001339 | 4.926e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype | matched | 0.9373 | 0.001152 | 3.814e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 1440 | 15 | gbm_quantile | 0.98 | 0.9428 | 0.001349 | 4.248e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_quantile | 0.95 | 0.8994 | 0.00109 | 8.313e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_quantile | matched | 0.9808 | 0.001562 | 4.531e-05 | n/a | 0.00022 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 41 of 48 |
| v_upper | 1440 | 15 | gbm_conformal | 0.98 | 0.9844 | 0.00273 | 7.45e-05 | 0.00055 | 0.002816 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_conformal | 0.95 | 0.9547 | 0.001627 | 0.00013 | 0.00055 | 0.001681 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | gbm_conformal | matched | 0.9814 | 0.002516 | 8.327e-05 | 0.00055 | 0.002598 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 1 of 48 |
| v_upper | 1440 | 15 | pwcf_conformal | 0.98 | 0.9628 | 0.001862 | 5.863e-05 | 0.0007179 | 7.727e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | pwcf_conformal | 0.95 | 0.9276 | 0.001437 | 0.0001153 | 0.0007179 | -0.0003708 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | pwcf_conformal | matched | 0.9576 | 0.001787 | 6.683e-05 | 0.0007179 | -1.369e-07 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 45 of 48 |
| v_upper | 1440 | 15 | slot_extreme_28d_conformal | 0.98 | 0.9543 | 0.001405 | 4.178e-05 | 0.000812 | 7e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_conformal | 0.95 | 0.9094 | 0.001275 | 8.59e-05 | 0.000812 | -7e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_conformal | matched | 0.9475 | 0.001377 | 4.783e-05 | 0.000812 | 4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9654 | 0.001247 | 3.098e-05 | 0.0007152 | 0.0001 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9195 | 0.001115 | 6.897e-05 | 0.0007152 | -4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 15 | slot_extreme_28d_daytype_conformal | matched | 0.9614 | 0.001228 | 3.595e-05 | 0.0007152 | 8e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 34 of 48 |
| v_upper | 60 | 60 | persistence | point | - | - | - | - | - | 0.0004681 | 0.0007374 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 60 | seasonal_week | point | - | - | - | - | - | 0.000694 | 0.001257 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 60 | 60 | pwcf | matched | 0.9809 | 0.001548 | 1.823e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d | matched | 0.94 | 0.001144 | 2.326e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 60 | slot_extreme_28d_daytype | matched | 0.9386 | 0.0009714 | 1.597e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 0 of 48 |
| v_upper | 60 | 60 | gbm_quantile | 0.98 | 0.9509 | 0.0008574 | 2.797e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_quantile | 0.95 | 0.9127 | 0.000688 | 5.293e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_quantile | matched | 0.9934 | 0.001235 | 1.091e-05 | n/a | 0.0003861 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 44 of 48 |
| v_upper | 60 | 60 | gbm_conformal | 0.98 | 0.9857 | 0.001418 | 3.759e-05 | 0.0002982 | 0.001447 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_conformal | 0.95 | 0.9623 | 0.0009356 | 6.663e-05 | 0.0002982 | 0.0009532 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | gbm_conformal | matched | 0.9963 | 0.002265 | 1.769e-05 | 0.0002982 | 0.002301 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 6 of 48 |
| v_upper | 60 | 60 | pwcf_conformal | 0.98 | 0.9574 | 0.001263 | 4.161e-05 | 0.0005671 | -0.0002939 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | pwcf_conformal | 0.95 | 0.9128 | 0.00104 | 8.21e-05 | 0.0005671 | -0.0005318 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | pwcf_conformal | matched | 0.9809 | 0.001545 | 1.827e-05 | 0.0005671 | -2.613e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 48 of 48 |
| v_upper | 60 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9532 | 0.0012 | 3.637e-05 | 0.0007159 | 6e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9176 | 0.001097 | 7.334e-05 | 0.0007159 | -5e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_conformal | matched | 0.9686 | 0.001287 | 1.751e-05 | 0.0007159 | 0.00015 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 8 of 48 |
| v_upper | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.966 | 0.001048 | 2.662e-05 | 0.0006264 | 8e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9247 | 0.0009435 | 5.838e-05 | 0.0006264 | -3e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 60 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9827 | 0.001155 | 1.062e-05 | 0.0006264 | 0.00019 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 23 of 48 |
| v_upper | 1440 | 60 | persistence | point | - | - | - | - | - | 0.0007029 | 0.001207 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 60 | seasonal_week | point | - | - | - | - | - | 0.0006925 | 0.001259 | - | - | - | - | - | - | - | - | - | - |
| v_upper | 1440 | 60 | pwcf | matched | 0.9473 | 0.001541 | 7.483e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d | matched | 0.938 | 0.001139 | 4.859e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 9 of 48 |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype | matched | 0.9367 | 0.0009586 | 3.72e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 7 of 48 |
| v_upper | 1440 | 60 | gbm_quantile | 0.98 | 0.9336 | 0.001215 | 4.005e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_quantile | 0.95 | 0.8822 | 0.0009339 | 7.568e-05 | n/a | - | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_quantile | matched | 0.971 | 0.001368 | 4.786e-05 | n/a | 0.0001607 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 40 of 48 |
| v_upper | 1440 | 60 | gbm_conformal | 0.98 | 0.9859 | 0.002568 | 6.864e-05 | 0.0004518 | 0.002614 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_conformal | 0.95 | 0.9557 | 0.001403 | 0.000116 | 0.0004518 | 0.00142 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | gbm_conformal | matched | 0.9789 | 0.00212 | 8.562e-05 | 0.0004518 | 0.002159 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 3 of 48 |
| v_upper | 1440 | 60 | pwcf_conformal | 0.98 | 0.9624 | 0.001732 | 5.671e-05 | 0.0006535 | 0.0001991 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | pwcf_conformal | 0.95 | 0.9236 | 0.0013 | 0.0001105 | 0.0006535 | -0.0002584 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | pwcf_conformal | matched | 0.947 | 0.001539 | 7.489e-05 | 0.0006535 | -2.446e-06 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 40 of 48 |
| v_upper | 1440 | 60 | slot_extreme_28d_conformal | 0.98 | 0.9525 | 0.001196 | 3.667e-05 | 0.0007162 | 6e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_conformal | 0.95 | 0.9192 | 0.001102 | 7.336e-05 | 0.0007162 | -4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_conformal | matched | 0.9431 | 0.001158 | 4.795e-05 | 0.0007162 | 2e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 15 of 48 |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.98 | 0.9658 | 0.001035 | 2.654e-05 | 0.0006209 | 8e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype_conformal | 0.95 | 0.9234 | 0.00094 | 5.782e-05 | 0.0006209 | -2e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | - |
| v_upper | 1440 | 60 | slot_extreme_28d_daytype_conformal | matched | 0.9515 | 0.0009963 | 3.605e-05 | 0.0006209 | 4e-05 | - | - | 0 | n/a (0 events) | n/a (0 warnings) | 0 | 0 | 0 | 0 | n/a (0 early) | 0 | 32 of 48 |

## Generalisation

gbm_conformal trained and calibrated on the first dataset, scored on the second without refitting. Feeders are matched by index; unmatched feeders are dropped and counted.

| train | test | target | horizon min | interval min | window | level | success | margin | pwcf success | pwcf margin | feeders scored | dropped feeders | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 15 | 15 | winter | 0.98 | 0.9438 | 0.0008151 | 0.9982 | 0.001854 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 15 | 15 | winter | 0.95 | 0.9015 | 0.0006619 | 0.9982 | 0.001854 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 15 | 15 | winter | matched | 0.9979 | 0.001948 | 0.9982 | 0.001854 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 15 | 15 | winter | 0.98 | 0 | 0 | 0.9969 | 0.002158 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 15 | 15 | winter | 0.95 | 0 | 0 | 0.9969 | 0.002158 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 15 | 15 | winter | matched | 0 | 0 | 0.9969 | 0.002158 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 15 | 15 | winter | 0.98 | 0.0002801 | 2.617e-07 | 0.9922 | 0.003682 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 15 | 15 | winter | 0.95 | 0.0002241 | 1.884e-07 | 0.9922 | 0.003682 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 15 | 15 | winter | matched | 0.0007468 | 7.882e-07 | 0.9922 | 0.003682 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 15 | 15 | winter | 0.98 | 0.9201 | 0.001918 | 0.9889 | 0.004323 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 15 | 15 | winter | 0.95 | 0.8552 | 0.00147 | 0.9889 | 0.004323 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 15 | 15 | winter | matched | 0.9759 | 0.002978 | 0.9889 | 0.004323 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 15 | 15 | summer | 0.98 | 0.9611 | 0.0007401 | 0.9991 | 0.001446 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 15 | 15 | summer | 0.95 | 0.9262 | 0.0005389 | 0.9991 | 0.001446 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 15 | 15 | summer | matched | 0.9861 | 0.001376 | 0.9991 | 0.001446 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 15 | 15 | summer | 0.98 | 0 | 0 | 0.9989 | 0.0015 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 15 | 15 | summer | 0.95 | 0 | 0 | 0.9989 | 0.0015 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 15 | 15 | summer | matched | 0 | 0 | 0.9989 | 0.0015 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 15 | 15 | summer | 0.98 | 0 | 0 | 0.9981 | 0.002151 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 15 | 15 | summer | 0.95 | 0 | 0 | 0.9981 | 0.002151 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 15 | 15 | summer | matched | 0 | 0 | 0.9981 | 0.002151 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 15 | 15 | summer | 0.98 | 0.9826 | 0.00157 | 0.9982 | 0.002252 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 15 | 15 | summer | 0.95 | 0.9573 | 0.001112 | 0.9982 | 0.002252 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 15 | 15 | summer | matched | 0.9986 | 0.002974 | 0.9982 | 0.002252 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 15 | 15 | winter | 0.98 | 0.9496 | 0.001343 | 0.9869 | 0.002538 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 15 | 15 | winter | 0.95 | 0.9101 | 0.0009067 | 0.9869 | 0.002538 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 15 | 15 | winter | matched | 0.971 | 0.001874 | 0.9869 | 0.002538 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 15 | 15 | winter | 0.98 | 1 | 0.02312 | 0.9897 | 0.002939 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 15 | 15 | winter | 0.95 | 1 | 0.02265 | 0.9897 | 0.002939 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 15 | 15 | winter | matched | 1 | 0.02369 | 0.9897 | 0.002939 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 15 | 15 | winter | 0.98 | 0.9991 | 0.01954 | 0.9843 | 0.005774 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 15 | 15 | winter | 0.95 | 0.9987 | 0.01883 | 0.9843 | 0.005774 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 15 | 15 | winter | matched | 0.9994 | 0.02016 | 0.9843 | 0.005774 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 15 | 15 | winter | 0.98 | 0.9307 | 0.003015 | 0.9813 | 0.006848 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 15 | 15 | winter | 0.95 | 0.8708 | 0.002109 | 0.9813 | 0.006848 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 15 | 15 | winter | matched | 0.9298 | 0.002996 | 0.9813 | 0.006848 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 15 | 15 | summer | 0.98 | 0.983 | 0.001234 | 0.9953 | 0.002048 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 15 | 15 | summer | 0.95 | 0.9564 | 0.0008522 | 0.9953 | 0.002048 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 15 | 15 | summer | matched | 0.9945 | 0.00182 | 0.9953 | 0.002048 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 15 | 15 | summer | 0.98 | 1 | 0.02538 | 0.9951 | 0.002215 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 15 | 15 | summer | 0.95 | 1 | 0.025 | 0.9951 | 0.002215 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 15 | 15 | summer | matched | 1 | 0.02605 | 0.9951 | 0.002215 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 15 | 15 | summer | 0.98 | 1 | 0.02368 | 0.9933 | 0.003994 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 15 | 15 | summer | 0.95 | 1 | 0.02309 | 0.9933 | 0.003994 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 15 | 15 | summer | matched | 1 | 0.02463 | 0.9933 | 0.003994 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 15 | 15 | summer | 0.98 | 0.9811 | 0.002428 | 0.9916 | 0.004633 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 15 | 15 | summer | 0.95 | 0.9576 | 0.00152 | 0.9916 | 0.004633 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 15 | 15 | summer | matched | 0.9886 | 0.003121 | 0.9916 | 0.004633 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 15 | 15 | winter | 0.98 | 0.9646 | 1.808 | 0.9915 | 2.976 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 15 | 15 | winter | 0.95 | 0.9246 | 1.11 | 0.9915 | 2.976 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 15 | 15 | winter | matched | 0.9792 | 2.341 | 0.9915 | 2.976 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 15 | 15 | winter | 0.98 | 0.9476 | 1.818 | 0.9926 | 3.672 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 15 | 15 | winter | 0.95 | 0.8928 | 1.137 | 0.9926 | 3.672 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 15 | 15 | winter | matched | 0.9675 | 2.331 | 0.9926 | 3.672 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 15 | 15 | winter | 0.98 | 0.9101 | 1.609 | 0.9874 | 3.901 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 15 | 15 | winter | 0.95 | 0.8691 | 1.048 | 0.9874 | 3.901 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 15 | 15 | winter | matched | 0.932 | 2.238 | 0.9874 | 3.901 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 15 | 15 | winter | 0.98 | 0.9474 | 2.31 | 0.9901 | 4.6 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 15 | 15 | winter | 0.95 | 0.9012 | 1.358 | 0.9901 | 4.6 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 15 | 15 | winter | matched | 0.9619 | 3.042 | 0.9901 | 4.6 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 15 | 15 | summer | 0.98 | 0.9789 | 1.645 | 0.9929 | 2.419 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 15 | 15 | summer | 0.95 | 0.9518 | 1.039 | 0.9929 | 2.419 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 15 | 15 | summer | matched | 0.9927 | 2.408 | 0.9929 | 2.419 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 15 | 15 | summer | 0.98 | 0.9754 | 1.593 | 0.9932 | 2.908 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 15 | 15 | summer | 0.95 | 0.9476 | 1.026 | 0.9932 | 2.908 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 15 | 15 | summer | matched | 0.9895 | 2.306 | 0.9932 | 2.908 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 15 | 15 | summer | 0.98 | 0.9677 | 1.277 | 0.9941 | 3.039 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 15 | 15 | summer | 0.95 | 0.9391 | 0.8204 | 0.9941 | 3.039 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 15 | 15 | summer | matched | 0.9842 | 2.108 | 0.9941 | 3.039 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 15 | 15 | summer | 0.98 | 0.9801 | 1.667 | 0.9939 | 3.494 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 15 | 15 | summer | 0.95 | 0.953 | 0.9954 | 0.9939 | 3.494 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 15 | 15 | summer | matched | 0.9912 | 2.654 | 0.9939 | 3.494 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.98 | 0.9625 | 3.413 | 0.9955 | 6.397 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.95 | 0.9145 | 2.365 | 0.9955 | 6.397 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 15 | 15 | winter | matched | 0.976 | 4.069 | 0.9955 | 6.397 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.98 | 0.9251 | 3.279 | 0.9956 | 7.748 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.95 | 0.8567 | 2.336 | 0.9956 | 7.748 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 15 | 15 | winter | matched | 0.9583 | 4.206 | 0.9956 | 7.748 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.98 | 0.7663 | 4.113 | 0.9894 | 13.25 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.95 | 0.7103 | 3.169 | 0.9894 | 13.25 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 15 | 15 | winter | matched | 0.8098 | 4.896 | 0.9894 | 13.25 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.98 | 0.9267 | 6.611 | 0.9855 | 16.01 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 15 | 15 | winter | 0.95 | 0.8568 | 4.715 | 0.9855 | 16.01 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 15 | 15 | winter | matched | 0.9316 | 6.826 | 0.9855 | 16.01 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.98 | 0.9832 | 3.09 | 0.997 | 5.785 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.95 | 0.9543 | 2.113 | 0.997 | 5.785 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 15 | 15 | summer | matched | 0.9956 | 4.137 | 0.997 | 5.785 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.98 | 0.9738 | 2.88 | 0.9976 | 6.416 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.95 | 0.9351 | 2.052 | 0.9976 | 6.416 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 15 | 15 | summer | matched | 0.9936 | 4.276 | 0.9976 | 6.416 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.98 | 0.9466 | 3.64 | 0.9936 | 9.397 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.95 | 0.9059 | 2.663 | 0.9936 | 9.397 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 15 | 15 | summer | matched | 0.9808 | 5.496 | 0.9936 | 9.397 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.98 | 0.9798 | 5.234 | 0.9929 | 10.85 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 15 | 15 | summer | 0.95 | 0.9492 | 3.595 | 0.9929 | 10.85 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 15 | 15 | summer | matched | 0.9892 | 7.026 | 0.9929 | 10.85 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 15 | winter | 0.98 | 0.9438 | 0.0009766 | 0.9951 | 0.00187 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 15 | winter | 0.95 | 0.8998 | 0.0007909 | 0.9951 | 0.00187 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 15 | winter | matched | 0.9867 | 0.001427 | 0.9951 | 0.00187 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 15 | winter | 0.98 | 0 | 0 | 0.9916 | 0.002178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 15 | winter | 0.95 | 0 | 0 | 0.9916 | 0.002178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 15 | winter | matched | 0 | 0 | 0.9916 | 0.002178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 15 | winter | 0.98 | 0.0001868 | 1.593e-07 | 0.9852 | 0.003789 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 15 | winter | 0.95 | 0.0001308 | 1.123e-07 | 0.9852 | 0.003789 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 15 | winter | matched | 0.000411 | 3.946e-07 | 0.9852 | 0.003789 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 15 | winter | 0.98 | 0.8762 | 0.00256 | 0.9798 | 0.0045 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 15 | winter | 0.95 | 0.7994 | 0.002012 | 0.9798 | 0.0045 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 15 | winter | matched | 0.923 | 0.00312 | 0.9798 | 0.0045 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 15 | summer | 0.98 | 0.942 | 0.0007853 | 0.9949 | 0.001452 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 15 | summer | 0.95 | 0.9022 | 0.0006149 | 0.9949 | 0.001452 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 15 | summer | matched | 0.9707 | 0.00107 | 0.9949 | 0.001452 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 15 | summer | 0.98 | 0 | 0 | 0.9948 | 0.001504 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 15 | summer | 0.95 | 0 | 0 | 0.9948 | 0.001504 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 15 | summer | matched | 0 | 0 | 0.9948 | 0.001504 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 15 | summer | 0.98 | 0 | 0 | 0.9902 | 0.002151 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 15 | summer | 0.95 | 0 | 0 | 0.9902 | 0.002151 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 15 | summer | matched | 0 | 0 | 0.9902 | 0.002151 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 15 | summer | 0.98 | 0.9777 | 0.002011 | 0.9895 | 0.002251 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 15 | summer | 0.95 | 0.9464 | 0.001525 | 0.9895 | 0.002251 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 15 | summer | matched | 0.992 | 0.002875 | 0.9895 | 0.002251 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 15 | winter | 0.98 | 0.9517 | 0.001708 | 0.9814 | 0.002537 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 15 | winter | 0.95 | 0.9037 | 0.001095 | 0.9814 | 0.002537 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 15 | winter | matched | 0.9594 | 0.001883 | 0.9814 | 0.002537 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 15 | winter | 0.98 | 1 | 0.02407 | 0.9816 | 0.00294 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 15 | winter | 0.95 | 1 | 0.02341 | 0.9816 | 0.00294 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 15 | winter | matched | 1 | 0.0242 | 0.9816 | 0.00294 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 15 | winter | 0.98 | 0.9993 | 0.02064 | 0.9702 | 0.005804 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 15 | winter | 0.95 | 0.999 | 0.01971 | 0.9702 | 0.005804 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 15 | winter | matched | 0.9993 | 0.02081 | 0.9702 | 0.005804 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 15 | winter | 0.98 | 0.9416 | 0.005088 | 0.9642 | 0.00691 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 15 | winter | 0.95 | 0.8823 | 0.00364 | 0.9642 | 0.00691 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 15 | winter | matched | 0.9011 | 0.003987 | 0.9642 | 0.00691 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 15 | summer | 0.98 | 0.9793 | 0.001526 | 0.9907 | 0.002051 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 15 | summer | 0.95 | 0.9491 | 0.001056 | 0.9907 | 0.002051 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 15 | summer | matched | 0.9886 | 0.001831 | 0.9907 | 0.002051 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 15 | summer | 0.98 | 1 | 0.02623 | 0.9919 | 0.002219 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 15 | summer | 0.95 | 1 | 0.02567 | 0.9919 | 0.002219 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 15 | summer | matched | 1 | 0.02659 | 0.9919 | 0.002219 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 15 | summer | 0.98 | 1 | 0.0248 | 0.9916 | 0.004006 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 15 | summer | 0.95 | 1 | 0.02411 | 0.9916 | 0.004006 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 15 | summer | matched | 1 | 0.0256 | 0.9916 | 0.004006 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 15 | summer | 0.98 | 0.984 | 0.003833 | 0.989 | 0.004648 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 15 | summer | 0.95 | 0.9591 | 0.002459 | 0.989 | 0.004648 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 15 | summer | matched | 0.9854 | 0.004 | 0.989 | 0.004648 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 15 | winter | 0.98 | 0.9618 | 2.43 | 0.9814 | 2.973 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 15 | winter | 0.95 | 0.9184 | 1.53 | 0.9814 | 2.973 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 15 | winter | matched | 0.9619 | 2.437 | 0.9814 | 2.973 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 15 | winter | 0.98 | 0.9405 | 2.587 | 0.9827 | 3.672 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 15 | winter | 0.95 | 0.8768 | 1.636 | 0.9827 | 3.672 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 15 | winter | matched | 0.9405 | 2.587 | 0.9827 | 3.672 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 15 | winter | 0.98 | 0.9034 | 2.299 | 0.973 | 3.937 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 15 | winter | 0.95 | 0.858 | 1.548 | 0.973 | 3.937 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 15 | winter | matched | 0.9105 | 2.504 | 0.973 | 3.937 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 15 | winter | 0.98 | 0.9556 | 4.28 | 0.9779 | 4.651 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 15 | winter | 0.95 | 0.9051 | 2.339 | 0.9779 | 4.651 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 15 | winter | matched | 0.945 | 3.612 | 0.9779 | 4.651 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 15 | summer | 0.98 | 0.975 | 2.266 | 0.9863 | 2.425 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 15 | summer | 0.95 | 0.9479 | 1.491 | 0.9863 | 2.425 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 15 | summer | matched | 0.9832 | 2.669 | 0.9863 | 2.425 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 15 | summer | 0.98 | 0.9755 | 2.443 | 0.9867 | 2.919 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 15 | summer | 0.95 | 0.947 | 1.579 | 0.9867 | 2.919 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 15 | summer | matched | 0.9821 | 2.8 | 0.9867 | 2.919 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 15 | summer | 0.98 | 0.9611 | 2.036 | 0.984 | 3.053 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 15 | summer | 0.95 | 0.9337 | 1.378 | 0.984 | 3.053 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 15 | summer | matched | 0.9723 | 2.583 | 0.984 | 3.053 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 15 | summer | 0.98 | 0.9783 | 3.23 | 0.9844 | 3.512 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 15 | summer | 0.95 | 0.9524 | 1.943 | 0.9844 | 3.512 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 15 | summer | matched | 0.9842 | 3.897 | 0.9844 | 3.512 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.98 | 0.9623 | 4.6 | 0.9834 | 6.376 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.95 | 0.9117 | 3.179 | 0.9834 | 6.376 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 15 | winter | matched | 0.9647 | 4.695 | 0.9834 | 6.376 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.98 | 0.9148 | 4.631 | 0.9859 | 7.727 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.95 | 0.8398 | 3.396 | 0.9859 | 7.727 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 15 | winter | matched | 0.9169 | 4.704 | 0.9859 | 7.727 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.98 | 0.7505 | 5.962 | 0.9736 | 13.28 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.95 | 0.694 | 4.584 | 0.9736 | 13.28 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 15 | winter | matched | 0.7505 | 5.962 | 0.9736 | 13.28 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.98 | 0.9435 | 11.82 | 0.9665 | 16.1 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 15 | winter | 0.95 | 0.868 | 8.475 | 0.9665 | 16.1 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 15 | winter | matched | 0.8934 | 9.191 | 0.9665 | 16.1 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.98 | 0.9849 | 4.195 | 0.9923 | 5.791 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.95 | 0.9522 | 2.968 | 0.9923 | 5.791 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 15 | summer | matched | 0.9886 | 4.823 | 0.9923 | 5.791 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.98 | 0.9701 | 4.037 | 0.995 | 6.423 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.95 | 0.9367 | 3.012 | 0.995 | 6.423 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 15 | summer | matched | 0.9815 | 4.811 | 0.995 | 6.423 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.98 | 0.9347 | 5.844 | 0.9865 | 9.424 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.95 | 0.8846 | 4.168 | 0.9865 | 9.424 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 15 | summer | matched | 0.9458 | 6.582 | 0.9865 | 9.424 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.98 | 0.9791 | 9.244 | 0.9865 | 10.88 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 15 | summer | 0.95 | 0.9458 | 6.526 | 0.9865 | 10.88 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 15 | summer | matched | 0.9865 | 10.59 | 0.9865 | 10.88 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 15 | winter | 0.98 | 0.9429 | 0.001122 | 0.9833 | 0.001867 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 15 | winter | 0.95 | 0.8913 | 0.0008496 | 0.9833 | 0.001867 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 15 | winter | matched | 0.926 | 0.001009 | 0.9833 | 0.001867 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 15 | winter | 0.98 | 0 | 0 | 0.986 | 0.002178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 15 | winter | 0.95 | 0 | 0 | 0.986 | 0.002178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 15 | winter | matched | 0 | 0 | 0.986 | 0.002178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 15 | winter | 0.98 | 5.692e-05 | 7.457e-08 | 0.9858 | 0.003724 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 15 | winter | 0.95 | 5.692e-05 | 4.993e-08 | 0.9858 | 0.003724 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 15 | winter | matched | 5.692e-05 | 8.418e-08 | 0.9858 | 0.003724 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 15 | winter | 0.98 | 0.8995 | 0.00288 | 0.9821 | 0.004362 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 15 | winter | 0.95 | 0.8166 | 0.002227 | 0.9821 | 0.004362 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 15 | winter | matched | 0.9234 | 0.003192 | 0.9821 | 0.004362 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 15 | summer | 0.98 | 0.8969 | 0.0007697 | 0.9533 | 0.00144 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 15 | summer | 0.95 | 0.8453 | 0.0006008 | 0.9533 | 0.00144 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 15 | summer | matched | 0.886 | 0.0007221 | 0.9533 | 0.00144 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 15 | summer | 0.98 | 0 | 0 | 0.9553 | 0.001495 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 15 | summer | 0.95 | 0 | 0 | 0.9553 | 0.001495 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 15 | summer | matched | 0 | 0 | 0.9553 | 0.001495 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 15 | summer | 0.98 | 0 | 0 | 0.9593 | 0.002158 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 15 | summer | 0.95 | 0 | 0 | 0.9593 | 0.002158 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 15 | summer | matched | 0 | 0 | 0.9593 | 0.002158 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 15 | summer | 0.98 | 0.9848 | 0.003454 | 0.9591 | 0.002262 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 15 | summer | 0.95 | 0.9544 | 0.002188 | 0.9591 | 0.002262 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 15 | summer | matched | 0.9785 | 0.00297 | 0.9591 | 0.002262 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 15 | winter | 0.98 | 0.9496 | 0.001837 | 0.971 | 0.002537 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 15 | winter | 0.95 | 0.9084 | 0.001276 | 0.971 | 0.002537 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 15 | winter | matched | 0.9467 | 0.001785 | 0.971 | 0.002537 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 15 | winter | 0.98 | 1 | 0.0246 | 0.9742 | 0.002931 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 15 | winter | 0.95 | 1 | 0.02385 | 0.9742 | 0.002931 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 15 | winter | matched | 1 | 0.02447 | 0.9742 | 0.002931 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 15 | winter | 0.98 | 0.9997 | 0.02214 | 0.9707 | 0.005732 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 15 | winter | 0.95 | 0.9994 | 0.02118 | 0.9707 | 0.005732 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 15 | winter | matched | 0.9996 | 0.02192 | 0.9707 | 0.005732 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 15 | winter | 0.98 | 0.9408 | 0.005295 | 0.9692 | 0.006804 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 15 | winter | 0.95 | 0.8834 | 0.003834 | 0.9692 | 0.006804 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 15 | winter | matched | 0.9146 | 0.004514 | 0.9692 | 0.006804 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 15 | summer | 0.98 | 0.9875 | 0.001977 | 0.9893 | 0.002065 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 15 | summer | 0.95 | 0.966 | 0.001461 | 0.9893 | 0.002065 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 15 | summer | matched | 0.988 | 0.002001 | 0.9893 | 0.002065 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 15 | summer | 0.98 | 1 | 0.02725 | 0.9876 | 0.002232 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 15 | summer | 0.95 | 1 | 0.02659 | 0.9876 | 0.002232 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 15 | summer | matched | 1 | 0.02705 | 0.9876 | 0.002232 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 15 | summer | 0.98 | 1 | 0.02663 | 0.9863 | 0.004029 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 15 | summer | 0.95 | 1 | 0.02568 | 0.9863 | 0.004029 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 15 | summer | matched | 1 | 0.02615 | 0.9863 | 0.004029 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 15 | summer | 0.98 | 0.9843 | 0.004413 | 0.9853 | 0.004672 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 15 | summer | 0.95 | 0.9665 | 0.003067 | 0.9853 | 0.004672 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 15 | summer | matched | 0.9798 | 0.00389 | 0.9853 | 0.004672 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 15 | winter | 0.98 | 0.9582 | 2.983 | 0.9672 | 2.977 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 15 | winter | 0.95 | 0.9139 | 1.922 | 0.9672 | 2.977 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 15 | winter | matched | 0.9399 | 2.438 | 0.9672 | 2.977 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 15 | winter | 0.98 | 0.9441 | 3.12 | 0.9718 | 3.668 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 15 | winter | 0.95 | 0.8924 | 2.033 | 0.9718 | 3.668 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 15 | winter | matched | 0.9214 | 2.535 | 0.9718 | 3.668 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 15 | winter | 0.98 | 0.9008 | 2.571 | 0.9705 | 3.889 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 15 | winter | 0.95 | 0.8578 | 1.765 | 0.9705 | 3.889 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 15 | winter | matched | 0.8866 | 2.229 | 0.9705 | 3.889 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 15 | winter | 0.98 | 0.9497 | 4.481 | 0.9739 | 4.585 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 15 | winter | 0.95 | 0.9024 | 2.584 | 0.9739 | 4.585 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 15 | winter | matched | 0.9299 | 3.384 | 0.9739 | 4.585 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 15 | summer | 0.98 | 0.9789 | 2.84 | 0.9787 | 2.442 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 15 | summer | 0.95 | 0.9499 | 1.858 | 0.9787 | 2.442 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 15 | summer | matched | 0.9769 | 2.746 | 0.9787 | 2.442 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 15 | summer | 0.98 | 0.9716 | 2.873 | 0.98 | 2.934 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 15 | summer | 0.95 | 0.9426 | 1.897 | 0.98 | 2.934 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 15 | summer | matched | 0.9704 | 2.826 | 0.98 | 2.934 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 15 | summer | 0.98 | 0.9674 | 3.368 | 0.9743 | 3.074 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 15 | summer | 0.95 | 0.937 | 2.04 | 0.9743 | 3.074 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 15 | summer | matched | 0.9513 | 2.51 | 0.9743 | 3.074 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 15 | summer | 0.98 | 0.9838 | 4.932 | 0.9758 | 3.533 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 15 | summer | 0.95 | 0.9575 | 2.763 | 0.9758 | 3.533 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 15 | summer | matched | 0.9694 | 3.419 | 0.9758 | 3.533 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.98 | 0.9577 | 5.176 | 0.9676 | 6.393 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.95 | 0.9187 | 3.858 | 0.9676 | 6.393 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 15 | winter | matched | 0.9448 | 4.664 | 0.9676 | 6.393 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.98 | 0.9262 | 5.415 | 0.9734 | 7.721 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.95 | 0.8659 | 4.1 | 0.9734 | 7.721 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 15 | winter | matched | 0.9027 | 4.777 | 0.9734 | 7.721 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.98 | 0.7517 | 5.828 | 0.9717 | 13.17 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.95 | 0.6819 | 4.374 | 0.9717 | 13.17 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 15 | winter | matched | 0.7097 | 4.945 | 0.9717 | 13.17 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.98 | 0.9346 | 12.55 | 0.9682 | 15.93 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 15 | winter | 0.95 | 0.8576 | 8.885 | 0.9682 | 15.93 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 15 | winter | matched | 0.8928 | 10.12 | 0.9682 | 15.93 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.98 | 0.9962 | 6.743 | 0.9781 | 5.838 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.95 | 0.9837 | 4.985 | 0.9781 | 5.838 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 15 | summer | matched | 0.9958 | 6.595 | 0.9781 | 5.838 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.98 | 0.9823 | 5.861 | 0.984 | 6.468 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.95 | 0.9486 | 4.35 | 0.984 | 6.468 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 15 | summer | matched | 0.9639 | 4.861 | 0.984 | 6.468 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.98 | 0.9229 | 6.948 | 0.9764 | 9.453 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.95 | 0.8882 | 5.254 | 0.9764 | 9.453 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 15 | summer | matched | 0.925 | 7.062 | 0.9764 | 9.453 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.98 | 0.9781 | 10.83 | 0.9757 | 10.9 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 15 | summer | 0.95 | 0.9503 | 8.13 | 0.9757 | 10.9 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 15 | summer | matched | 0.9806 | 11.2 | 0.9757 | 10.9 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 60 | winter | 0.98 | 0.9484 | 0.0006866 | 0.9978 | 0.001536 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 60 | winter | 0.95 | 0.8998 | 0.0005331 | 0.9978 | 0.001536 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 60 | winter | matched | 0.9928 | 0.001144 | 0.9978 | 0.001536 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 60 | winter | 0.98 | 0 | 0 | 0.9939 | 0.001769 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 60 | winter | 0.95 | 0 | 0 | 0.9939 | 0.001769 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 60 | winter | matched | 0 | 0 | 0.9939 | 0.001769 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 60 | winter | 0.98 | 0 | 0 | 0.9771 | 0.002723 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 60 | winter | 0.95 | 0 | 0 | 0.9771 | 0.002723 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 60 | winter | matched | 7.472e-05 | 2.511e-09 | 0.9771 | 0.002723 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 60 | winter | 0.98 | 0.9102 | 0.001964 | 0.964 | 0.003058 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 60 | winter | 0.95 | 0.837 | 0.001468 | 0.964 | 0.003058 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 60 | winter | matched | 0.9515 | 0.002524 | 0.964 | 0.003058 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 60 | summer | 0.98 | 0.9381 | 0.0006098 | 0.99 | 0.001278 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 60 | summer | 0.95 | 0.8816 | 0.0004443 | 0.99 | 0.001278 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 60 | 60 | summer | matched | 0.9767 | 0.00105 | 0.99 | 0.001278 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 60 | summer | 0.98 | 0 | 0 | 0.9883 | 0.001314 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 60 | summer | 0.95 | 0 | 0 | 0.9883 | 0.001314 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 60 | 60 | summer | matched | 0 | 0 | 0.9883 | 0.001314 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 60 | summer | 0.98 | 0 | 0 | 0.9719 | 0.00185 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 60 | summer | 0.95 | 0 | 0 | 0.9719 | 0.00185 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 60 | 60 | summer | matched | 0 | 0 | 0.9719 | 0.00185 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 60 | summer | 0.98 | 0.9879 | 0.00181 | 0.9716 | 0.001897 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 60 | summer | 0.95 | 0.9611 | 0.0012 | 0.9716 | 0.001897 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 60 | 60 | summer | matched | 0.9954 | 0.002474 | 0.9716 | 0.001897 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 60 | winter | 0.98 | 0.9507 | 0.002089 | 0.9748 | 0.002793 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 60 | winter | 0.95 | 0.9048 | 0.001416 | 0.9748 | 0.002793 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 60 | winter | matched | 0.9417 | 0.001906 | 0.9748 | 0.002793 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 60 | winter | 0.98 | 1 | 0.02397 | 0.974 | 0.003072 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 60 | winter | 0.95 | 1 | 0.0232 | 0.974 | 0.003072 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 60 | winter | matched | 1 | 0.02367 | 0.974 | 0.003072 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 60 | winter | 0.98 | 0.9994 | 0.02056 | 0.9694 | 0.006079 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 60 | winter | 0.95 | 0.9983 | 0.01936 | 0.9694 | 0.006079 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 60 | winter | matched | 0.9993 | 0.02046 | 0.9694 | 0.006079 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 60 | winter | 0.98 | 0.9398 | 0.005233 | 0.9629 | 0.007308 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 60 | winter | 0.95 | 0.8861 | 0.003946 | 0.9629 | 0.007308 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 60 | winter | matched | 0.9012 | 0.004199 | 0.9629 | 0.007308 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 60 | summer | 0.98 | 0.9823 | 0.001834 | 0.9888 | 0.002336 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 60 | summer | 0.95 | 0.956 | 0.001286 | 0.9888 | 0.002336 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 60 | 60 | summer | matched | 0.9823 | 0.001833 | 0.9888 | 0.002336 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 60 | summer | 0.98 | 1 | 0.0265 | 0.9912 | 0.002532 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 60 | summer | 0.95 | 1 | 0.02585 | 0.9912 | 0.002532 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 60 | 60 | summer | matched | 1 | 0.02652 | 0.9912 | 0.002532 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 60 | summer | 0.98 | 1 | 0.02478 | 0.9809 | 0.004954 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 60 | summer | 0.95 | 1 | 0.02397 | 0.9809 | 0.004954 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 60 | 60 | summer | matched | 1 | 0.02529 | 0.9809 | 0.004954 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 60 | summer | 0.98 | 0.9795 | 0.004417 | 0.9809 | 0.006104 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 60 | summer | 0.95 | 0.9553 | 0.002854 | 0.9809 | 0.006104 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 60 | 60 | summer | matched | 0.9746 | 0.003987 | 0.9809 | 0.006104 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 60 | winter | 0.98 | 0.9673 | 2.807 | 0.9743 | 3.215 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 60 | winter | 0.95 | 0.92 | 1.644 | 0.9743 | 3.215 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 60 | winter | matched | 0.9474 | 2.119 | 0.9743 | 3.215 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 60 | winter | 0.98 | 0.9445 | 2.841 | 0.9792 | 4.018 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 60 | winter | 0.95 | 0.875 | 1.788 | 0.9792 | 4.018 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 60 | winter | matched | 0.9129 | 2.211 | 0.9792 | 4.018 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 60 | winter | 0.98 | 0.8925 | 2.457 | 0.9672 | 4.146 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 60 | winter | 0.95 | 0.8473 | 1.69 | 0.9672 | 4.146 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 60 | winter | matched | 0.8831 | 2.209 | 0.9672 | 4.146 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 60 | winter | 0.98 | 0.9537 | 5.072 | 0.9741 | 5 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 60 | winter | 0.95 | 0.9073 | 2.701 | 0.9741 | 5 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 60 | winter | matched | 0.9335 | 3.717 | 0.9741 | 5 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 60 | summer | 0.98 | 0.9765 | 2.416 | 0.9787 | 2.657 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 60 | summer | 0.95 | 0.949 | 1.637 | 0.9787 | 2.657 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 60 | 60 | summer | matched | 0.9765 | 2.416 | 0.9787 | 2.657 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 60 | summer | 0.98 | 0.9717 | 2.489 | 0.9827 | 3.377 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 60 | summer | 0.95 | 0.941 | 1.709 | 0.9827 | 3.377 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 60 | 60 | summer | matched | 0.9729 | 2.51 | 0.9827 | 3.377 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 60 | summer | 0.98 | 0.9589 | 2.129 | 0.9722 | 3.825 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 60 | summer | 0.95 | 0.9294 | 1.446 | 0.9722 | 3.825 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 60 | 60 | summer | matched | 0.9584 | 2.121 | 0.9722 | 3.825 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 60 | summer | 0.98 | 0.9777 | 3.568 | 0.9729 | 4.54 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 60 | summer | 0.95 | 0.9529 | 2.053 | 0.9729 | 4.54 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 60 | 60 | summer | matched | 0.9743 | 3.124 | 0.9729 | 4.54 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.98 | 0.9704 | 5.161 | 0.9792 | 6.678 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.95 | 0.9334 | 3.853 | 0.9792 | 6.678 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 60 | winter | matched | 0.9455 | 4.157 | 0.9792 | 6.678 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.98 | 0.9549 | 5.786 | 0.9771 | 8.023 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.95 | 0.8514 | 3.732 | 0.9771 | 8.023 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 60 | winter | matched | 0.8884 | 4.171 | 0.9771 | 8.023 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.98 | 0.7323 | 6.092 | 0.9738 | 13.97 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.95 | 0.659 | 4.758 | 0.9738 | 13.97 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 60 | winter | matched | 0.6819 | 5.112 | 0.9738 | 13.97 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.98 | 0.9381 | 11.63 | 0.9697 | 17.1 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 60 | winter | 0.95 | 0.8729 | 8.834 | 0.9697 | 17.1 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 60 | winter | matched | 0.8742 | 8.909 | 0.9697 | 17.1 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.98 | 0.9798 | 4.371 | 0.9825 | 6.11 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.95 | 0.9502 | 3.251 | 0.9825 | 6.11 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 60 | 60 | summer | matched | 0.965 | 3.861 | 0.9825 | 6.11 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.98 | 0.9825 | 4.735 | 0.9919 | 7.096 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.95 | 0.9219 | 2.95 | 0.9919 | 7.096 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 60 | 60 | summer | matched | 0.9542 | 3.576 | 0.9919 | 7.096 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.98 | 0.93 | 5.6 | 0.9812 | 11.06 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.95 | 0.8775 | 4.205 | 0.9812 | 11.06 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 60 | 60 | summer | matched | 0.9421 | 6.177 | 0.9812 | 11.06 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.98 | 0.9785 | 9.913 | 0.9838 | 13.59 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 60 | summer | 0.95 | 0.9354 | 6.198 | 0.9838 | 13.59 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 60 | 60 | summer | matched | 0.9771 | 9.845 | 0.9838 | 13.59 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 60 | winter | 0.98 | 0.9478 | 0.0008658 | 0.9817 | 0.001541 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 60 | winter | 0.95 | 0.898 | 0.0006221 | 0.9817 | 0.001541 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 60 | winter | matched | 0.9299 | 0.0007602 | 0.9817 | 0.001541 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 60 | winter | 0.98 | 0 | 0 | 0.9793 | 0.00178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 60 | winter | 0.95 | 0 | 0 | 0.9793 | 0.00178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 60 | winter | matched | 0 | 0 | 0.9793 | 0.00178 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 60 | winter | 0.98 | 0 | 0 | 0.9775 | 0.002761 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 60 | winter | 0.95 | 0 | 0 | 0.9775 | 0.002761 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 60 | winter | matched | 0 | 0 | 0.9775 | 0.002761 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 60 | winter | 0.98 | 0.9293 | 0.002282 | 0.9689 | 0.003095 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 60 | winter | 0.95 | 0.8497 | 0.001644 | 0.9689 | 0.003095 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 60 | winter | matched | 0.9419 | 0.002458 | 0.9689 | 0.003095 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 60 | summer | 0.98 | 0.8867 | 0.000612 | 0.9476 | 0.00127 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 60 | summer | 0.95 | 0.8274 | 0.0004498 | 0.9476 | 0.00127 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_upper | 1440 | 60 | summer | matched | 0.8772 | 0.0005774 | 0.9476 | 0.00127 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 60 | summer | 0.98 | 0 | 0 | 0.949 | 0.001307 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 60 | summer | 0.95 | 0 | 0 | 0.949 | 0.001307 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_upper | 1440 | 60 | summer | matched | 0 | 0 | 0.949 | 0.001307 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 60 | summer | 0.98 | 0 | 0 | 0.9475 | 0.001846 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 60 | summer | 0.95 | 0 | 0 | 0.9475 | 0.001846 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_upper | 1440 | 60 | summer | matched | 0 | 0 | 0.9475 | 0.001846 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 60 | summer | 0.98 | 0.9864 | 0.003383 | 0.9474 | 0.001895 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 60 | summer | 0.95 | 0.96 | 0.002049 | 0.9474 | 0.001895 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_upper | 1440 | 60 | summer | matched | 0.971 | 0.002401 | 0.9474 | 0.001895 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 60 | winter | 0.98 | 0.9484 | 0.002268 | 0.9646 | 0.002784 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 60 | winter | 0.95 | 0.903 | 0.001564 | 0.9646 | 0.002784 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 60 | winter | matched | 0.9282 | 0.001918 | 0.9646 | 0.002784 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 60 | winter | 0.98 | 1 | 0.02405 | 0.9672 | 0.003053 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 60 | winter | 0.95 | 1 | 0.02322 | 0.9672 | 0.003053 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 60 | winter | matched | 1 | 0.02356 | 0.9672 | 0.003053 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 60 | winter | 0.98 | 0.9995 | 0.02124 | 0.9709 | 0.00599 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 60 | winter | 0.95 | 0.9989 | 0.02003 | 0.9709 | 0.00599 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 60 | winter | matched | 0.9994 | 0.02077 | 0.9709 | 0.00599 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 60 | winter | 0.98 | 0.9546 | 0.006186 | 0.9679 | 0.007201 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 60 | winter | 0.95 | 0.8937 | 0.004297 | 0.9679 | 0.007201 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 60 | winter | matched | 0.9178 | 0.004792 | 0.9679 | 0.007201 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 60 | summer | 0.98 | 0.9897 | 0.002197 | 0.9879 | 0.002352 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 60 | summer | 0.95 | 0.9655 | 0.001565 | 0.9879 | 0.002352 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | v_lower | 1440 | 60 | summer | matched | 0.9849 | 0.00201 | 0.9879 | 0.002352 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 60 | summer | 0.98 | 1 | 0.02749 | 0.9887 | 0.002547 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 60 | summer | 0.95 | 1 | 0.02664 | 0.9887 | 0.002547 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | v_lower | 1440 | 60 | summer | matched | 1 | 0.02704 | 0.9887 | 0.002547 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 60 | summer | 0.98 | 1 | 0.02632 | 0.9801 | 0.004981 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 60 | summer | 0.95 | 1 | 0.02526 | 0.9801 | 0.004981 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | v_lower | 1440 | 60 | summer | matched | 1 | 0.02586 | 0.9801 | 0.004981 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 60 | summer | 0.98 | 0.9778 | 0.005479 | 0.9796 | 0.006134 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 60 | summer | 0.95 | 0.9585 | 0.003749 | 0.9796 | 0.006134 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | v_lower | 1440 | 60 | summer | matched | 0.971 | 0.004742 | 0.9796 | 0.006134 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 60 | winter | 0.98 | 0.9666 | 3.489 | 0.9617 | 3.203 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 60 | winter | 0.95 | 0.9236 | 2.241 | 0.9617 | 3.203 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 60 | winter | matched | 0.9403 | 2.592 | 0.9617 | 3.203 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 60 | winter | 0.98 | 0.9509 | 3.503 | 0.9683 | 3.996 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 60 | winter | 0.95 | 0.8965 | 2.274 | 0.9683 | 3.996 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 60 | winter | matched | 0.9131 | 2.555 | 0.9683 | 3.996 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 60 | winter | 0.98 | 0.8893 | 2.803 | 0.9646 | 4.103 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 60 | winter | 0.95 | 0.8502 | 1.996 | 0.9646 | 4.103 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 60 | winter | matched | 0.8627 | 2.187 | 0.9646 | 4.103 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 60 | winter | 0.98 | 0.9564 | 5.968 | 0.9708 | 4.947 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 60 | winter | 0.95 | 0.9041 | 3.115 | 0.9708 | 4.947 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 60 | winter | matched | 0.9244 | 3.876 | 0.9708 | 4.947 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 60 | summer | 0.98 | 0.9815 | 3.248 | 0.9718 | 2.677 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 60 | summer | 0.95 | 0.948 | 2.056 | 0.9718 | 2.677 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | line_loading | 1440 | 60 | summer | matched | 0.97 | 2.778 | 0.9718 | 2.677 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 60 | summer | 0.98 | 0.9752 | 3.324 | 0.9756 | 3.397 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 60 | summer | 0.95 | 0.9349 | 2.118 | 0.9756 | 3.397 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | line_loading | 1440 | 60 | summer | matched | 0.9635 | 2.899 | 0.9756 | 3.397 | 0, 1, 2, 3, 4, 5, 6 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 60 | summer | 0.98 | 0.9622 | 3.664 | 0.9685 | 3.837 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 60 | summer | 0.95 | 0.9278 | 2.225 | 0.9685 | 3.837 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | line_loading | 1440 | 60 | summer | matched | 0.9375 | 2.491 | 0.9685 | 3.837 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 60 | summer | 0.98 | 0.9849 | 5.935 | 0.9677 | 4.553 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 60 | summer | 0.95 | 0.9585 | 3.347 | 0.9677 | 4.553 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | line_loading | 1440 | 60 | summer | matched | 0.9636 | 3.715 | 0.9677 | 4.553 | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.98 | 0.9522 | 5.362 | 0.9645 | 6.642 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.95 | 0.9201 | 4.224 | 0.9645 | 6.642 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 60 | winter | matched | 0.9331 | 4.674 | 0.9645 | 6.642 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.98 | 0.9344 | 5.848 | 0.9665 | 7.96 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.95 | 0.8682 | 4.016 | 0.9665 | 7.96 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 60 | winter | matched | 0.8941 | 4.412 | 0.9665 | 7.96 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.98 | 0.7281 | 5.594 | 0.9679 | 13.76 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.95 | 0.6694 | 4.608 | 0.9679 | 13.76 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 60 | winter | matched | 0.6762 | 4.687 | 0.9679 | 13.76 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.98 | 0.9419 | 13.93 | 0.9658 | 16.87 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 60 | winter | 0.95 | 0.8962 | 10.94 | 0.9658 | 16.87 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 60 | winter | matched | 0.9044 | 11.46 | 0.9658 | 16.87 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.98 | 0.9958 | 6.367 | 0.9736 | 6.15 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.95 | 0.9819 | 5.317 | 0.9736 | 6.15 | trafo | 0 |  |
| urban6-ev00-s0 | urban6_2024-ev00-s0 | trafo_loading | 1440 | 60 | summer | matched | 0.9889 | 5.632 | 0.9736 | 6.15 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.98 | 0.9833 | 6.453 | 0.9889 | 7.14 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.95 | 0.9472 | 4.515 | 0.9889 | 7.14 | trafo | 0 |  |
| urban6_2024-ev00-s0 | urban6_2034-ev00-s0 | trafo_loading | 1440 | 60 | summer | matched | 0.9667 | 5.033 | 0.9889 | 7.14 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.98 | 0.9153 | 7.023 | 0.9708 | 11.09 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.95 | 0.8806 | 5.555 | 0.9708 | 11.09 | trafo | 0 |  |
| rural3-ev00-s0 | rural3_2024-ev00-s0 | trafo_loading | 1440 | 60 | summer | matched | 0.9167 | 7.274 | 0.9708 | 11.09 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.98 | 0.9764 | 12.07 | 0.9778 | 13.61 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 60 | summer | 0.95 | 0.9375 | 8.762 | 0.9778 | 13.61 | trafo | 0 |  |
| rural3_2024-ev00-s0 | rural3_2034-ev00-s0 | trafo_loading | 1440 | 60 | summer | matched | 0.9764 | 12.04 | 0.9778 | 13.61 | trafo | 0 |  |

## Training rows per fit

| target | horizon min | interval min | window | rows available | rows used | validation steps | pwcf validation success |
|---|---|---|---|---|---|---|---|
| v_upper | 15 | 15 | winter | 1225680 | 200000 | 142800 | 0.9982 |
| v_upper | 15 | 15 | summer | 663504 | 200000 | 142800 | 0.9988 |
| v_lower | 15 | 15 | winter | 1225680 | 200000 | 142800 | 0.9861 |
| v_lower | 15 | 15 | summer | 663504 | 200000 | 142800 | 0.9909 |
| line_loading | 15 | 15 | winter | 1225680 | 200000 | 142800 | 0.9898 |
| line_loading | 15 | 15 | summer | 663504 | 200000 | 142800 | 0.993 |
| trafo_loading | 15 | 15 | winter | 153210 | 153210 | 17850 | 0.9881 |
| trafo_loading | 15 | 15 | summer | 82938 | 82938 | 17850 | 0.9941 |
| v_upper | 60 | 15 | winter | 1225536 | 200000 | 142656 | 0.9949 |
| v_upper | 60 | 15 | summer | 663360 | 200000 | 142656 | 0.9952 |
| v_lower | 60 | 15 | winter | 1225536 | 200000 | 142656 | 0.9727 |
| v_lower | 60 | 15 | summer | 663360 | 200000 | 142656 | 0.9861 |
| line_loading | 60 | 15 | winter | 1225536 | 200000 | 142656 | 0.979 |
| line_loading | 60 | 15 | summer | 663360 | 200000 | 142656 | 0.9861 |
| trafo_loading | 60 | 15 | winter | 153192 | 153192 | 17832 | 0.973 |
| trafo_loading | 60 | 15 | summer | 82920 | 82920 | 17832 | 0.989 |
| v_upper | 1440 | 15 | winter | 1221120 | 200000 | 138240 | 0.9824 |
| v_upper | 1440 | 15 | summer | 658944 | 200000 | 138240 | 0.9762 |
| v_lower | 1440 | 15 | winter | 1221120 | 200000 | 138240 | 0.9717 |
| v_lower | 1440 | 15 | summer | 658944 | 200000 | 138240 | 0.9731 |
| line_loading | 1440 | 15 | winter | 1221120 | 200000 | 138240 | 0.9697 |
| line_loading | 1440 | 15 | summer | 658944 | 200000 | 138240 | 0.9703 |
| trafo_loading | 1440 | 15 | winter | 152640 | 152640 | 17280 | 0.9672 |
| trafo_loading | 1440 | 15 | summer | 82368 | 82368 | 17280 | 0.9753 |
| v_upper | 60 | 60 | winter | 306384 | 200000 | 35664 | 0.9944 |
| v_upper | 60 | 60 | summer | 165840 | 165840 | 35664 | 0.9934 |
| v_lower | 60 | 60 | winter | 306384 | 200000 | 35664 | 0.9662 |
| v_lower | 60 | 60 | summer | 165840 | 165840 | 35664 | 0.9798 |
| line_loading | 60 | 60 | winter | 306384 | 200000 | 35664 | 0.9699 |
| line_loading | 60 | 60 | summer | 165840 | 165840 | 35664 | 0.9779 |
| trafo_loading | 60 | 60 | winter | 38298 | 38298 | 4458 | 0.9605 |
| trafo_loading | 60 | 60 | summer | 20730 | 20730 | 4458 | 0.9776 |
| v_upper | 1440 | 60 | winter | 305280 | 200000 | 34560 | 0.9803 |
| v_upper | 1440 | 60 | summer | 164736 | 164736 | 34560 | 0.9713 |
| v_lower | 1440 | 60 | winter | 305280 | 200000 | 34560 | 0.9647 |
| v_lower | 1440 | 60 | summer | 164736 | 164736 | 34560 | 0.9719 |
| line_loading | 1440 | 60 | winter | 305280 | 200000 | 34560 | 0.9619 |
| line_loading | 1440 | 60 | summer | 164736 | 164736 | 34560 | 0.9644 |
| trafo_loading | 1440 | 60 | winter | 38160 | 38160 | 4320 | 0.9597 |
| trafo_loading | 1440 | 60 | summer | 20592 | 20592 | 4320 | 0.9718 |

## Calibration

Nominal level against observed test success, one dot per target, horizon and interval; pwcf is shown as its observed success (no nominal level). Rows without a number are not plotted.

![calibration](calibration.png)
