import csv
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
TIMEZONE = timezone(timedelta(hours=-3))
STARTS = {
    **{f"ATLAS-CM400-{i:02}": datetime(2024, 1, 1, 6, tzinfo=TIMEZONE) for i in range(1, 5)},
    **{f"ATLAS-CM600-{i:02}": datetime(2025, 2, 1, 6, tzinfo=TIMEZONE) for i in range(1, 4)},
    **{f"ATLAS-CM800HD-{i:02}": datetime(2026, 1, 1, 6, tzinfo=TIMEZONE) for i in range(1, 4)},
}
END = datetime(2026, 12, 23, tzinfo=TIMEZONE)
HOUR_INCREMENT = 1 / 12


def check(filename):
    errors = Counter()
    examples = []
    rows = 0
    previous = {}

    with (DATASET_DIR / filename).open(encoding="utf-8", newline="") as source:
        for line_number, row in enumerate(csv.DictReader(source), start=2):
            rows += 1

            def report(reason):
                errors[reason] += 1
                if len(examples) < 5:
                    examples.append(f"line {line_number}: {reason}")

            serial = row["serial_number"]
            if serial not in STARTS:
                report("unknown_machine")
                continue

            if filename == "machine_telemetry.csv":
                timestamp = datetime.fromisoformat(row["timestamp"])
                if timestamp.utcoffset() != timedelta(hours=-3):
                    report("timezone")
                if not STARTS[serial] <= timestamp < END:
                    report("simulation_period")
                if timestamp.weekday() >= 5 or not 6 <= timestamp.hour < 22:
                    report("operating_shift")
                if timestamp.minute % 5 or timestamp.second or timestamp.microsecond:
                    report("five_minute_grid")

                hours = float(row["operating_hours"])
                if serial in previous:
                    prior_time, prior_hours = previous[serial]
                    if timestamp <= prior_time:
                        report("timestamp_order")
                    if abs(hours - prior_hours - HOUR_INCREMENT) > 0.00001:
                        report("operating_hours_increment")
                previous[serial] = timestamp, hours
            else:
                start = datetime.fromisoformat(row["start_timestamp"])
                finish = datetime.fromisoformat(row["end_timestamp"])
                if start.utcoffset() != timedelta(hours=-3) or finish.utcoffset() != timedelta(hours=-3):
                    report("timezone")
                if not STARTS[serial] <= start < END or not start < finish < END:
                    report("event_interval")
                if start.weekday() >= 5 or not 6 <= start.hour < 22:
                    report("event_start_shift")
                if start.minute % 5 or start.second or start.microsecond:
                    report("event_start_grid")

    print(f"{filename}: {rows:,} records; temporal violations: {sum(errors.values())}")
    for reason, count in errors.items():
        print(f"  {reason}: {count}")
    for example in examples:
        print(f"  example: {example}")
    return sum(errors.values())


def main():
    total = check("machine_telemetry.csv") + check("machine_events.csv")
    print("Temporal consistency validation:", "PASSED" if total == 0 else "FAILED")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
