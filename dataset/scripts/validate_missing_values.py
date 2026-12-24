import csv
from collections import Counter
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent

TELEMETRY_FIELDS = [
    "serial_number", "machine_model", "timestamp", "vibration",
    "temperature", "operating_hours", "motor_load", "coolant_pressure",
]
EVENT_FIELDS = [
    "event_id", "serial_number", "event_type", "failure_type",
    "start_timestamp", "end_timestamp", "maintenance_type",
]


def missing(value):
    return value is None or not value.strip()


def validate(filename, fields):
    errors = Counter()
    examples = []
    rows = 0

    with (DATASET_DIR / filename).open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != fields:
            raise ValueError(f"{filename}: unexpected columns")

        for line_number, row in enumerate(reader, start=2):
            rows += 1
            if filename == "machine_telemetry.csv":
                required = TELEMETRY_FIELDS
                empty = []
            else:
                event_type = row["event_type"]
                required = [
                    "event_id", "serial_number", "event_type",
                    "start_timestamp", "end_timestamp",
                ]
                empty = []
                if event_type == "FAILURE":
                    required.append("failure_type")
                    empty.append("maintenance_type")
                elif event_type == "MAINTENANCE":
                    required.append("maintenance_type")
                    empty.append("failure_type")
                else:
                    errors["invalid_event_type"] += 1
                    if len(examples) < 5:
                        examples.append(f"line {line_number}: unexpected event type {event_type!r}")

            for field in required:
                if missing(row[field]):
                    errors[f"missing_{field}"] += 1
                    if len(examples) < 5:
                        examples.append(f"line {line_number}: {field} is required")
            for field in empty:
                if not missing(row[field]):
                    errors[f"unexpected_{field}"] += 1
                    if len(examples) < 5:
                        examples.append(f"line {line_number}: {field} must be empty")

    print(f"{filename}: {rows:,} records; missing-value rule violations: {sum(errors.values())}")
    for rule, count in errors.items():
        print(f"  {rule}: {count}")
    for example in examples:
        print(f"  example: {example}")
    return sum(errors.values())


def main():
    total = validate("machine_telemetry.csv", TELEMETRY_FIELDS)
    total += validate("machine_events.csv", EVENT_FIELDS)
    print("Missing-value validation:", "PASSED" if total == 0 else "FAILED")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
