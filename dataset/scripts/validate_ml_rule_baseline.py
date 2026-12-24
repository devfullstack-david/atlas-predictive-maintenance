import csv
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
THRESHOLDS = {"vibration": 0.5, "temperature": 3.0, "motor_load": 8.0, "coolant_pressure": 0.5}
CUTOFFS = tuple(datetime(y, m, d, tzinfo=timezone.utc).timestamp() for y, m, d in ((2026, 6, 1), (2026, 9, 1)))
HORIZON = 24.0
EMBARGO = 24.0
STEP = 12


def load():
    machines = {}
    with (DATASET_DIR / "machine_telemetry.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            if machine not in machines:
                machines[machine] = {"model": row["machine_model"], "time": array("d"),
                                     "hours": array("d"), **{sensor: array("d") for sensor in SENSORS}}
            data = machines[machine]
            data["time"].append(datetime.fromisoformat(row["timestamp"]).timestamp())
            data["hours"].append(float(row["operating_hours"]))
            for sensor in SENSORS:
                data[sensor].append(float(row[sensor]))

    grouped = defaultdict(dict)
    with (DATASET_DIR / "machine_events.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            start = datetime.fromisoformat(row["start_timestamp"]).timestamp()
            end = datetime.fromisoformat(row["end_timestamp"]).timestamp()
            key = (start, end)
            if key not in grouped[machine]:
                grouped[machine][key] = {"start": start, "end": end, "failure": ""}
            if row["event_type"] == "FAILURE":
                grouped[machine][key]["failure"] = row["failure_type"]
    events = {machine: sorted(group.values(), key=lambda event: event["start"])
              for machine, group in grouped.items()}
    return machines, events


def mean(values, a, b):
    return sum(values[a:b]) / (b - a)


def predict(data, i, beginning):
    hours = data["hours"]
    anchor = hours[i]
    baseline_first = bisect_left(hours, anchor - 48, beginning, i)
    baseline_last = bisect_left(hours, anchor - 24, beginning, i)
    recent_first = bisect_left(hours, anchor - 2, beginning, i)
    if baseline_last - baseline_first < 24 or i - recent_first < 12:
        return None
    return any(abs(mean(data[sensor], recent_first, i) -
                   mean(data[sensor], baseline_first, baseline_last)) >= THRESHOLDS[sensor]
               for sensor in SENSORS)


def split_of(t):
    return "train" if t < CUTOFFS[0] else "validation" if t < CUTOFFS[1] else "test"


def metrics(matrix):
    tp = matrix["TP"]
    fp = matrix["FP"]
    fn = matrix["FN"]
    tn = matrix["TN"]
    def ratio(a, b):
        return f"{100 * a / b:.2f}%" if b else "n/a"
    return (f"TP={tp:,}, FP={fp:,}, FN={fn:,}, TN={tn:,}; "
            f"precision={ratio(tp, tp + fp)}, recall={ratio(tp, tp + fn)}, "
            f"false-positive rate={ratio(fp, fp + tn)}")


def main():
    machines, events = load()
    matrices = defaultdict(Counter)
    by_model = defaultdict(Counter)
    counts = Counter()
    episodes = defaultdict(Counter)

    for machine, data in sorted(machines.items()):
        n = len(data["time"])
        times, hours = data["time"], data["hours"]
        split_hours = [hours[i] for cutoff in CUTOFFS
                       for i in [bisect_left(times, cutoff)] if 0 < i < n]
        beginning = 0
        for event in events.get(machine, []) + [{"start": float("inf"), "end": float("inf"), "failure": ""}]:
            end_index = bisect_left(times, event["start"])
            next_index = bisect_left(times, event["end"]) if event["end"] != float("inf") else n
            if end_index > beginning:
                end_hours = hours[end_index - 1]
                alerted = set()
                examined = 0
                for i in range(beginning + 12, end_index, STEP):
                    current_time = times[i]
                    split = split_of(current_time)
                    if any(abs(hours[i] - boundary) <= EMBARGO for boundary in split_hours):
                        counts["embargo"] += 1
                        continue
                    outcome = predict(data, i, beginning)
                    if outcome is None:
                        counts["insufficient_history"] += 1
                        continue
                    remaining = end_hours - hours[i]
                    if not event["failure"] and remaining < HORIZON:
                        counts["censored"] += 1
                        continue
                    target = bool(event["failure"] and remaining <= HORIZON)
                    cell = "TP" if target and outcome else "FN" if target else "FP" if outcome else "TN"
                    matrices[split][cell] += 1
                    by_model[(split, data["model"])][cell] += 1
                    examined += 1
                    if target and outcome:
                        alerted.add(split)
                if event["failure"]:
                    event_split = split_of(event["start"])
                    episodes[event_split]["total"] += 1
                    if event_split in alerted:
                        episodes[event_split]["detected"] += 1
                    if examined == 0:
                        episodes[event_split]["without_eligible_checks"] += 1
            beginning = next_index

    print("Exploratory fixed-threshold baseline; hourly checks, with 24-operating-hour failure horizon")
    print("Only history in the uninterrupted operating segment enters the rule.")
    print("Thresholds were previously investigated on this synthetic dataset: not an untouched holdout evaluation.")
    print("Time cutoffs: 2026-06-01 UTC / 2026-09-01 UTC; +/-24 operating-hour embargo.")

    print("\n6.10 Sampled prediction confusion matrices")
    for split in ("train", "validation", "test"):
        print(f"{split}: {metrics(matrices[split])}")

    print("\n6.11 Baseline performance by model and split")
    for key in sorted(by_model):
        print(f"{key[0]} / {key[1]}: {metrics(by_model[key])}")

    print("\n6.12 Failure episode coverage (at least one timely alert)")
    for split in ("train", "validation", "test"):
        entry = episodes[split]
        print(f"{split}: {entry['detected']}/{entry['total']} failure episodes flagged; "
              f"{entry['without_eligible_checks']} episodes without eligible sampled checks")

    print("\n6.13 Excluded sampled readings")
    print(", ".join(f"{name}={count:,}" for name, count in sorted(counts.items())))
    print("Cautions: sampled windows are serially correlated; there is no learned ML model, no class-specific prediction, and no claim of production-ready precision.")
    print("RULE BASELINE FINISHED — interpretation pending.")


if __name__ == "__main__":
    main()
