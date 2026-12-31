# Atlas Steelworks — Dataset specification

## Machine telemetry (machine_telemetry.csv)
One reading per machine every five minutes during operation. Single Brazilian plant; timestamps use São Paulo time (UTC-03:00), consistently across both files.

| Field | Definition |
|---|---|
| serial_number | Unique machine identifier: ATLAS-CM400-01 through 04, ATLAS-CM600-01 through 03, ATLAS-CM800HD-01 through 03. |
| machine_model | Atlas CM-400, Atlas CM-600, Atlas CM-800 HD. |
| timestamp | Date and time of reading. |
| vibration | Vibration velocity, mm/s RMS. |
| temperature | Motor housing temperature, °C. |
| operating_hours | Cumulative actual operating hours since installation; never reset after maintenance. |
| motor_load | Percentage of nominal motor load. |
| coolant_pressure | Coolant pressure in bar. |

## Synthetic value ranges

| Measurement | Normal / low | Attention / high | Critical / overload |
|---|---|---|---|
| Vibration (mm/s RMS) | 0.5–2.5 normal | >2.5–4.5 attention; >4.5–7 elevated | >7–15 |
| Temperature (°C) | 25–60 normal | >60–75 attention; >75–85 elevated | >85–100 |
| Motor load (%) | 0–30 low; >30–80 normal | >80–100 high | >100–120 overload |
| Coolant pressure (bar) | 0 off; >0 and <2 low; 2–5 normal | >5–7 elevated | >7–10 |

Initial operating hours: new machines 0–5,000; intermediate >5,000–15,000; older >15,000–30,000. The counter may exceed 30,000. Two eight-hour shifts Monday–Friday, up to 16 operating hours per day, excluding downtime and idle periods.

