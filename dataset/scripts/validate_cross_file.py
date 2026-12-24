import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent


def load_events():
    events = defaultdict(list)
    failures = Counter()
    corrective = Counter()
    errors = Counter()

    with (DATASET_DIR / "machine_events.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            serial = row["serial_number"]
            start = datetime.fromisoformat(row["start_timestamp"])
            end = datetime.fromisoformat(row["end_timestamp"])
            events[serial].append((start, end))
            key = (serial, start, end)

            if row["event_type"] == "FAILURE":
                failures[key] += 1
            elif row["event_type"] == "MAINTENANCE" and row["maintenance_type"] == "CORRECTIVE":
                corrective[key] += 1

    for key in failures.keys() | corrective.keys():
        if failures[key] != 1 or corrective[key] != 1:
            errors["failure_corrective_pair"] += abs(failures[key] - corrective[key])
            if failures[key] == corrective[key] and failures[key] != 1:
                errors["failure_corrective_pair"] += 1

    starts = {}
    ends = {}
    for serial, intervals in events.items():
        merged = []
        for start, end in sorted(intervals):
            if merged and start <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], end))
            else:
                merged.append((start, end))
        starts[serial] = [start for start, _ in merged]
        ends[serial] = [end for _, end in merged]

    return starts, ends, set(events), errors, sum(failures.values()), sum(corrective.values())


def validate():
    starts, ends, event_machines, errors, failures, corrective = load_events()
    telemetry_machines = set()
    examples = []
    rows = 0

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for line_number, row in enumerate(csv.DictReader(source), start=2):
            rows += 1
            serial = row["serial_number"]
            telemetry_machines.add(serial)
            timestamp = datetime.fromisoformat(row["timestamp"])
            index = bisect_right(starts.get(serial, []), timestamp) - 1
            if index >= 0 and timestamp < ends[serial][index]:
                errors["telemetry_during_event"] += 1
                if len(examples) < 5:
                    examples.append(f"line {line_number}: {serial} at {timestamp.isoformat()}")

    missing_in_telemetry = event_machines - telemetry_machines
    missing_in_events = telemetry_machines - event_machines
    errors["event_machine_without_telemetry"] += len(missing_in_telemetry)
    errors["telemetry_machine_without_events"] += len(missing_in_events)

    print(f"Telemetry: {rows:,} records; machines: {len(telemetry_machines)}")
    print(f"Events: {failures} failures; {corrective} corrective maintenance events")
    print(f"Cross-file consistency violations: {sum(errors.values())}")
    for reason, count in errors.items():
        if count:
            print(f"  {reason}: {count}")
    for example in examples:
        print(f"  example: {example}")
    print("Cross-file consistency validation:", "PASSED" if not sum(errors.values()) else "FAILED")
    return 0 if not sum(errors.values()) else 1


if __name__ == "__main__":
    raise SystemExit(validate())
