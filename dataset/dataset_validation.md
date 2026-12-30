# Atlas Steelworks — Dataset Validation

The 15 consolidated dataset validation groups below are the approved scope for the planned Google Colab notebook. Reference outcomes apply to the seed-42 simulation. Checks marked as migrated are documented in the Google Colab notebook. For remaining checks, run the listed scripts from the repository root as `python dataset/scripts/<script_name>.py`. Multiple groups may share a script. ML-specific labeling, splitting and model/alert evaluation are outside this validation scope.

| ID | Validation | Importance | Scripts | Expected result / review criterion |
|---|---|---|---|---|
| 01 | CSV schema, structure and data types | Critical | Migrated to Google Colab (shared release check retained under 15) | 8 telemetry fields, 7 event fields, valid types and timestamps; reference counts 1,003,364 and 628. |
| 02 | Missing values and duplicate records | Critical | `validate_missing_values.py`, `validate_duplicates.py` | Zero missing-value rule violations or duplicate keys. |
| 03 | Allowed values and sensor ranges | Critical | `validate_ranges.py` | Zero invalid categories or out-of-range measurements. |
| 04 | Temporal integrity | Critical | `validate_temporal.py` | Valid dates, shifts, five-minute alignment and operating-hours progression. |
| 05 | Telemetry, event and maintenance consistency | Critical | `validate_cross_file.py` | Matching machine references and corrective events; no telemetry during downtime. |
| 06 | Descriptive statistics and sensor distributions | Critical | `describe_sensors.py`, `describe_sensor_percentiles.py`, `describe_sensors_by_machine.py`, `describe_sensor_outliers.py`, `describe_sensor_bands.py`, `plot_sensor_histograms.py` | Review summary statistics, percentiles, model/machine distributions, IQR tails, operating bands and histograms. |
| 07 | Sensor correlations | Critical | `validate_correlations.py`, `validate_correlations_by_model.py` | Review overall and model-level Pearson and Spearman relationships. |
| 08 | Temporal sensor dependencies | High | `validate_sensor_multilag_autocorrelation.py`, `validate_lagged_sensor_correlations.py` | Review 5–60 minute autocorrelation and cross-sensor lagged associations within continuous sessions. |
| 09 | Failure frequency, distribution and recurrence | Critical | `validate_failure_maintenance_patterns.py` | Reference: 233 failures, 233 corrective and 162 preventive events; review category mix and annual machine/model rates. |
| 10 | Failure and maintenance duration | High | `validate_failure_maintenance_patterns.py` | Review failure and maintenance durations against simulation assumptions. |
| 11 | Preventive maintenance intervals | Critical | `validate_failure_maintenance_patterns.py` | Reference: mean 501.66 operating hours; range 450.08–549.58. |
| 12 | Pre-failure degradation and precursor coverage | Critical | `validate_failure_maintenance_patterns.py`, `validate_precursor_recovery.py`, `inspect_pressure_failure_links.py` | Review pre-failure sensor shifts, coverage by type/model and contextual zero-pressure readings. |
| 13 | Post-maintenance recovery | Critical | `validate_failure_maintenance_patterns.py`, `validate_precursor_recovery.py` | Review pre/post sensor differences overall and by model. |
| 14 | Precursor specificity and normal-operation windows | Critical | `validate_precursor_recovery.py` | Compare exploratory precursor alerts with sampled normal-operation controls; not a predictive performance test. |
| 15 | Deterministic dataset generation | Critical | `validate_dataset_release.py` | Byte-identical seed-42 regeneration and expected record counts without overwriting local CSVs. |

## Dataset purpose

The synthetic Atlas Steelworks dataset represents CNC machine telemetry, failures and preventive/corrective maintenance. It supports **classification** (failure occurrence and failure type), **regression** (time remaining until failure), **time-series forecasting** (sensor trends and degradation), and **recurrence or survival analysis** (time between failures). These are potential machine-learning problems, not claims of proven predictive performance.
