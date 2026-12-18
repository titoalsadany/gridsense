# Independent four-season feeder validation

I tested the fixed forecasting procedure on reserved FeederBW feeders 022–040. These feeders had not informed the earlier model choices. Each model fitted the feeder's own earlier readings. This evaluates the local fitting procedure at additional sites from one operator.

The primary comparison supports a lower average loss for the hybrid under the saved decision rule. The mean hybrid-minus-tree difference at 90 days is -0.1107, with a 95% paired feeder bootstrap interval of [-0.1789, -0.0403]. Negative values favour the hybrid. The hybrid has lower season-averaged loss on 15 of 19 eligible feeders.

## Data and exclusions

All 19 candidate feeders were audited across four 14-day windows starting 1 April, 1 July and 1 October 2024 and 1 January 2025. 8 of 76 periods failed the saved eligibility rules. The retained 68 periods contain 90,518 matched target intervals. 16 feeders contribute all four seasons. Each retained feeder has equal weight after averaging its eligible seasons. Missing seasons can affect representativeness.

Every period uses the same eligible targets across all six method/history combinations. Only complete minute-derived quarter-hours are used. Missing readings are not filled. Source files, frozen protocol, implementation, eligibility table and environment versions are recorded in [manifest.json](manifest.json). Individual forecasts remain outside the repository. Their hashes are in [prediction_manifest.json](prediction_manifest.json).

## Results

| History days | Method | Feeders | Periods | Scaled loss | Mean coverage | Median coverage | Worst coverage | Periods below 97% |
|---|---|---|---|---|---|---|---|---|
| 90 | PWCF | 19 | 68 | 2.6819 | 96.60% | 97.62% | 77.24% | 33.82% |
| 90 | hybrid | 19 | 68 | 2.2322 | 97.01% | 97.61% | 84.78% | 30.88% |
| 90 | tree | 19 | 68 | 2.3429 | 96.98% | 97.31% | 92.46% | 42.65% |
| 365 | PWCF | 19 | 68 | 2.6819 | 96.60% | 97.62% | 77.24% | 33.82% |
| 365 | hybrid | 19 | 68 | 2.1697 | 97.18% | 97.99% | 83.81% | 27.94% |
| 365 | tree | 19 | 68 | 2.1913 | 97.19% | 97.79% | 93.43% | 29.41% |

Loss and coverage answer different questions. Lower loss favours useful upper forecasts. Coverage measures how often measured active power stayed below the forecast. The goal is 98%. A low loss does not establish satisfactory coverage on each feeder. The worst period and fraction below 97% are reported to expose weak cases. The 97% threshold is descriptive and has no equipment safety meaning. Mean coverage gives equal weight to feeders. Median, worst and below-97% columns describe the retained feeder-seasons.

![Seasonal comparisons and coverage](seasonal_validation.png)

Seasonal comparisons and secondary results are in [paired.csv](paired.csv). Only the all-season hybrid-versus-tree comparison at 90 days is primary. Secondary comparisons do not establish equivalence or a minimum required history. All results, including exclusions, are retained in [eligibility.csv](eligibility.csv) and [scores.csv](scores.csv).

## Verification

The development smoke check reproduced six previously saved score rows on feeder 002 before fitting the reserved feeders. Tests cover duplicate timestamps, infinity masking, matched targets, chronology and future-feature isolation. The independent verifier recomputed every score and coverage value from saved individual forecasts with scikit-learn pinball loss and checked identical observations, target times, prediction hashes and eligibility counts. It checked 408 score rows across 68 periods. See [verification.json](verification.json).

## Interpretation and limits

The models and rules were fixed before this run. No parameters were tuned on these results. The four dates cover seasonal windows, with 14 days per season. They do not constitute a year-long evaluation. Feeders share an operator and may share weather and other conditions. Feeder resampling does not remove all geographic dependence. The interval describes this comparison under those assumptions and cannot establish generalization across Germany.

The target is signed active power, not equipment overload or the magnitude of reverse power flow. H=4 means one hour between quarter-hour interval starts, equivalent to 45 minutes after the latest input interval ends. Local observations update lags and PWCF during evaluation. Fitted tree weights and calibration remain fixed. This is a retrospective replay with observations available at their historical times.

The saved local protocol was hashed before the run. It was not externally registered. The earlier exploratory feeders and these reserved results should be distinguished when describing the evidence.

## Reproduce

Use the original project environment. The saved study already includes a manifest. With the matching external inputs available, run `python scripts/validation_smoke.py`, `python -m gridsense.independent_validation run`, `python scripts/verify_independent_validation.py`, and `python scripts/report_independent_validation.py`. The audit command `python -m gridsense.independent_validation audit` creates a manifest for a fresh study directory and refuses to overwrite an existing one. Preserve the reference outputs before running a reproduction, because the run command rewrites scores and local forecast files. Data remain in the external data directory. No datasets were downloaded for this run.

## Additional checks after the primary analysis

As a descriptive sensitivity check, removing any one feeder leaves the average 90-day hybrid-minus-tree difference negative, ranging from -0.1289 to -0.0949. Restricting the comparison to the 16 feeders with all four eligible seasons gives -0.1135. These checks were added after evaluation and are not additional primary tests. The findings are saved in descriptive_sensitivity.json.

The 90-day hybrid has 4.73% lower average loss than the 90-day tree. Its worst coverage is 84.78% on feeder 035 in January, compared with a worst coverage of 92.46% for the 90-day tree across the retained periods. The hybrid is below 97% in 21 of 68 periods. This is a material limitation despite the average loss improvement. The full-year tree has lower average loss than the 90-day hybrid. The secondary interval does not establish equivalence or a minimum history requirement.

After training, a verifier metadata label was corrected to distinguish 408 score groups from 543,108 individual forecast rows. The original pre-run manifest and verifier amendment are preserved locally. Public packaging provenance is recorded in publication_provenance.json. Forecasting, eligibility, calibration and statistical methods were unchanged. The source verifier checks the final implementation hashes and the saved measurements.


## Software test result

The complete suites were run with the existing optional Anschlussplaner source configured. Final counts are recorded below. Test logs remain local because they contain machine paths. These tests check software behaviour and do not remove the field validation limits described above.

The supplementary source check matched all 90,518 evaluation targets to the source measurements. The individual forecast archive contains 543,108 rows across six matched method/history combinations. No model settings were changed after inspecting the reserved results. These feeders have now been used for evaluation and should not be described as untouched data for future tuning.


## Dashboard and Power BI update verification

The updated original project passed all 337 tests. The final public package passed all 339 tests, including two extra checks for Git line-ending conversion. Each run emitted 108 warnings, including upstream dependency deprecations. The dashboard was checked with the independent and exploratory selectors, the worst-coverage shortcut, and an excluded period. All three Power BI pages were visually inspected. All six live DAX groups matched the Python score, coverage, worst-coverage and below-97% summaries within 1e-9. The source score snapshot matched after line-ending normalization. Public code and eligibility hashes also tolerate Git line-ending conversion. Raw meter-file hashes remain byte-exact. The figures and scores were not refitted for this update.
