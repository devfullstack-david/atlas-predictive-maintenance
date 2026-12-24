import csv
from collections import Counter
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
MACHINES = {
    **{f"ATLAS-CM400-{i:02}": "Atlas CM-400" for i in range(1, 5)},
    **{f"ATLAS-CM600-{i:02}": "Atlas CM-600" for i in range(1, 4)},
    **{f"ATLAS-CM800HD-{i:02}": "Atlas CM-800 HD" for i in range(1, 4)},
}
LIMITS = {
    "vibration": (0.5, 15),
    "temperature": (25, 100),
    "motor_load": (0, 120),
    "coolant_pressure": (0, 10),
}
FAILURE_TYPES = {
    "SPINDLE_FAILURE",
    "TOOL_FAILURE",
    "COOLING_SYSTEM_FAILURE",
    "MOTOR_AXIS_FAILURE",
    "LUBRICATION_FAILURE",
    "OPERATOR_SETUP_ERROR",
}


def check(filename):
    errors = Counter()
    examples = []
    rows = 0

    with (DATASET_DIR / filename).open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        for line, row in enumerate(reader, start=2):
            rows += 1

            def report(field):
                errors[field] += 1
                if len(examples) < 5:
                    examples.append(f"line {line}: {field}")

            if row["serial_number"] not in MACHINES:
                report("serial_number")

            if filename == "machine_telemetry.csv":
                if row["machine_model"] != MACHINES.get(row["serial_number"]):
                    report("machine_model")
                for field, (minimum, maximum) in LIMITS.items():
                    value = float(row[field])
                    if not minimum <= value <= maximum:
                        report(field)
                if float(row["operating_hours"]) < 0:
                    report("operating_hours")
            else:
                if int(row["event_id"]) < 1:
                    report("event_id")
                if row["event_type"] == "FAILURE":
                    if row["failure_type"] not in FAILURE_TYPES:
                        report("failure_type")
                    if row["maintenance_type"]:
                        report("maintenance_type")
                elif row["event_type"] == "MAINTENANCE":
                    if row["failure_type"]:
                        report("failure_type")
                    if row["maintenance_type"] not in {"PREVENTIVE", "CORRECTIVE"}:
                        report("maintenance_type")
                else:
                    report("event_type")

    print(f"{filename}: {rows:,} records; invalid values: {sum(errors.values())}")
    for field, count in errors.items():
        print(f"  {field}: {count}")
    for example in examples:
        print(f"  example: {example}")
    return sum(errors.values())


def main():
    total = check("machine_telemetry.csv") + check("machine_events.csv")
    print("Allowed values and ranges validation:", "PASSED" if total == 0 else "FAILED")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
