# GridSense research summary

Mohamed Khaled

Electrical Engineering and Information Technology

17 December 2026

## The question I investigated

How well can I estimate high demand on a German low-voltage feeder when I have only 90 days of local measurements? A feeder supplies a group of customers from the local distribution network. I wanted an upper estimate of demand that could support further engineering assessment, with its uncertainty and failures visible.

I compared PWCF, a statistical forecasting method, with a gradient-boosted tree and a hybrid that uses a tree to adjust PWCF. My main question was whether the hybrid improves on the tree when both receive the same amount of local history. Combining PWCF with machine learning has earlier research behind it. My contribution is the implementation, the fixed comparison on additional German feeders, and the inspectable evidence.

## Data and experiment

I first explored feeders 002-021 from FeederBW, using measurements recorded by Netze BW. One feeder strongly influenced the average result. I then saved a separate protocol and evaluated the fixed methods on feeders 022-040, which had not informed those model choices. Each model fitted that feeder's own earlier readings. This tests the fitting procedure at additional sites from the same operator.

I assessed 19 feeders in four 14-day windows starting in April, July and October 2024 and January 2025. Eight of the 76 planned feeder-window periods failed the saved data requirements. The retained 68 periods contained 90,518 matched target intervals. Sixteen feeders contributed all four seasons. I kept incomplete periods out and reported the exclusions.

I averaged complete one-minute readings into quarter-hours. The forecast targeted the upper 98th percentile of signed active power, 45 minutes after the latest input interval ended. I tested 90 and 365 days of history, including seven calibration days. I fixed the model settings before the independent run. No parameters were tuned on its results.

## Main results

| Method and local history | Scaled loss | Average coverage | Worst period coverage |
| --- | ---: | ---: | ---: |
| PWCF, 90 days | 2.6819 | 96.60% | 77.24% |
| Tree, 90 days | 2.3429 | 96.98% | 92.46% |
| Hybrid, 90 days | 2.2322 | 97.01% | 84.78% |
| Tree, 365 days | 2.1913 | 97.19% | 93.43% |

Lower loss is better. The score is dimensionless and is not a percentage error. Coverage is the share of readings at or below the upper forecast. I averaged eligible seasons within each feeder, then gave feeders equal weight. Worst periods can differ between methods.

The 90-day hybrid reduced average loss by 4.73% against the 90-day tree. Its season-averaged loss was lower on 15 of 19 feeders. The paired difference was -0.1107, with a 95% feeder bootstrap interval of [-0.1789, -0.0403]. The whole interval was below zero, meeting the decision rule I had saved for this comparison.

## The coverage problem

Average hybrid coverage was 97.01%, below the 98% target. It fell below 97% in 21 of 68 periods. On feeder 035 in January, coverage was only 84.78%. The tree reached 95.22% in that same period. The hybrid improved average loss while still producing a substantially weaker upper estimate in some cases.

The full-year tree also had lower average loss than the 90-day hybrid. I have not established that 90 days replaces a year of history. A descriptive check found that removing any single feeder left the average hybrid advantage over the 90-day tree negative. That check was added after the main evaluation and is supporting evidence.

## What the evidence supports

The results support a modest average loss improvement for the hybrid on these additional feeders under the saved design. They also show that average performance can hide poor local coverage. Four short windows and one operator limit how far I can generalize. Missing seasons affect representativeness. The bootstrap does not remove all dependence caused by shared weather or local conditions.

This study forecasts signed active power. It does not establish transformer overload, voltage compliance, reverse-flow limits or readiness for automatic control. The local protocol was saved before the run but was not externally registered. These feeders are now evaluated data and cannot serve as untouched evidence for future tuning.

## The wider project

The wider project includes earlier gradient boosting benchmarks, LSTM transfer learning from simulation to measured data, a neural correction to PWCF, meter monitoring and simulated charging. Those experiments led to the focused feeder study below. The final comparison uses a tree-based hybrid, with its own fitting and evaluation design.

## Next research step

My next forecasting question is whether calibration using recently completed observations can improve coverage during changing demand without making the upper estimates unnecessarily high. I would reserve further evaluation data before making those changes.

## Sources and evidence

[1] Treutlein, M., et al. FeederBW. Scientific Data 13, 1283 (2026). https://doi.org/10.1038/s41597-026-08152-9. Data v1.1: https://doi.org/10.5281/zenodo.19550073.

[2] R. Balouchi, U. Häger and W. H. Wellßow. Pseudo-Worst-Case Forecast with Neural Networks in Low Voltage Grids (2023). https://doi.org/10.1109/PowerTech55446.2023.10202768.

[3] My code, study design, scores and limitations are available at https://github.com/titoalsadany/gridsense/tree/main/results/independent_validation.
