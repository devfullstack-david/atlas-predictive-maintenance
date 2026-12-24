import csv
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent


def check_duplicates(filename, key_fields):
    seen = set()
    duplicates = 0
    examples = []
    records = 0

    with (DATASET_DIR / filename).open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if not set(key_fields).issubset(reader.fieldnames or []):
            raise ValueError(f"{filename}: missing key columns")

        for line_number, row in enumerate(reader, start=2):
            records += 1
            key = tuple(row[field] for field in key_fields)
            if key in seen:
                duplicates += 1
                if len(examples) < 5:
                    examples.append(f"line {line_number}: {key}")
            else:
                seen.add(key)

    print(f"{filename}: {records:,} records; duplicate keys: {duplicates}")
    for example in examples:
        print(f"  example: {example}")
    return duplicates


def main():
    total = check_duplicates(
        "machine_telemetry.csv", ("serial_number", "timestamp")
    )
    total += check_duplicates("machine_events.csv", ("event_id",))
    print("Duplicate key validation:", "PASSED" if total == 0 else "FAILED")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
