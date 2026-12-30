import csv
import math
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
THRESHOLDS = {"vibration": 0.5, "temperature": 3, "motor_load": 8, "coolant_pressure": 0.5}
HORIZON = 24


def read_events():
    events = defaultdict(list)
    with (DATASET_DIR / "machine_events.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            events[row["serial_number"]].append({
                "type": row["event_type"],
                "failure": row["failure_type"],
                "maintenance": row["maintenance_type"],
                "start": datetime.fromisoformat(row["start_timestamp"]).timestamp(),
                "end": datetime.fromisoformat(row["end_timestamp"]).timestamp(),
            })
    groups = {}
    for machine, entries in events.items():
        by_interval = {}
        for event in entries:
            key = (event["start"], event["end"])
            if key not in by_interval:
                by_interval[key] = {"start": key[0], "end": key[1], "failure": "",
                                    "maintenance": ""}
            interval = by_interval[key]
            if event["type"] == "FAILURE":
                interval["failure"] = event["failure"]
            elif event["type"] == "MAINTENANCE":
                interval["maintenance"] = event["maintenance"]
        groups[machine] = sorted(by_interval.values(), key=lambda e: e["start"])
        if any(b["start"] < a["end"] for a, b in zip(groups[machine], groups[machine][1:])):
            raise ValueError(f"Overlapping downtime intervals on {machine}")
    return groups


def read_telemetry():
    machines = {}
    with (DATASET_DIR / "machine_telemetry.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            if machine not in machines:
                machines[machine] = {
                    "model": row["machine_model"], "time": array("d"),
                    "hours": array("d"),
                    **{sensor: array("d") for sensor in SENSORS},
                }
            data = machines[machine]
            if data["model"] != row["machine_model"]:
                raise ValueError(f"Inconsistent model on {machine}")
            data["time"].append(datetime.fromisoformat(row["timestamp"]).timestamp())
            data["hours"].append(float(row["operating_hours"]))
            for sensor in SENSORS:
                value = float(row[sensor])
                if not math.isfinite(value):
                    raise ValueError(f"Invalid {sensor} on {machine}")
                data[sensor].append(value)
    return machines


def bounds(hours, start, end, reference, anchor, earliest):
    return bisect_left(hours, anchor - end, earliest, reference), bisect_left(
        hours, anchor - start, earliest, reference)


def deviation(data, index, earliest):
    hours = data["hours"]
    anchor = hours[index - 1]
    baseline_first, baseline_last = bounds(hours, 24, 48, index, anchor, earliest)
    recent_first, recent_last = bounds(hours, 0, 2, index, anchor, earliest)
    if baseline_last - baseline_first < 24 or recent_last - recent_first < 12:
        return None
    return {
        sensor: (
            sum(data[sensor][recent_first:recent_last]) / (recent_last - recent_first)
            - sum(data[sensor][baseline_first:baseline_last]) / (baseline_last - baseline_first)
        )
        for sensor in SENSORS
    }


def flagged(deltas):
    return any(abs(deltas[sensor]) >= THRESHOLDS[sensor] for sensor in SENSORS)


def phase_5(machines, events):
    print("\n" + "=" * 76)
    print("PHASE 5 FOLLOW-UP — PRECURSOR SPECIFICITY AND MODEL RECOVERY")
    print("=" * 76)
    cases = defaultdict(Counter)
    controls = defaultdict(Counter)
    recovery = defaultdict(lambda: defaultdict(list))

    for machine, data in sorted(machines.items()):
        hours, times = data["hours"], data["time"]
        entries = events.get(machine, [])
        prior_end = float("-inf")
        for event in entries:
            before = bisect_left(times, event["start"])
            earliest = bisect_left(times, prior_end) if prior_end != float("-inf") else 0
            model = data["model"]
            if event["failure"] and before > earliest:
                key = (model, event["failure"])
                cases[key]["total"] += 1
                delta = deviation(data, before, earliest)
                if delta is not None:
                    cases[key]["eligible"] += 1
                    cases[key]["flagged"] += flagged(delta)
            if before > earliest:
                first_candidate = bisect_left(hours, hours[earliest] + 72, earliest, before)
                last_reference = hours[before - 1] - HORIZON
                index = first_candidate
                while index < before and hours[index] <= last_reference:
                    delta = deviation(data, index, earliest)
                    if delta is not None:
                        controls[model]["eligible"] += 1
                        controls[model]["flagged"] += flagged(delta)
                    next_hour = hours[index] + 24
                    index = bisect_left(hours, next_hour, index + 1, before)

            if event["maintenance"] and before:
                before_first = bisect_left(hours, hours[before - 1] - 2, 0, before)
                after = bisect_left(times, event["end"])
                next_start = next((e["start"] for e in entries if e["start"] > event["start"]), float("inf"))
                limit = bisect_left(times, next_start) if next_start != float("inf") else len(times)
                early_end = bisect_left(hours, hours[after] + 1, after, limit) if after < limit else after
                if before - before_first >= 12 and early_end - after >= 6:
                    key = (model, event["maintenance"])
                    for sensor in SENSORS:
                        before_mean = sum(data[sensor][before_first:before]) / (before - before_first)
                        after_mean = sum(data[sensor][after:early_end]) / (early_end - after)
                        recovery[key][sensor].append(after_mean - before_mean)
            prior_end = max(prior_end, event["end"])

    print("5.4 Episode-level threshold flag rates (diagnostic, not model accuracy)")
    print(f"{'Model':<18} {'Failure type':<27} {'Eligible/total':>15} {'Flagged':>11} {'Rate':>9}")
    for key in sorted(cases):
        values = cases[key]
        rate = 100 * values["flagged"] / values["eligible"] if values["eligible"] else 0
        print(f"{key[0]:<18} {key[1]:<27} {str(values['eligible']) + '/' + str(values['total']):>15} {values['flagged']:>11} {rate:>8.1f}%")
    print("\n5.5 Normal-operation control-window flag rates")
    for model in sorted(controls):
        group = controls[model]
        rate = 100 * group["flagged"] / group["eligible"] if group["eligible"] else 0
        print(f"{model}: windows={group['eligible']:,}, flagged={group['flagged']:,}, rate={rate:.2f}%")
    print("Controls use reference points at least 72 operating hours after earlier downtime and 24h before upcoming downtime; windows are spaced by 24 operating hours.")

    print("\n5.6 Early maintenance recovery by model (first operating hour vs last 2h before event)")
    for key in sorted(recovery):
        entry = recovery[key]
        counts = len(entry[SENSORS[0]])
        shifts = ", ".join(f"{s}={sum(entry[s])/counts:+.3f}" for s in SENSORS)
        print(f"{key[0]} / {key[1]}: n={counts}; {shifts}")
    print("Caution: model-specific means and sampled control windows are exploratory; no causal recovery claim.")


def main():
    events = read_events()
    machines = read_telemetry()
    if set(events) - set(machines):
        raise ValueError("Events contain unknown machines")
    print(f"Follow-up dataset: {sum(len(m['time']) for m in machines.values()):,} telemetry rows; {sum(len(e) for e in events.values())} distinct downtime intervals across {len(machines)} machines.")
    phase_5(machines, events)


if __name__ == "__main__":
    main()
