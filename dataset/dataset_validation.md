# Atlas Steelworks — Dataset Validation

This document records completed validations and provides reproducible commands for users of the dataset. See [dataset.md](dataset.md) for field definitions and simulation assumptions. Run commands from the repository root after generating the local CSV files:

```bash
python dataset/generate_dataset.py --seed 42
```

The generated CSV files are ignored by Git. Validation scripts are organized by check under [scripts/](scripts/) and use the Python standard library.

## Completed checks

| ID | Validation | Result | How to reproduce |
|---|---|---|---|
| 1.1 | CSV headers and column order | Passed: telemetry has 8 fields; events has 7, matching the specification | Inspect each CSV's first row with `csv.reader` and compare with [dataset.md](dataset.md) |
| 1.2 | Data row counts and column widths | Passed: 1,003,364 telemetry rows and 628 event rows; zero rows with an incorrect number of columns | Count rows using `csv.reader` (excluding header) and check `len(row) == 8` for telemetry and `len(row) == 7` for events |
| 1.3 | Numeric and timestamp types | Passed: 0 invalid typed values in 1,003,364 telemetry rows and 628 event rows | `python dataset/scripts/validate_data_types.py` |
| 1.4 | Required and conditional missing values | Passed: 0 missing-value rule violations in either CSV | `python dataset/scripts/validate_missing_values.py` |
| 1.5 | Duplicate telemetry keys and event IDs | Passed: 0 duplicate keys in either CSV | `python dataset/scripts/validate_duplicates.py` |
| 1.6 | Allowed values and ranges | Passed: 0 invalid values in 1,003,364 telemetry and 628 event records | `python dataset/scripts/validate_ranges.py` |
| 1.7 | Temporal consistency | Passed: 0 temporal violations in 1,003,364 telemetry and 628 event records | `python dataset/scripts/validate_temporal.py` |
| 1.8 | Cross-file consistency | Passed: 10 machines, 233 failures, 233 corrective maintenance records, 0 violations | `python dataset/scripts/validate_cross_file.py` |
| 2.1 | Basic sensor descriptive statistics | Reviewed: all four means within normal operating ranges; minima and maxima within specifications; investigate 120% motor load and 0 bar pressure | `python dataset/scripts/describe_sensors.py` |
| 2.2 | Sensor percentiles and bounds | Reviewed: P1/P5/P25/P50/P75/P95/P99 computed for all four sensors; 3 readings at motor load 120% and 44 readings at coolant pressure 0 bar require follow-up | `python dataset/scripts/describe_sensor_percentiles.py` |
| 2.3 | Sensor boundary occurrence review | Reviewed: 44 zero-pressure readings across 3 machines and 3 maximum-load readings across 2 machines | `python dataset/scripts/inspect_sensor_boundaries.py` |
| 2.4 | Zero-pressure association with cooling failures | Reviewed: all 44 zero-pressure readings precede a cooling-system failure within 24 operating hours; episode coverage and predictive usefulness remain unverified | `python dataset/scripts/inspect_pressure_failure_links.py` |
| 2.5 | Model and machine sensor statistics | Reviewed: all 10 machines across 3 models; sensor means are similar across models, with machine-level differences in variability | `python dataset/scripts/describe_sensors_by_machine.py` |
| 2.6 | IQR outlier distribution | Reviewed: outliers are 4.822% vibration, 6.439% temperature, 1.193% motor load, and 0.938% coolant pressure; unusual readings are not automatically errors | `python dataset/scripts/describe_sensor_outliers.py` |
| 2.7 | Sensor operating-band frequencies | Passed: normal readings predominate (vibration 95.846%, temperature 99.338%, motor load 98.941%, coolant pressure 99.866%); critical readings remain rare | `python dataset/scripts/describe_sensor_bands.py` |
| 2.8 | Overall sensor distribution shape | Reviewed: skewness/excess kurtosis: vibration 4.580/32.168, temperature 1.442/13.273, motor load 0.251/0.688, coolant pressure -0.125/6.476 | `python dataset/scripts/describe_sensor_distribution.py` |
| 2.9 | Sensor distribution shapes by model | Reviewed: vibration is strongly right-skewed across all three models; CM-800 HD temperature has the highest model-level skewness (2.207); coolant pressure tail differs by model | `python dataset/scripts/describe_distribution_by_model.py` |
| 2.10 | Visual sensor histograms by model | Passed after chart-axis correction: four SVG charts reviewed; normalized model curves overlap substantially, with vibration and temperature showing upper tails | `python dataset/scripts/plot_sensor_histograms.py` (outputs local SVG files to `dataset/validation_charts/`) |
| 3.1 | Overall sensor Pearson and Spearman correlations | Reviewed: positive moderate associations for vibration–temperature (Pearson 0.5726), temperature–motor load (Pearson 0.5513, Spearman 0.5988); pressure generally weakly correlated; no near-perfect pairwise correlations | `python dataset/scripts/validate_correlations.py` |
| 3.2 | Per-model Pearson and Spearman correlations | Reviewed: all three models show positive, broadly stable sensor associations; highest between-model Pearson spread is 0.0638 for vibration–temperature; no near-perfect correlations | `python dataset/scripts/validate_correlations_by_model.py` |
| 3.3 | Per-machine Pearson and Spearman correlations | Reviewed: all 10 machines have positive pairwise associations; vibration–temperature Pearson ranges 0.4754–0.7051 while its Spearman ranges 0.3011–0.3975 | `python dataset/scripts/validate_correlations_by_machine.py` |
| 3.4 | Operating hours versus sensors by machine | Reviewed: Pearson correlations near zero for all four sensors across the 10 machines (absolute value at most 0.0777), with no substantial global linear trend | `python dataset/scripts/validate_operating_hours_correlations.py` |
| 3.5 | Lag-1 sensor autocorrelation by machine | Reviewed: across 10 machines, 5-minute Pearson autocorrelation ranges: vibration 0.8099–0.8919, temperature 0.6284–0.8023, motor load 0.3534–0.4091, coolant pressure 0.1845–0.3333; nonconsecutive gaps excluded | `python dataset/scripts/validate_sensor_autocorrelation.py` |
| 3.6 | Multi-lag sensor autocorrelation | Reviewed: autocorrelation declines monotonically from 5 to 60 minutes for all four sensors on all 10 machines; 60-minute ranges: vibration 0.6982–0.8368, temperature 0.3202–0.6702, motor load 0.1102–0.1842, coolant pressure 0.0240–0.1968 | `python dataset/scripts/validate_sensor_multilag_autocorrelation.py` |
| 3.7 | Cross-sensor lagged Pearson correlations | Reviewed: motor-load→temperature falls from 0.5513 (0m) to 0.2456 (60m); vibration→temperature stays near 0.57; pressure→temperature falls from 0.0921 to 0.0114. Correlations are associative, not causal | `python dataset/scripts/validate_lagged_sensor_correlations.py` |
| 3.8 | Forward versus reverse lagged correlations | Reviewed: strongest directional difference at 60m for vibration→temperature versus temperature→vibration (+0.0874); motor load→temperature +0.0318 at 60m; no causal conclusion | `python dataset/scripts/validate_lag_directionality.py` |
| 3.9 | Nonlinear sensor associations by source decile | Reviewed: temperature mean increases across vibration, motor-load, and coolant-pressure deciles; first-to-last temperature means are 42.998→49.115 °C, 41.784→48.776 °C, and 43.916→45.177 °C, respectively. Stronger top-decile rise alone does not establish nonlinearity | `python dataset/scripts/validate_nonlinear_sensor_associations.py` |
| 3.10 | Source decile associations by machine model | Reviewed: all models show rising mean temperature across shared sensor deciles; in the top vibration decile, temperature is 48.566 °C (CM-400), 49.660 °C (CM-600), 49.945 °C (CM-800 HD). Unequal decile widths prevent concluding nonlinearity from these means alone | `python dataset/scripts/validate_nonlinear_associations_by_model.py` |
| 3.11 | Decile-association visualization across models | Passed visual review of three local SVG charts: model trends largely overlap for early/middle deciles, with clearer top-decile separation for vibration/load; minor axis-caption overlap does not affect interpretation | `python dataset/scripts/plot_sensor_deciles_by_model.py` (three local SVG charts in `dataset/validation_charts/`) |

