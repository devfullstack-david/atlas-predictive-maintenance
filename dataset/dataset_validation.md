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

Results above were verified using locally generated files with seed `42` and terminal output supplied by the project owner. Other seeds may produce different row counts.

## Next check — 1.7 Temporal consistency

Run:

```bash
python dataset/scripts/validate_temporal.py
```

Checks the simulation period, São Paulo UTC−03:00 offsets, weekday operating shifts, five-minute timestamp alignment, chronological telemetry order, operating-hour increments, and event start/end intervals. **Status: pending local execution.**

## Remaining validation groups

- Data quality and integrity: temporal consistency and cross-file relationships.
- Descriptive statistics and distributions.
- Sensor correlations and dependencies.
- Failure and maintenance patterns.
- Temporal degradation and maintenance recovery.
- Machine learning readiness.

Each completed check will be added to the table above with its result and reproduction command. The dataset has **not yet been fully validated or approved for ML experiments**.
