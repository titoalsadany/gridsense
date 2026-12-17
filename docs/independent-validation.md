# Independent feeder validation

The protocol was saved on 17 December 2026 before fitting the independent study. This public excerpt records the rules used for the completed evaluation. Read results/independent_validation/README.md for the findings.

## Question and scope

Does adding PWCF to a quantile tree improve upper active-power forecasting on additional German LV feeders? I will compare local models using 90 days of history. An independent feeder means a feeder whose forecast results have not informed model choices. Local fitting on its earlier readings is allowed. This tests a fixed local fitting procedure at additional sites. It does not test prediction without local measurements or transfer between operators.

## What the audit established

The saved 90-day comparison has a hybrid-minus-tree mean score difference of -0.12853. Removing feeder 016 changes it to +0.02055. The feeder stays in the main exploratory analysis. Its difference averaged over the two windows is -2.96105. Saved scores were read and checked without fitting models.

Feeder 016 has 1,051,498 minute records, no duplicate timestamps and no nonfinite power values. There are 99 incomplete quarter-hour bins over the full record. The July calibration and test periods are complete. The preceding fitting interval has 16 incomplete bins. Negative signed power occurs in 88,476 records. This is not sufficient evidence of a sensor fault or proof of a particular generation technology.

The calibration week has a 98th percentile of 24.95 kW. The following two test weeks have 49.55 kW, with maxima of 31.30 and 62.13 kW respectively. This supports investigating a change in the upper demand distribution. It does not identify a physical cause. I have not reconstructed the old fitted predictions, so I cannot attribute each loss contribution to a particular timestamp. Weather, customer activity, topology and equipment explanations remain unverified.

## Data already present

FeederBW has extracted feeders 002 through 021 and the previously used feeder 001 stored as bw.parquet. The local archive directory lists feeders 001 through 040. Feeders 022 through 040 are candidates for the reserved evaluation. Directory presence alone does not establish complete archive integrity. The final integrity result is saved separately. Demand values from these reserved feeders have not been opened by this audit.

WPuQ includes measured German household, heat pump and transformer data with built meter and weather tables. These measurements have already informed development, so they are supporting evidence. OPSD household imports from Konstanz are present as six processed series. These represent household demand and cannot substitute for measured feeders. SimBench supplies simulated networks and profiles. Those grids support electrical studies and cannot serve as independent measured validation. The local inventory includes derived screens, controls and checkpoints alongside source extracts. File counts must not be reported as independent sites or datasets.

No additional datasets were downloaded. The inventory describes local availability, not all German datasets published elsewhere. Raw WPuQ inputs remain unchanged.

## Frozen evaluation design

Reserve feeder IDs 022 through 040 before inspecting demand values. IDs 001 through 021 remain development data. If a candidate is corrupt or fails eligibility, report it and the reason. Do not replace it based on forecast performance. Nineteen candidates give at most 40 total FeederBW feeders including the earlier feeder 001. Claims about 60 feeders require additional data.

Use four 14-day UTC windows beginning 1 April, 1 July and 1 October 2024 and 1 January 2025. Verify calendar coverage before fitting. History lengths are 90 and 365 days. The primary comparison is hybrid versus tree at 90 days. Secondary comparisons are PWCF at 90 days and hybrid at 90 days versus tree at 365 days. Freeze the existing feature construction, quantile 0.98, 80 iterations, 15 leaves and seed 0. Retain the existing seven-day calibration and purge targets crossing fitting or calibration boundaries. Use only information available at each forecast origin. No adaptive calibration or model tuning is included in this evaluation.

Retain minute means only when all 15 readings are finite and timestamps unique. Reject duplicate timestamps instead of silently averaging. Require at least 1,000 common test origins per feeder-window, 250 fitting examples and 80 calibration examples per compared method. Construct identical eligible test origins across all compared methods and both budgets. Publish attrition by feeder, window and method. Missing data are not zeros and are not interpolated across gaps. Check UTC timing and define availability from the latest completed quarter-hour. The existing H=4 target uses an hour between interval starts, equivalent to 45 minutes after the latest input interval ends. State both conventions to avoid misleading lead-time claims.

## Analysis and decision

Compute scaled pinball loss using the existing definition, 100 times mean loss divided by mean absolute target power. First average paired differences across eligible seasons within each feeder, then give feeders equal weight. The feeder is the resampling unit. Use 5,000 paired feeder bootstrap resamples with seed 42, retaining all seasons within each draw. Also report seasonal effects because common weather can make different feeders dependent. The interval is conditional on this operator and these dates. No claim about independent operators follows.

Call a primary loss improvement supported only if the upper endpoint of the 95% paired interval is below zero. Otherwise report an inconclusive comparison. Report the mean, median, worst feeder-window and proportion of feeder-windows below 97% coverage, alongside the 98% target. The 97% figure is a reporting threshold selected for this protocol, not an equipment safety standard. Loss superiority alone does not authorize operational use. The 90-day versus 365-day comparison is secondary and descriptive. No minimum history or equivalence claim will be made from it.

Report all reserved candidates, failures and negative results. If model choices change after seeing results, label the revised study exploratory and obtain another independent evaluation for confirmation. More feeders from one operator do not establish national generalization.

## Verification before running

Save hashes of the protocol, inputs, code and environment. Verify archive CRC, source schema and ID consistency before extraction is accepted. Run timestamp and future-feature tests, recompute the existing summaries, then run one development-data smoke check. No fitting should begin until eligibility rules and this protocol are saved. The protocol is a local frozen plan, not an externally registered preregistration. Model training and new forecast results are subsequent work.


This public excerpt retains the study rules. The original complete local protocol and pre-run manifest are preserved locally. Public packaging changes module and data-folder names. No study models were refitted for publication.