| 4.1–4.3 | Failure proportions and machine/year rates | Reviewed: 233 failures; largest category mix delta +2.19 percentage points (tool); individual calendar-year rates 10.27–12.44 vs 10–12 target; two CM-400 machines slightly above target | `python dataset/scripts/validate_phases_4_5_6.py` (Phase 4) |
| 4.4–4.7 | Failure recurrence and maintenance patterns | Reviewed: 233 corrective/162 preventive interventions; 0 unmatched corrective pairs; 152 preventive intervals average 501.66 operating hours (450.08–549.58); failure start-spacing and durations reported by model/type | Same command (Phase 4) |
| 5.1–5.2 | Downtime and precursor patterns | Reviewed: 0 readings within downtime; 223/233 failures eligible for 2h vs 24–48h baseline; 169/223 eligible episodes flagged under exploratory thresholds, including 4/21 operator errors. Category-specific patterns observed, but specificity and model-level comparisons pending | Same command (Phase 5) |
| 5.3 | Maintenance recovery | Reviewed: 233 corrective and 162 preventive events; early post-corrective mean vibration -1.881 mm/s and temperature -8.699 °C versus final 2 pre-event operating hours; preventive effects are smaller. Recovery significance and baseline comparison pending | Same command (Phase 5) |
| 6.1–6.4 | Preliminary ML labeling and temporal split | Diagnostic only: 65,862 rows labeled positive around 233 failures under provisional 24-operating-hour horizon; train/validation/test positive shares 6.55%/6.53%/6.80%. Per-machine 70/15/15 splits have mismatched calendar cutoffs; label censoring/intervening-maintenance handling not yet leakage-safe | Same command (Phase 6) |
| 6.5 | ML readiness decision | NOT APPROVED: address event-aware labeling, censoring at preventive/corrective stops, common chronological cutoffs and episode/split boundary purging; then measure class-wise and episode-level performance on an untouched holdout. Descriptive class differences alone are insufficient | Same command (Phase 6); follow-up checks required |

