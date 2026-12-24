# Atlas Steelworks Synthetic CNC Dataset — v1.0 Release Checklist

Status: **release candidate; awaiting exact regeneration audit**.

## Dataset contract

- Generator: `dataset/generate_dataset.py`, Python standard library, reproducible seed `42`.
- Observation period: January 1, 2024 through December 22, 2026 (São Paulo local time, UTC-03:00).
- Machines: 10 Atlas CNC machines across CM-400, CM-600 and CM-800 HD.
- Telemetry: 1,003,364 five-minute operating readings, 8 columns.
- Events: 628 event rows, 7 columns; 233 failures, 233 corrective maintenances and 162 preventive maintenances.
- Six failure categories, with simulated type-dependent progressive precursors; not all failures have detectable precursors.
- Generated CSVs remain local and ignored by Git. Public repository contains generation, validation scripts, schema, and header-only examples.

## Scope of the v1.0 acceptance decision

Dataset v1.0 is a **synthetic simulation benchmark** for experimentation, not real machinery telemetry or a certified engineering safety dataset. Dataset acceptance checks schema integrity, event consistency, operating-hour/timestamp logic, sensor distributions, model/machine relationships, maintenance intervals, degradation and recovery plausibility, and repeatable seed-42 generation.

Training a model, reaching a specified prediction score, selecting features, mitigating class imbalance, obtaining holdout performance, and deploying alerts **are outside the dataset v1.0 acceptance criteria**. Downstream ML users must perform their own leakage-aware labeling, time-split evaluation, operational false-alert analysis and independent validation.

## Completed reviews

- Data integrity checks 1.1–1.8: passed.
- Distribution checks 2.1–2.10: reviewed.
- Sensor relationship checks 3.1–3.11: reviewed, including SVG visual review.
- Failure/maintenance checks 4.1–4.7: reviewed.
- Degradation/recovery checks 5.1–5.6: reviewed.
- ML-related dataset suitability diagnostics 6.1–6.14: reviewed as diagnostics, **not** as acceptance requirements for algorithmic performance.

See [dataset_validation.md](dataset_validation.md) for supporting observations and reproduction commands.

## Known limitations retained in v1.0

- Synthetic sensor signatures are generator-defined; real-world calibration and physical validity are not established.
- Some source-decile patterns and model means are similar because machines share generator rules.
- Machine-specific observed annual failure rates slightly exceed the 10–12 target for two CM-400 machines (12.10 and 12.44); this is a finite-sample observation, not a schema/integrity failure.
- Rare extremes include 44 zero-bar pressure samples during operating telemetry and 3 maximum motor-load readings (120%); zero-bar readings appeared within pre-failure cooling windows. The `coolant_pressure=0` specification must not be interpreted as proof the whole machine was off.
- Six failure types are imbalanced, some categories are represented by few independent events; not every failure includes a sensor precursor, especially operator setup errors.
- Threshold-based alerts evaluated on the inspected seed-42 data are exploratory and have substantial false-alarm burden; this does not invalidate the dataset as synthetic source material.
- Five-minute readings are temporally dependent. Failure/corrective event records may share a time interval by design; downstream users must deduplicate downtime intervals for some analyses.
- Public GitHub does not include the generated populated CSV files. Other seeds may produce different record counts/distributions.

## Final release gate

From the repository root, with local seed-42 CSVs present:

```bash
git pull
python dataset/scripts/validate_dataset_release.py
```

This creates regenerated CSVs only in a temporary directory, verifies headers and row/event counts, and compares SHA-256 hashes against the local originals without overwriting them. **Do not label v1.0 final or publish a v1.0 Git tag before this audit returns PASS and its results have been reviewed.**

When the audit passes, update this checklist to *Released*, record the SHA-256 checksums and the source commit, and create the release tag if appropriate.
