# Atlas Steelworks — Dataset validation report

## Purpose and scope

This is the living validation record for the synthetic predictive-maintenance dataset. Record **observed results**, the method and evidence used, acceptance criteria, discrepancies, and corrective actions. Update this file after each validation step. Do not treat a planned check or a generator's printed summary as proof that the corresponding data-quality test passed.

- **Source of truth for field definitions and simulation rules:** [dataset.md](dataset.md)
- **Generator:** [generate_dataset.py](generate_dataset.py)
- **Local data files:** `dataset/machine_telemetry.csv` and `dataset/machine_events.csv` (ignored by Git)
- **Reproduction command:** `python dataset/generate_dataset.py --seed 42`
- **Environment:** locally executed from VS Code; Python version and operating system not yet recorded
- **Validation status:** In progress; not yet approved for machine learning experiments

## Validation plan

| ID | Validation group | Status |
|---|---|---|
| 1 | Data quality and integrity | In progress |
| 2 | Descriptive statistics and distributions | Not started |
| 3 | Sensor correlations and dependencies | Not started |
| 4 | Failure and maintenance patterns | Not started |
| 5 | Temporal degradation and maintenance recovery | Not started |
| 6 | Machine learning readiness | Not started |

The existing Notion task **Validate and document dataset** consolidates the findings after all six validation groups have been reviewed.

## Execution baseline — 2026-12-23

The local generator run with seed `42` reported:

```text
Telemetry: 1003364; events: 628; failures: 233; categories: {'TOOL_FAILURE': 75, 'LUBRICATION_FAILURE': 30, 'COOLING_SYSTEM_FAILURE': 43, 'OPERATOR_SETUP_ERROR': 23, 'SPINDLE_FAILURE': 36, 'MOTOR_AXIS_FAILURE': 26}
```

| Metric | Reported value | Evidence |
|---|---:|---|
| Telemetry records | 1,003,364 | Generator terminal output |
| Total events | 628 | Generator terminal output |
| Failure events | 233 | Generator terminal output |
| Tool failures | 75 | Generator terminal output |
| Lubrication failures | 30 | Generator terminal output |
| Cooling-system failures | 43 | Generator terminal output |
| Operator setup errors | 23 | Generator terminal output |
| Spindle failures | 36 | Generator terminal output |
| Motor-axis failures | 26 | Generator terminal output |

**Evidence limitation:** These are reported generation totals, not yet independently reconciled with counted CSV rows. Derived figures and event relationships will be verified in later checks.

## 1. Data quality and integrity

### 1.1 CSV column names and order — PASSED

**Date:** 2026-12-23

**Method:** Read the first row of each locally generated CSV using Python's standard-library `csv.reader`. Compare field names and order against the schemas in `dataset.md`.

**Observed telemetry header:**

```text
['serial_number', 'machine_model', 'timestamp', 'vibration', 'temperature', 'operating_hours', 'motor_load', 'coolant_pressure']
```

**Observed events header:**

```text
['event_id', 'serial_number', 'event_type', 'failure_type', 'start_timestamp', 'end_timestamp', 'maintenance_type']
```

| File | Expected field count | Observed field count | Field names and order |
|---|---:|---:|---|
| `machine_telemetry.csv` | 8 | 8 | Match |
| `machine_events.csv` | 7 | 7 | Match |

**Result:** Both observed headers exactly match the dataset specification, including the `maintenance_type` event field. This check validates header names and ordering only; it does **not** validate row counts, row widths, field types, nulls, or the contents of the CSV files.

### 1.2 CSV row counts and field widths — PASSED

**Date:** 2026-12-23

**Method:** Independently count rows from each locally generated CSV using the standard-library `csv.reader`, subtracting one header row. Compare each result with the generator terminal summary for seed `42`.

| File | Expected data rows from generator | Independently counted data rows | Count result |
|---|---:|---:|---|
| `machine_telemetry.csv` | 1,003,364 | 1,003,364 | Passed |
| `machine_events.csv` | 628 | 628 | Passed |

**Evidence:** David supplied the terminal output of the CSV row-count command. Both counts match the previously reported generator totals exactly.

**Field-width verification:** A second local scan using `csv.reader` returned `invalid rows: 0` for both files (expected widths: 8 for telemetry, 7 for events). Therefore the observed files have the expected number of records and every data row has the required number of fields. This does not yet establish field-type correctness or absence of missing values.

**Result:** Validation 1.2 passed. Evidence: terminal output provided by David from the local dataset.

### Remaining integrity checks — NOT STARTED

| Check | Acceptance criterion | Status |
|---|---|---|
| 1.2 Row counts and row widths | Independently count data rows; every record has the expected number of columns | Passed |
| 1.3 Data types and required values | Parse numeric fields and timestamps; required values are present and valid | Not started |
| 1.4 Missing values | Missingness respects conditional event-field rules; no unexpected blanks | Not started |
| 1.5 Unique identifiers and duplicate readings | Unique `event_id` and unique (`serial_number`, `timestamp`) telemetry keys | Not started |
| 1.6 Permitted values and ranges | Sensor measurements, machine models, event types and failure categories conform to the specification | Not started |
| 1.7 Time and operating-hour consistency | Valid timestamps, ordered event intervals, appropriate operating calendar and nondecreasing machine hours | Not started |
| 1.8 Cross-file and maintenance consistency | Machine references agree, downtime excludes telemetry and corrective maintenance pairs with failures | Not started |

## 2. Descriptive statistics and distributions — NOT STARTED

Planned: count, mean, median, variance, standard deviation, selected percentiles, skewness, extreme values, and distribution plots by sensor, machine and model.

## 3. Sensor correlations and dependencies — NOT STARTED

Planned: Pearson and Spearman correlation matrices; cross-sensor relationships, machine/model differences and temporal dependence.

## 4. Failure and maintenance patterns — NOT STARTED

Planned: observed category mix versus simulation targets, failures per machine-year, inter-failure times, maintenance frequencies, durations and corrective pairing.

## 5. Temporal degradation and maintenance recovery — NOT STARTED

Planned: compare pre-failure sensor windows with normal operation; measure precursor detectability and post-maintenance recovery without future-data leakage.

## 6. Machine learning readiness — NOT STARTED

Planned: assess class imbalance, independent failure episodes, target definitions, label leakage, temporal evaluation design and sufficient predictive signal.

## Evidence and reporting conventions

- Every completed test must include its **method, observed result, expected result, assessment and limitations**.
- Quantitative claims should be reproducible from the ignored local CSVs and, where useful, a committed validation script.
- Add tables, formulas and plots when they clarify a finding. Store any committed chart images under `dataset/validation_assets/` and link them with relative Markdown paths. No charts have been created or verified yet.
- Update the associated Phase 1 Notion task after review. Do not mark the overall dataset validated until all required checks pass or deviations have been explicitly accepted.

## Next action

Run **1.3 Data types and required values**, validating numeric and timestamp parsing against the local CSVs.
