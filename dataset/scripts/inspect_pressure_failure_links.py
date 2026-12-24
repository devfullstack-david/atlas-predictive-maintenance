import csv
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent


def main():
    failures = defaultdict(list)
    with (DATASET_DIR / "machine_events.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["event_type"] == "FAILURE" and row["failure_type"] == "COOLING_SYSTEM_FAILURE":
                failures[row["serial_number"]].append(datetime.fromisoformat(row["start_timestamp"]))

    for machine in failures:
        failures[machine].sort()

    last_hours = {}
    failure_hours = {}
    zero_pressure = []
    next_index = defaultdict(int)

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            timestamp = datetime.fromisoformat(row["timestamp"])
            hours = float(row["operating_hours"])
            times = failures[machine]
            index = next_index[machine]

            while index < len(times) and times[index] <= timestamp:
                failure_hours[(machine, times[index])] = last_hours.get(machine)
                index += 1
            next_index[machine] = index

            if float(row["coolant_pressure"]) == 0.0:
                zero_pressure.append((machine, timestamp, hours))
            last_hours[machine] = hours

    for machine, times in failures.items():
        for timestamp in times[next_index[machine]:]:
            failure_hours[(machine, timestamp)] = last_hours.get(machine)

    summary = Counter()
    by_machine = defaultdict(Counter)
    examples = []

    for machine, timestamp, hours in zero_pressure:
        times = failures[machine]
        index = bisect_left(times, timestamp)
        if index == len(times):
            result = "no_later_cooling_failure"
            remaining = None
        else:
            prior_hours = failure_hours[(machine, times[index])]
            remaining = None if prior_hours is None else prior_hours - hours
            result = "within_24_operating_hours" if remaining is not None and 0 <= remaining <= 24 else "outside_24_operating_hours"

        summary[result] += 1
        by_machine[machine][result] += 1
        if len(examples) < 12:
            hours_text = "n/a" if remaining is None else f"{remaining:.2f}"
            examples.append(f"  {machine}, {timestamp.isoformat()}, operating hours until next cooling failure: {hours_text}")

    print(f"Zero coolant-pressure readings: {len(zero_pressure)}")
    print(f"Cooling-system failure events: {sum(map(len, failures.values()))}")
    for result in ("within_24_operating_hours", "outside_24_operating_hours", "no_later_cooling_failure"):
        print(f"{result}: {summary[result]}")
    print("By machine:")
    for machine, counts in sorted(by_machine.items()):
        print(f"  {machine}: {dict(counts)}")
    print("Examples:")
    for example in examples:
        print(example)
    print("Pressure/failure association: REVIEW REQUIRED")


if __name__ == "__main__":
    main()
