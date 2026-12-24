import csv
import math
from collections import Counter
from datetime import datetime
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
FILES = {
    "machine_telemetry.csv": {
        "serial_number": str,
        "machine_model": str,
        "timestamp": datetime.fromisoformat,
        "vibration": float,
        "temperature": float,
        "operating_hours": float,
        "motor_load": float,
        "coolant_pressure": float,
    },
    "machine_events.csv": {
        "event_id": int,
        "serial_number": str,
        "event_type": str,
        "failure_type": str,
        "start_timestamp": datetime.fromisoformat,
        "end_timestamp": datetime.fromisoformat,
        "maintenance_type": str,
    },
}


def validate(filename, fields):
    errors = Counter()
    examples = []
    row_count = 0
    path = DATASET_DIR / filename

    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != list(fields):
            raise ValueError(f"{filename}: unexpected column names or order")

        for line_number, row in enumerate(reader, start=2):
            row_count += 1
            for field, parser in fields.items():
                value = row[field]
                if value is None:
                    errors[field] += 1
                    if len(examples) < 5:
                        examples.append(f"line {line_number}, {field}: missing column")
                    continue
                if not value.strip():
                    if parser not in (str,):
                        errors[field] += 1
                        if len(examples) < 5:
                            examples.append(f"line {line_number}, {field}: empty value")
                    continue
                try:
                    parsed = parser(value)
                    if isinstance(parsed, float) and not math.isfinite(parsed):
                        raise ValueError("non-finite number")
                    if isinstance(parsed, datetime) and parsed.utcoffset() is None:
                        raise ValueError("timestamp has no timezone")
                except (TypeError, ValueError, OverflowError):
                    errors[field] += 1
                    if len(examples) < 5:
                        examples.append(f"line {line_number}, {field}: {value!r}")

    print(f"{filename}: {row_count:,} records; invalid typed values: {sum(errors.values())}")
    for field, count in errors.items():
        print(f"  {field}: {count}")
    for example in examples:
        print(f"  example: {example}")
    return sum(errors.values())


def main():
    total_errors = 0
    for filename, fields in FILES.items():
        total_errors += validate(filename, fields)
    print("Data type validation:", "PASSED" if total_errors == 0 else "FAILED")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
