# Atlas Steelworks — Dataset Validation

Run commands from the repository root using the locally generated seed-42 CSVs. Every command below has the form `python dataset/scripts/<script>`. The listed results refer to the synthetic v1.0 reference dataset; exploratory statistics may vary with other seeds.

| Test | How to test | Expected result | Description |
|---|---|---|---|
| 1.1–1.2 CSV schema and size | `python dataset/scripts/validate_dataset_release.py` | 8 telemetry columns; 7 event columns; 1,003,364 telemetry rows and 628 events | Checks column names, row widths and reference dataset size. |
| 1.3 Data types | `python dataset/scripts/validate_data_types.py` | No invalid numeric values or timestamps | Checks value types and timestamp parsing. |
| 1.4 Missing values | `python dataset/scripts/validate_missing_values.py` | No missing-value rule violations | Checks mandatory and conditionally empty fields. |
| 1.5 Duplicate records | `python dataset/scripts/validate_duplicates.py` | No duplicate telemetry keys or event IDs | Checks uniqueness of row identifiers. |
| 1.6 Values and ranges | `python dataset/scripts/validate_ranges.py` | No invalid categories or sensor values | Checks enumerations and defined simulation bounds. |
| 1.7 Temporal integrity | `python dataset/scripts/validate_temporal.py` | No temporal inconsistencies | Checks ordering, shifts, dates and operating hours. |
| 1.8 Telemetry/event consistency | `python dataset/scripts/validate_cross_file.py` | No cross-file violations; 10 machines and matching corrective events | Checks machine references and downtime alignment. |
| 2.1 Sensor statistics | `python dataset/scripts/describe_sensors.py` | Measurements within the documented simulated ranges | Reports means, standard deviations and extrema. |
| 2.2 Percentiles | `python dataset/scripts/describe_sensor_percentiles.py` | Percentiles computed; rare boundary values identified | Checks the range and concentration of measurements. |
| 2.3 Boundary samples | `python dataset/scripts/inspect_sensor_boundaries.py` | 44 zero-pressure and 3 maximum-load readings | Examines unusual but allowed readings. |
| 2.4 Cooling-failure association | `python dataset/scripts/inspect_pressure_failure_links.py` | 44 zero-pressure readings in 24-hour pre-cooling-failure windows | Checks contextual consistency of pressure anomalies. |
| 2.5 Statistics by machine | `python dataset/scripts/describe_sensors_by_machine.py` | All 10 machines represented; plausible model variation | Compares sensor distributions across machines. |
| 2.6 Statistical outliers | `python dataset/scripts/describe_sensor_outliers.py` | IQR outlier rates calculated for four sensors | Characterizes distribution tails, not automatic errors. |
| 2.7 Operating bands | `python dataset/scripts/describe_sensor_bands.py` | Normal readings predominate; critical readings are rare | Checks frequencies against simulated sensor bands. |
| 2.8 Distribution shape | `python dataset/scripts/describe_sensor_distribution.py` | Skewness and kurtosis calculated for all sensors | Examines asymmetry and heavy tails. |
| 2.9 Distributions by model | `python dataset/scripts/describe_distribution_by_model.py` | Model-specific shape statistics produced | Checks variation in the tails across machine models. |
| 2.10 Sensor histograms | `python dataset/scripts/plot_sensor_histograms.py` | Four readable SVG histograms produced | Visualizes normalized sensor distributions by model. |
| 3.1 Overall correlation | `python dataset/scripts/validate_correlations.py` | Pearson and Spearman matrices produced without undefined values | Examines simultaneous sensor relationships. |
| 3.2 Correlations by model | `python dataset/scripts/validate_correlations_by_model.py` | Three model-level correlation matrices produced | Checks whether relationships differ by model. |
| 3.3 Correlations by machine | `python dataset/scripts/validate_correlations_by_machine.py` | Ten machine-level correlation reports produced | Checks individual-machine variability. |
| 3.4 Operating-hours correlation | `python dataset/scripts/validate_operating_hours_correlations.py` | Per-machine correlations computed; no strong global linear trend | Checks long-run associations with accumulated hours. |
| 3.5 Five-minute autocorrelation | `python dataset/scripts/validate_sensor_autocorrelation.py` | Positive autocorrelation; nonconsecutive gaps excluded | Checks short-term temporal persistence. |
| 3.6 Multiple-lag autocorrelation | `python dataset/scripts/validate_sensor_multilag_autocorrelation.py` | Correlations generally decline from 5 to 60 minutes | Checks temporal persistence at several horizons. |
| 3.7 Lagged cross-sensor correlation | `python dataset/scripts/validate_lagged_sensor_correlations.py` | 0–60-minute associations computed | Examines sensor relationships across time. |
| 3.8 Lag direction comparison | `python dataset/scripts/validate_lag_directionality.py` | Forward and reverse correlations reported | Examines temporal asymmetry without causal claims. |
| 3.9 Decile relationships | `python dataset/scripts/validate_nonlinear_sensor_associations.py` | Target means reported for ten source quantiles | Checks potential nonlinear association patterns. |
| 3.10 Deciles by model | `python dataset/scripts/validate_nonlinear_associations_by_model.py` | Model results use shared decile boundaries | Compares relationships across models consistently. |
| 3.11 Decile charts | `python dataset/scripts/plot_sensor_deciles_by_model.py` | Three readable SVG charts produced | Visually compares decile trends by machine model. |
| 4.1–4.7 Failures and maintenance | `python dataset/scripts/validate_phases_4_5_6.py` | 233 failures; 233 corrective and 162 preventive events; consistent intervals | Checks event mix, recurrence, duration and maintenance scheduling. |
| 5.1–5.3 Degradation and recovery | `python dataset/scripts/validate_phases_4_5_6.py` | No downtime telemetry; precursors and post-maintenance recovery observed | Checks simulated sensor behavior around failures and interventions. |
| 5.4–5.6 Precursor specificity | `python dataset/scripts/validate_phases_5_6_followup.py` | Alert rates and model-level recovery statistics produced | Checks precursor coverage and normal-operation control windows. |
| 6.1–6.9 Dataset labeling audit | `python dataset/scripts/validate_phases_5_6_followup.py` | Zero invalid positive/negative segment assignments | Checks illustrative event-aware labels and chronological splits. |
| 6.10–6.13 Reference alerts | `python dataset/scripts/validate_ml_rule_baseline.py` | Confusion matrices and episode coverage produced | Provides an optional fixed-rule baseline, not a trained model. |
| 6.14 Alert episode diagnostics | `python dataset/scripts/validate_ml_alert_episodes.py` | Lead time and cooldown-adjusted false alerts reported | Evaluates the illustrative rule at episode level. |
| Release reproducibility | `python dataset/scripts/validate_dataset_release.py` | PASS; byte-identical seed-42 CSV regeneration and expected event counts | Checks deterministic regeneration without overwriting local files. |

## Dataset purpose

The synthetic Atlas Steelworks dataset represents CNC machine telemetry, failures and preventive/corrective maintenance. It supports **classification** (failure occurrence and failure type), **regression** (time remaining until failure), **time-series forecasting** (sensor trends and degradation), and **recurrence or survival analysis** (time between failures). These are potential machine-learning problems, not claims of proven predictive performance.