These ranges are simulation parameters, not certified equipment limits. Normal operating measurements should predominate. Motor load, temperature and vibration may correlate; overloads are uncommon and temporary. Coolant pressure may be zero when off. Failure signatures vary by model and machine; not every failure has a detectable precursor. No telemetry or operating-hour increments during downtime. Dataset validation for the seed-42 simulation is documented in the [Google Colab validation notebook](https://colab.research.google.com/drive/1BZKVrGYz0xhtkMa_vsYXmzFR0dxgHAc2?usp=sharing). The ranges and failure signatures are simulated assumptions, not certified physical limits.

## Machine events (machine_events.csv)

| Field | Definition |
|---|---|
| event_id | Unique sequential integer starting at 1. |
| serial_number | Same machine identifier as telemetry. |
| event_type | FAILURE or MAINTENANCE (target schema). |
| failure_type | One of the six categories below for failures; empty for maintenance. |
| start_timestamp | Event start date and time. |
| end_timestamp | Event end date and time; initial dataset contains completed events only. |
| maintenance_type | PREVENTIVE or CORRECTIVE for maintenance events; empty for failures. |

Failure categories: SPINDLE_FAILURE, TOOL_FAILURE, COOLING_SYSTEM_FAILURE, MOTOR_AXIS_FAILURE, LUBRICATION_FAILURE, OPERATOR_SETUP_ERROR. Operator setup errors may have no detectable sensor precursor.

## Integration and validation
Join by serial number and time. Use only information available before the prediction cutoff for model features. Validate unique telemetry keys (serial_number, timestamp), unique event IDs, matching serial numbers, consistent model mapping, valid timestamps and event end >= start, permitted categories and measurement ranges. The 12 completed dataset validation groups are documented in the [Google Colab validation notebook](https://colab.research.google.com/drive/1BZKVrGYz0xhtkMa_vsYXmzFR0dxgHAc2?usp=sharing); see [dataset_validation.md](dataset_validation.md) for the validation scope. ML-specific feature selection, labeling, leakage controls and cleaning choices are downstream responsibilities. Generated CSV files are local outputs and are excluded from Git; header-only templates are retained as `.csv.example` files.

## Approved simulation design

- Period: 2024-01-01 through 2026-12-22. Four existing machines start in 2024, three new machines in February 2025 and three in January 2026.
- Target failure frequency: 10–12 per machine-year. Failure mix: tool 30%, spindle 15%, cooling 20%, motor axis 10%, lubrication 15%, operator setup 10%.
- Corrective maintenance follows every failure. Preventive maintenance occurs every 450–550 effective operating hours, with partial degradation reduction. Operating hours never reset.
- Target event schema adds `maintenance_type` (PREVENTIVE or CORRECTIVE; blank for failures).
- Progressive precursor windows in operating hours: spindle 24–72, tool 2–16, cooling 4–24, motor axis 48–120, lubrication 16–72. Operator errors have no mandatory precursor.
- Progressive failure probabilities: spindle 90%, tool 70%, cooling 75%, motor axis 90%, lubrication 85%, operator setup 0%. Progressive intensity mix: light 25%, moderate 50%, severe 25%.
- Corrective recovery returns affected measurements predominantly to normal, with 15–60 minutes of stabilization.

## Implementation status

The generator is a single self-explanatory Python file without comments or external dependencies. Run `python dataset/generate_dataset.py --seed 42` from the repository root. It creates or overwrites `dataset/machine_telemetry.csv` and `dataset/machine_events.csv` locally. These outputs are ignored by `.gitignore`; repository templates are `dataset/machine_telemetry.csv.example` and `dataset/machine_events.csv.example`. A local execution using seed 42 reported 1,003,364 telemetry records, 628 events, and 233 failures. The seed-42 dataset has passed schema and integrity checks, and exploratory distribution, temporal and event consistency reviews have been completed. Version 1.0 is prepared for release; see the version section below for the dataset contract, limitations, and verification procedure. Model training and predictive performance are outside dataset release criteria.

## Dataset version 1.0

**Status:** Release preparation. The version identifies the synthetic dataset specification and the seed-42 reference generation. No Git release tag is implied by this documentation.

**Reference dataset:** 10 CNC machines across Atlas CM-400, CM-600 and CM-800 HD, observed from January 1, 2024 through December 22, 2026. With seed `42`, the generator produces 1,003,364 five-minute telemetry rows and 628 event records: 233 failures, 233 corrective maintenance events, and 162 preventive maintenance events. Both CSV files use São Paulo time (UTC-03:00).

**Validation:** The 12 approved validation groups covering schema, data integrity, sensor distributions and dependencies, failure and maintenance patterns, and pre-failure degradation have been completed in the [Google Colab validation notebook](https://colab.research.google.com/drive/1BZKVrGYz0xhtkMa_vsYXmzFR0dxgHAc2?usp=sharing). See [dataset_validation.md](dataset_validation.md) for the scope and reference outcomes. Post-maintenance recovery, precursor specificity and deterministic regeneration checks are outside the final notebook validation scope.

**Reproducibility:** Run `python dataset/generate_dataset.py --seed 42` from the repository root to regenerate the reference CSVs. This command overwrites the local output files. A separate deterministic hash-comparison validation is not part of the final validation scope.

**Known limitations:** The records are simulated, not actual industrial measurements or certified operating limits. Some sensor distributions share generator behavior across models; failure categories are imbalanced, not every failure includes a detectable precursor, and two CM-400 machines slightly exceed the intended annual failure-rate range. Rare zero-bar coolant-pressure and 120% motor-load readings are intentional simulated extremes. Failure and matching corrective maintenance rows can refer to the same downtime interval.

**Intended use:** The data can support classification, regression, time-series forecasting, and failure recurrence or survival analysis. Feature engineering, label design, leakage-safe evaluation, model quality and real-world applicability are responsibilities of downstream ML implementations and are not conditions for releasing the synthetic dataset. Generated CSV files are excluded from Git, so users reproduce them locally.

## Example machine learning problems

The following are potential downstream ML tasks supported by the synthetic telemetry and event history. They are examples for experimentation, **not** trained models, verified predictive capabilities, or requirements for the dataset v1.0 release.

| # | Problem | ML approach | Estimated difficulty |
| ---: | --- | --- | --- |
| 1 | Predict whether a machine will fail within a defined future operating-hour window | Binary classification | Medium |
| 2 | Predict the category of the next machine failure | Multiclass classification | High |
| 3 | Classify operational condition as normal, warning, or critical using explicitly derived labels | Multiclass classification | Low |
| 4 | Estimate remaining operating hours until the next failure | Regression | High |
| 5 | Estimate the duration of corrective maintenance downtime | Regression | Medium |
| 6 | Discover recurring operating patterns from sensor readings and rolling-window features | Clustering | Medium |
| 7 | Group similar degradation trajectories preceding failures | Clustering | High |
| 8 | Detect anomalous sensor readings and operating patterns | Anomaly detection | Medium |
| 9 | Forecast future sensor values and degradation trends | Time-series forecasting | High |
| 10 | Estimate time-to-failure risk and failure recurrence across machines | Survival / recurrent-event analysis | High |

**Implementation considerations:** Supervised targets, prediction horizons, and sensor-window features must be constructed from the telemetry and event files. Use only information available at each prediction timestamp and account for downtime, shift gaps, preventive maintenance, incomplete observation windows, and censored outcomes where appropriate. Machine condition labels derived directly from sensor thresholds primarily test reproduction of those rules, rather than independent predictive ability. The simulated event categories are imbalanced, and not every failure includes a progressive precursor. These examples do not establish model accuracy or generalization to real industrial equipment.
