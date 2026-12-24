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

Results above were verified using locally generated files with seed `42` and terminal output supplied by the project owner. Other seeds may produce different row counts.

## Next check — 1.4 Missing values

Run:

```bash
python dataset/scripts/validate_missing_values.py
```

This script verifies required telemetry and event fields and conditional empty fields: failures require `failure_type` and an empty `maintenance_type`; maintenance events require `maintenance_type` and an empty `failure_type`. **Status: pending local execution.**

## Remaining validation groups

- Data quality and integrity: missing values, duplicate keys, allowed ranges, temporal consistency, and cross-file relationships.
- Descriptive statistics and distributions.
- Sensor correlations and dependencies.
- Failure and maintenance patterns.
- Temporal degradation and maintenance recovery.
- Machine learning readiness.

Each completed check will be added to the table above with its result and reproduction command. The dataset has **not yet been fully validated or approved for ML experiments**.
