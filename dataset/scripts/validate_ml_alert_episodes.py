import csv
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
THRESHOLDS = {"vibration": 0.5, "temperature": 3.0, "motor_load": 8.0, "coolant_pressure": 0.5}
CUTOFFS = (
    datetime(2026, 6, 1, tzinfo=timezone.utc).timestamp(),
    datetime(2026, 9, 1, tzinfo=timezone.utc).timestamp(),
)
HORIZON_HOURS = 24
EMBARGO_HOURS = 24
SAMPLE_EVERY = 12


def load():
    machines = {}
    with (DATASET_DIR / "machine_telemetry.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            if machine not in machines:
                machines[machine] = {
                    "model": row["machine_model"],
                    "time": array("d"),
                    "hours": array("d"),
                    **{sensor: array("d") for sensor in SENSORS},
                }
            data = machines[machine]
            data["time"].append(datetime.fromisoformat(row["timestamp"]).timestamp())
            data["hours"].append(float(row["operating_hours"]))
            for sensor in SENSORS:
                data[sensor].append(float(row[sensor]))

    intervals = defaultdict(dict)
    with (DATASET_DIR / "machine_events.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            start = datetime.fromisoformat(row["start_timestamp"]).timestamp()
            end = datetime.fromisoformat(row["end_timestamp"]).timestamp()
            key = (start, end)
            if key not in intervals[machine]:
                intervals[machine][key] = {"start": start, "end": end, "failure": ""}
            if row["event_type"] == "FAILURE":
                intervals[machine][key]["failure"] = row["failure_type"]

    events = {machine: sorted(group.values(), key=lambda event: event["start"])
              for machine, group in intervals.items()}
    return machines, events


def average(values, first, last):
    return sum(values[first:last]) / (last - first)


def alert(data, index, beginning):
    hours = data["hours"]
    current = hours[index]
    baseline_first = bisect_left(hours, current - 48, beginning, index)
    baseline_last = bisect_left(hours, current - 24, beginning, index)
    recent_first = bisect_left(hours, current - 2, beginning, index)
    if baseline_last - baseline_first < 24 or index - recent_first < 12:
        return None
    return any(
        abs(
            average(data[sensor], recent_first, index)
            - average(data[sensor], baseline_first, baseline_last)
        ) >= THRESHOLDS[sensor]
        for sensor in SENSORS
    )


def split_of(timestamp):
    if timestamp < CUTOFFS[0]:
        return "train"
    if timestamp < CUTOFFS[1]:
        return "validation"
    return "test"


def print_results(group, episodes, leads, false_alarms, exposure, samples):
    value = episodes[group]
    lead_times = leads[group]
    print(f"\n{group}:")
    print(f"  Failure episodes: {value['total']}, eligible: {value['eligible']}, "
          f"detected: {value['detected']}, no eligible checks: {value['total'] - value['eligible']}")
    print(f"  True-alert checks within 24h: {samples[group]['true']:,}, "
          f"false-alert checks: {samples[group]['false']:,}")
    print(f"  False alert occurrences (24-operating-hour cooldown): {false_alarms[group]:,}")
    print(f"  Negative evaluated exposure: {exposure[group]:,.1f} operating h "
          f"(sampled at approximately 1-hour intervals)")
    if exposure[group]:
        print(f"  False alert occurrences per 1,000 negative operating h: "
              f"{false_alarms[group] * 1000 / exposure[group]:.2f}")
    if lead_times:
        print(f"  First timely alert lead: mean={sum(lead_times) / len(lead_times):.2f} h, "
              f"median={median(lead_times):.2f} h, min={min(lead_times):.2f} h, "
              f"max={max(lead_times):.2f} h")
    else:
        print("  First timely alert lead: n/a")


def main():
    machines, events = load()
    episode_counts = defaultdict(Counter)
    lead_times = defaultdict(list)
    false_events = Counter()
    exposure = Counter()
    samples = defaultdict(Counter)
    excluded = Counter()

    for machine, data in sorted(machines.items()):
        times, hours = data["time"], data["hours"]
        length = len(times)
        embargo_locations = [
            hours[index]
            for cutoff in CUTOFFS
            for index in [bisect_left(times, cutoff)]
            if 0 < index < length
        ]
        beginning = 0
        last_false_alert_hour = float("-inf")

        for event in events.get(machine, []) + [{
            "start": float("inf"), "end": float("inf"), "failure": ""
        }]:
            ending = bisect_left(times, event["start"])
            next_beginning = bisect_left(times, event["end"]) if event["end"] != float("inf") else length
            found_leads = []
            eligible_checks = 0

            if ending > beginning:
                failure_hour = hours[ending - 1]
                for index in range(beginning + SAMPLE_EVERY, ending, SAMPLE_EVERY):
                    split = split_of(times[index])
                    if any(abs(hours[index] - point) <= EMBARGO_HOURS for point in embargo_locations):
                        excluded["embargo"] += 1
                        continue
                    result = alert(data, index, beginning)
                    if result is None:
                        excluded["insufficient_history"] += 1
                        continue

                    distance = failure_hour - hours[index]
                    if not event["failure"] and distance < HORIZON_HOURS:
                        excluded["censored"] += 1
                        continue

                    is_positive = bool(event["failure"] and distance <= HORIZON_HOURS)
                    if is_positive:
                        if split == split_of(event["start"]):
                            eligible_checks += 1
                            if result:
                                found_leads.append(distance)
                        if result:
                            samples[split]["true"] += 1
                    else:
                        exposure[split] += 1
                        if result:
                            samples[split]["false"] += 1
                            if hours[index] - last_false_alert_hour >= HORIZON_HOURS:
                                false_events[split] += 1
                                last_false_alert_hour = hours[index]

                if event["failure"]:
                    split = split_of(event["start"])
                    episode_counts[split]["total"] += 1
                    if eligible_checks:
                        episode_counts[split]["eligible"] += 1
                    if found_leads:
                        episode_counts[split]["detected"] += 1
                        lead_times[split].append(max(found_leads))

            beginning = next_beginning

    print("Exploratory alert episode analysis; hourly sampled checks and 24 operating-hour failure horizon.")
    print("Repeated false alerts are consolidated with a 24 operating-hour cooldown per machine.")
    print("First timely alert lead is measured within the 24h pre-failure window, using only matching temporal splits.")
    print("The same fixed thresholds were previously inspected on this dataset; this is not untouched holdout performance.")
    for split in ("train", "validation", "test"):
        print_results(split, episode_counts, lead_times, false_events, exposure, samples)
    print("\nExcluded sampled checks: " + ", ".join(
        f"{key}={value:,}" for key, value in sorted(excluded.items())
    ))
    print("Alert episode diagnostics: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
