# GridSense research documents

Mohamed Khaled

The [two-page summary](research_summary.pdf) gives the research question, independent feeder comparison and coverage problem. The [full report](final_research_report.pdf) explains the earlier gradient boosting and neural experiments, the two hybrid approaches, fitting and evaluation, results and limitations.

Editable versions are available as [summary text](research_summary.md) and [report text](final_research_report.md). The [report figure](seasonal_results.png) is generated from the saved results. The [independent study tables](../../results/independent_validation/README.md) remain the detailed numerical evidence.

I distinguish reusing trained neural weights from fitting a local model for each feeder, season and history budget. Ninety and 365 days describe the available history, including calibration and feature context. The independent study uses the fitted models on the following 14-day windows with fixed weights.