| 5.4–5.6 | Precursor coverage, control-window alerts, recovery by model | Reviewed: 223 eligible failure episodes; exploratory flag rates vary by type and model; 182/2,158 sampled normal control windows flagged (8.43%, range 7.45–10.25% by model). Post-corrective vibration and temperature reductions occur in all models. These are descriptive flags, not validated predictive specificity | `python dataset/scripts/validate_phases_5_6_followup.py` (Phase 5) |
| 6.6–6.9 | Event-aware labels and global chronological split | Reviewed: 65,631 positive readings, common cutoffs 2026-06-01/2026-09-01 UTC, 24-operating-hour embargo; 169/30/34 failure episodes in train/validation/test; audit reported 0 positives tied to preventive stops, 0 negatives with insufficient segment exposure, 0 out-of-segment assignments. No predictive benchmark yet | `python dataset/scripts/validate_phases_5_6_followup.py` (Phase 6) |

| 6.10–6.13 | Hourly fixed-threshold alert baseline | Reviewed: test TP 332, FP 984, FN 385, TN 8,568; precision 25.23%, recall 46.30%, false-positive rate 10.30%. At least one timely alert for 30/34 test failure episodes. Thresholds were already explored on the same seed; not an untouched holdout or trained ML model | `python dataset/scripts/validate_ml_rule_baseline.py` |

| 6.14 | Episode-level alert burden and first-alert lead time | Reviewed: test detected 30/34 failure episodes (30/33 with eligible checks), first timely alert lead mean 16.11 and median 17.67 operating hours; 984 false-alert checks collapsed into 263 occurrences with 24-operating-hour cooldown, or 27.53 per 1,000 negative sampled operating hours. Exploratory previously examined thresholds; not untouched holdout | `python dataset/scripts/validate_ml_alert_episodes.py` |

Results above were verified using locally generated files with seed `42` and terminal output supplied by the project owner. Other seeds may produce different row counts.

## Data quality and integrity — PASSED

All eight checks (1.1–1.8) passed on the locally generated dataset using seed `42`. This confirms the checks listed above, not statistical representativeness or ML suitability.

## Remaining validation groups

- Descriptive statistics and distributions: 2.1–2.10 reviewed. Histogram visualization passed after y-axis correction; extreme tails and predictive adequacy remain for later temporal and ML-readiness validations. Final task review remains open.
- Sensor correlations and dependencies: 3.1–3.11 reviewed, including the three model-decile SVG charts. Exploratory correlation/dependency validation is complete; causal, nonlinear, and failure-predictive claims are not established. Task review and final project approval remain separate.
- Failure and maintenance patterns: exploratory checks reviewed (4.1–4.7); rates and maintenance intervals are broadly consistent with targets, with two individual annual rates slightly above the range.
- Temporal degradation and maintenance recovery: 5.1–5.6 reviewed; exploratory precursor/recovery checks completed. Control-window alerts are descriptive and do not establish production false-alarm rates.
- Machine learning readiness: 6.1–6.14 reviewed. Fixed-rule test precision 25.23%, recall 46.30%, FPR 10.30%; 30/34 failure episodes detected, mean first-alert lead 16.11 operating hours, but 27.53 cooldown-collapsed false alert occurrences per 1,000 negative sampled operating hours. Final ML benchmark protocol, leakage audits and independent experiment evaluation remain pending.

The fixed-threshold sequence (6.10–6.14) is complete as an exploratory baseline, not a trained ML model or untouched holdout result. Next: define and audit leak-safe model training/evaluation protocol, train only on past data and compare precision, recall and episode-level alarm burden on held-out periods/seeds.

To reproduce the initial reports for all three groups in one run: `python dataset/scripts/validate_phases_4_5_6.py`. It prints separate Phase 4, 5, and 6 sections and does not certify their results automatically. Completed checks will be added to the table above only after local execution and review. The dataset has **not yet been fully validated or approved for ML experiments**.
