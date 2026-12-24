import argparse
import csv
import hashlib
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
GENERATOR = DATASET_DIR / "generate_dataset.py"
FILENAMES = ("machine_telemetry.csv", "machine_events.csv")
EXPECTED = {
    "machine_telemetry.csv": 1003364,
    "machine_events.csv": 628,
}
EXPECTED_HEADERS = {
    "machine_telemetry.csv": [
        "serial_number", "machine_model", "timestamp", "vibration",
        "temperature", "operating_hours", "motor_load", "coolant_pressure",
    ],
    "machine_events.csv": [
        "event_id", "serial_number", "event_type", "failure_type",
        "start_timestamp", "end_timestamp", "maintenance_type",
    ],
}


def inspect(path):
    checksum = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            checksum.update(chunk)

    counts = Counter()
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        if header != EXPECTED_HEADERS[path.name]:
            raise ValueError(f"Incorrect header in {path.name}: {header}")
        for row in reader:
            counts["rows"] += 1
            if len(row) != len(header):
                raise ValueError(f"Incorrect column count in {path.name}, row {counts['rows']}")
            if path.name == "machine_events.csv":
                counts[row[2]] += 1
                if row[2] == "MAINTENANCE":
                    counts[row[6]] += 1

    return checksum.hexdigest(), counts


def main():
    parser = argparse.ArgumentParser(description="Confirm dataset v1.0 seed-42 regeneration matches local CSV files.")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    local = {}
    for filename in FILENAMES:
        path = DATASET_DIR / filename
        if not path.is_file():
            raise FileNotFoundError(f"Missing local dataset: {path}. Run the generator first.")
        local[filename] = inspect(path)

    with tempfile.TemporaryDirectory(prefix="atlas-dataset-release-") as directory:
        print(f"Regenerating into a temporary directory with seed {args.seed} (local CSVs will not be changed).", flush=True)
        subprocess.run([
            sys.executable, str(GENERATOR), "--seed", str(args.seed),
            "--output-dir", directory,
        ], check=True)
        regenerated = {filename: inspect(Path(directory) / filename) for filename in FILENAMES}

    print("\nDATASET v1.0 — REPRODUCIBILITY AND RELEASE AUDIT")
    failed = []
    for filename in FILENAMES:
        local_hash, local_counts = local[filename]
        regenerated_hash, regenerated_counts = regenerated[filename]
        same = local_hash == regenerated_hash
        count_ok = local_counts["rows"] == EXPECTED[filename]
        print(f"\n{filename}")
        print(f"  Local rows: {local_counts['rows']:,}; expected rows for seed 42: {EXPECTED[filename]:,}")
        print(f"  SHA-256: {local_hash}")
        print(f"  Regenerated SHA-256: {regenerated_hash}")
        print(f"  Exact byte-for-byte match: {'PASS' if same else 'FAIL'}")
        print(f"  Expected row count: {'PASS' if count_ok else 'FAIL'}")
        if filename == "machine_events.csv":
            print(f"  Failure events: {local_counts['FAILURE']}; corrective: {local_counts['CORRECTIVE']}; preventive: {local_counts['PREVENTIVE']}")
            if (local_counts["FAILURE"], local_counts["CORRECTIVE"], local_counts["PREVENTIVE"]) != (233, 233, 162):
                failed.append("Unexpected event categories or counts")
        if not same:
            failed.append(f"{filename}: local and regenerated files differ")
        if not count_ok:
            failed.append(f"{filename}: unexpected row count")

    if args.seed != 42:
        failed.append("v1.0 reference audit requires seed 42")

    print("\nRelease readiness (reproducible local seed-42 dataset): " + ("FAIL" if failed else "PASS"))
    for issue in failed:
        print(f"  - {issue}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
