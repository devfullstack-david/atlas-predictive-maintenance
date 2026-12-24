import csv
import math
import statistics
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
FAILURE_TARGETS = {
    "TOOL_FAILURE": 30,
    "SPINDLE_FAILURE": 15,
    "COOLING_SYSTEM_FAILURE": 20,
    "MOTOR_AXIS_FAILURE": 10,
    "LUBRICATION_FAILURE": 15,
    "OPERATOR_SETUP_ERROR": 10,
}
MODEL_NAMES = ("Atlas CM-400", "Atlas CM-600", "Atlas CM-800 HD")
YEAR_HOURS = 365.25 * 24
HOURS_PER_OPERATING_YEAR = 16 * 260
HORIZON_HOURS = 24
SPLITS = ("train", "validation", "test")
PRECURSOR_THRESHOLDS = {
    "vibration": 0.5,
    "temperature": 3.0,
    "motor_load": 8.0,
    "coolant_pressure": 0.5,
}


def timestamp(value):
    return datetime.fromisoformat(value).timestamp()


def load_events():
    events = defaultdict(list)
    with (DATASET_DIR / "machine_events.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            events[row["serial_number"]].append({
                "type": row["event_type"],
                "failure": row["failure_type"],
                "maintenance": row["maintenance_type"],
                "start": timestamp(row["start_timestamp"]),
                "end": timestamp(row["end_timestamp"]),
                "year": datetime.fromisoformat(row["start_timestamp"]).year,
            })
    for entries in events.values():
        entries.sort(key=lambda e: (e["start"], e["type"]))
    return events


def load_telemetry():
    machines = {}
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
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
            if data["model"] != row["machine_model"]:
                raise ValueError(f"Inconsistent model for {machine}")
            data["time"].append(timestamp(row["timestamp"]))
            data["hours"].append(float(row["operating_hours"]))
            for sensor in SENSORS:
                value = float(row[sensor])
                if not math.isfinite(value):
                    raise ValueError(f"Non-finite value in {machine}/{sensor}")
                data[sensor].append(value)
    for machine, data in machines.items():
        if len(data["time"]) < 100:
            raise ValueError(f"Insufficient telemetry for {machine}")
        if any(data["time"][i] <= data["time"][i - 1] for i in range(1, len(data["time"]))):
            raise ValueError(f"Telemetry is not ordered for {machine}")
    return machines


def number(value, digits=2):
    return f"{value:.{digits}f}" if value is not None else "n/a"


def hours_summary(entries):
    if not entries:
        return "n/a"
    return f"mean={statistics.mean(entries):.2f} h, median={statistics.median(entries):.2f} h, min={min(entries):.2f} h, max={max(entries):.2f} h"


def print_phase_4(machines, events):
    print("\n" + "=" * 78)
    print("PHASE 4 — FAILURE AND MAINTENANCE PATTERNS")
    print("=" * 78)
    failures = [(machine, e) for machine, items in events.items() for e in items if e["type"] == "FAILURE"]
    maintenance = [(machine, e) for machine, items in events.items() for e in items if e["type"] == "MAINTENANCE"]
    types = Counter(e["failure"] for _, e in failures)
    print(f"4.1 Failure episodes: {len(failures):,}; maintenance events: {len(maintenance):,}")
    print(f"{'Failure type':<30} {'Count':>7} {'Observed %':>12} {'Target %':>11} {'Delta pp':>11}")
    for failure_type, target in FAILURE_TARGETS.items():
        observed = 100 * types[failure_type] / len(failures) if failures else 0
        print(f"{failure_type:<30} {types[failure_type]:>7} {observed:>12.2f} {target:>11.1f} {observed - target:>+11.2f}")

    print("\n4.2 Failure counts by calendar year and machine model")
    print(f"{'Year':<8}" + "".join(f"{model:>19}" for model in MODEL_NAMES) + f"{'Total':>10}")
    years = sorted({e["year"] for _, e in failures})
    for year in years:
        row = [sum(e["year"] == year and machines[machine]["model"] == model for machine, e in failures) for model in MODEL_NAMES]
        print(f"{year:<8}" + "".join(f"{count:>19,}" for count in row) + f"{sum(row):>10,}")

    print("\n4.3 Failure exposure by machine")
    print(f"{'Machine':<20} {'Failures':>9} {'Calendar yrs':>14} {'/cal yr':>10} {'Operating h':>13} {'/4160h':>10}")
    model_rates = defaultdict(list)
    for machine, data in sorted(machines.items()):
        count = sum(e["type"] == "FAILURE" for e in events[machine])
        calendar_years = max((data["time"][-1] - data["time"][0]) / (YEAR_HOURS * 3600), 1 / 365.25)
        operation = data["hours"][-1] - data["hours"][0]
        rate_calendar = count / calendar_years
        rate_operating = count * HOURS_PER_OPERATING_YEAR / operation if operation else 0
        model_rates[data["model"]].append(rate_calendar)
        print(f"{machine:<20} {count:>9} {calendar_years:>14.2f} {rate_calendar:>10.2f} {operation:>13,.1f} {rate_operating:>10.2f}")
    print("Target reference: 10–12 failures per machine-calendar-year; operating-hour rate normalized to 4,160 h.")

    print("\n4.4 Failure recurrence (hours between failure starts)")
    for model in MODEL_NAMES:
        durations = []
        for machine, data in machines.items():
            if data["model"] != model:
                continue
            times = sorted(e["start"] for e in events[machine] if e["type"] == "FAILURE")
            durations += [(b - a) / 3600 for a, b in zip(times, times[1:])]
        print(f"{model}: {len(durations)} intervals; {hours_summary(durations)}")

    print("\n4.5 Failure and maintenance durations")
    for name, subset in (
        ("FAILURE", [e for _, e in failures]),
        ("CORRECTIVE", [e for _, e in maintenance if e["maintenance"] == "CORRECTIVE"]),
        ("PREVENTIVE", [e for _, e in maintenance if e["maintenance"] == "PREVENTIVE"]),
    ):
        durations = [(e["end"] - e["start"]) / 3600 for e in subset]
        print(f"{name:<12} count={len(durations):>4}; {hours_summary(durations)}")

    failures_set = Counter((machine, e["start"], e["end"]) for machine, e in failures)
    corrective_set = Counter((machine, e["start"], e["end"]) for machine, e in maintenance if e["maintenance"] == "CORRECTIVE")
    print(f"4.6 Corrective matching: {sum((failures_set - corrective_set).values())} unmatched failures; {sum((corrective_set - failures_set).values())} unmatched corrective events")

    gaps = []
    for machine, data in machines.items():
        previous = None
        for event in events[machine]:
            if event["maintenance"] != "PREVENTIVE":
                continue
            index = bisect_left(data["time"], event["start"])
            operating = data["hours"][index - 1] if index else data["hours"][0]
            if previous is not None:
                gaps.append(operating - previous)
            previous = operating
    print(f"4.7 Preventive maintenance operating-hour intervals (between consecutive services): {len(gaps)}; {hours_summary(gaps)}")
    print("Phase 4: CALCULATIONS COMPLETED — compare results with simulation targets before approval.")


def window_means(data, first, last):
    if last <= first:
        return None
    return {sensor: sum(data[sensor][first:last]) / (last - first) for sensor in SENSORS}


def average_effects(samples):
    if not samples:
        return "no eligible episodes"
    return ", ".join(f"{sensor}={statistics.mean(sample[sensor] for sample in samples):+.3f}" for sensor in SENSORS)


def print_phase_5(machines, events):
    print("\n" + "=" * 78)
    print("PHASE 5 — PRECURSOR WINDOWS AND MAINTENANCE RECOVERY")
    print("=" * 78)
    precursor = defaultdict(list)
    eligible = Counter()
    evaluated = Counter()
    detected = Counter()
    timing = defaultdict(list)
    recovery_early = defaultdict(list)
    recovery_late = defaultdict(list)
    recovery_count = Counter()
    during_downtime = 0

    for machine, data in machines.items():
        times, hours = data["time"], data["hours"]
        previous_end = float("-inf")
        entries = events[machine]
        for position, event in enumerate(entries):
            start = event["start"]
            end = event["end"]
            left = bisect_left(times, start)
            right = bisect_left(times, end)
            during_downtime += right - left

            if event["type"] == "FAILURE":
                category = event["failure"]
                evaluated[category] += 1
                first_valid = bisect_left(times, previous_end) if previous_end != float("-inf") else 0
                if left:
                    end_hours = hours[left - 1]
                    baseline_start = bisect_left(hours, end_hours - 48, first_valid, left)
                    baseline_end = bisect_left(hours, end_hours - 24, baseline_start, left)
                    last_start = bisect_left(hours, end_hours - 2, first_valid, left)
                    baseline = window_means(data, baseline_start, baseline_end)
                    recent = window_means(data, last_start, left)
                    if baseline and recent and baseline_end - baseline_start >= 24 and left - last_start >= 12:
                        difference = {sensor: recent[sensor] - baseline[sensor] for sensor in SENSORS}
                        precursor[category].append(difference)
                        eligible[category] += 1
                        if any(abs(difference[sensor]) >= PRECURSOR_THRESHOLDS[sensor] for sensor in SENSORS):
                            detected[category] += 1
                        for lookback in (2, 6, 12, 24):
                            window_start = bisect_left(hours, end_hours - lookback, first_valid, left)
                            if left > window_start:
                                key = (category, lookback)
                                timing[key].append({sensor: sum(data[sensor][window_start:left]) / (left - window_start) - baseline[sensor] for sensor in SENSORS})

            if event["type"] == "MAINTENANCE":
                maintenance_type = event["maintenance"]
                recovery_count[maintenance_type] += 1
                next_start = min((future["start"] for future in entries[position + 1:] if future["start"] > start), default=float("inf"))
                after_start = bisect_left(times, end)
                after_end = bisect_left(times, next_start) if next_start != float("inf") else len(times)
                pre_start = bisect_left(hours, hours[left - 1] - 2, 0, left) if left else 0
                pre = window_means(data, pre_start, left)
                if pre and left - pre_start >= 12 and after_start < after_end:
                    after_hours = hours[after_start]
                    early_end = bisect_left(hours, after_hours + 1, after_start, after_end)
                    late_start = early_end
                    late_end = bisect_left(hours, after_hours + 4, late_start, after_end)
                    early = window_means(data, after_start, early_end)
                    late = window_means(data, late_start, late_end)
                    if early and early_end - after_start >= 6:
                        recovery_early[maintenance_type].append({sensor: early[sensor] - pre[sensor] for sensor in SENSORS})
                    if late and late_end - late_start >= 12:
                        recovery_late[maintenance_type].append({sensor: late[sensor] - pre[sensor] for sensor in SENSORS})
            previous_end = max(previous_end, end)

    print(f"5.1 Telemetry readings inside declared failure/maintenance downtime: {during_downtime:,}")
    print("5.2 Failure precursor: final 2 operating hours minus baseline 24–48 operating hours earlier")
    print("Thresholds are exploratory, not certified detection criteria.")
    for category in FAILURE_TARGETS:
        count = eligible[category]
        print(f"{category}: eligible={count}/{evaluated[category]}; flagged={detected[category]}/{count}; mean delta: {average_effects(precursor[category])}")
        for window in (2, 6, 12, 24):
            samples = timing[(category, window)]
            if samples:
                print(f"    previous {window:>2} operating h vs baseline, n={len(samples)}: {average_effects(samples)}")

    print("\n5.3 Post-maintenance recovery: post-event readings minus last 2 pre-event operating hours")
    for maintenance_type in ("CORRECTIVE", "PREVENTIVE"):
        early = recovery_early[maintenance_type]
        late = recovery_late[maintenance_type]
        print(f"{maintenance_type}: events={recovery_count[maintenance_type]}; early 0–1h n={len(early)}: {average_effects(early)}")
        print(f"    later 1–4h n={len(late)}: {average_effects(late)}")
    print("Caveat: event windows are descriptive; false-positive rates and prospective recovery are not established.")
    print("Phase 5: CALCULATIONS COMPLETED — review effect sizes, eligibility and coverage before approval.")


def split_for(index, total):
    if index < int(total * 0.7):
        return "train"
    if index < int(total * 0.85):
        return "validation"
    return "test"


def print_phase_6(machines, events):
    print("\n" + "=" * 78)
    print("PHASE 6 — INITIAL MACHINE LEARNING READINESS")
    print("=" * 78)
    episode_splits = defaultdict(Counter)
    labeled = defaultdict(Counter)
    sums = defaultdict(lambda: defaultdict(float))
    all_categories = Counter()
    censored = 0
    positives = 0
    episodes_with_positive = 0
    split_boundaries = {}

    for machine, data in sorted(machines.items()):
        n = len(data["time"])
        times, hours = data["time"], data["hours"]
        boundaries = (int(n * 0.7), int(n * 0.85))
        split_boundaries[machine] = (datetime.fromtimestamp(times[boundaries[0]]).date(), datetime.fromtimestamp(times[boundaries[1]]).date())
        labels = bytearray(n)

        last_event_end = float("-inf")
        for event in events[machine]:
            if event["type"] != "FAILURE":
                last_event_end = max(last_event_end, event["end"])
                continue
            first_valid = bisect_left(times, last_event_end) if last_event_end != float("-inf") else 0
            end_index = bisect_left(times, event["start"])
            if not end_index:
                continue
            anchor = hours[end_index - 1]
            first = bisect_left(hours, anchor - HORIZON_HOURS, first_valid, end_index)
            if first < end_index:
                labels[first:end_index] = bytes([1]) * (end_index - first)
                episodes_with_positive += 1
            event_split = split_for(end_index - 1, n)
            episode_splits[event_split][event["failure"]] += 1
            all_categories[event["failure"]] += 1

        last_start = bisect_left(hours, hours[-1] - HORIZON_HOURS)
        labels[last_start:] = bytes([2]) * (n - last_start)
        censored += n - last_start

        for i, label in enumerate(labels):
            group = split_for(i, n)
            key = "positive" if label == 1 else "censored" if label == 2 else "negative"
            labeled[group][key] += 1
            if label == 1:
                positives += 1
            if label != 2:
                for sensor in SENSORS:
                    sums[group, key][sensor] += data[sensor][i]

    print(f"6.1 Prediction target: next FAILURE within {HORIZON_HOURS} operating hours, before intervening maintenance.")
    print(f"Failure events represented in positive windows: {episodes_with_positive}; positively labeled readings: {positives:,}")
    print(f"Right-censored final-window readings: {censored:,} (excluded from positive/negative assessment).")
    print("6.2 Per-machine chronological split, row fractions 70%/15%/15%")
    print(f"{'Machine':<20} {'Train ends':>12} {'Validation ends':>17}")
    for machine, boundaries in sorted(split_boundaries.items()):
        print(f"{machine:<20} {str(boundaries[0]):>12} {str(boundaries[1]):>17}")

    print("\n6.3 Label and failure-event balance by temporal split")
    print(f"{'Split':<13} {'Negative':>12} {'Positive':>12} {'Censored':>12} {'Positive %':>12} {'Failures':>10}")
    for split in SPLITS:
        counts = labeled[split]
        eligible = counts["positive"] + counts["negative"]
        positive_rate = counts["positive"] / eligible * 100 if eligible else 0
        print(f"{split:<13} {counts['negative']:>12,} {counts['positive']:>12,} {counts['censored']:>12,} {positive_rate:>11.2f}% {sum(episode_splits[split].values()):>10}")
        print("    failure types: " + ", ".join(f"{name}={episode_splits[split][name]}" for name in FAILURE_TARGETS))

    print("\n6.4 Sensor means for labeled readings (descriptive separation only)")
    print(f"{'Split':<13} {'Class':<10} {'Count':>11}" + "".join(f"{sensor:>19}" for sensor in SENSORS))
    for split in SPLITS:
        for key in ("negative", "positive"):
            count = labeled[split][key]
            print(f"{split:<13} {key:<10} {count:>11,}" + "".join(f"{number(sums[split, key][sensor] / count if count else None, 3):>19}" for sensor in SENSORS))

    print("\n6.5 Assessment constraints")
    print("- Only telemetry and its past history may be model features; event fields and next-failure labels are targets, never inputs.")
    print("- Adjacent rows from one failure episode are correlated; use episode-aware metrics and a temporal gap around split boundaries.")
    print("- A per-machine chronological split is a diagnostic, not a finalized leakage-safe experiment protocol.")
    print("- Evaluate model generalization by machine and by CM-400/CM-600/CM-800 HD; installation dates differ.")
    print("- Check class minority support per split, baseline models, class-wise recall, precision and calibration before declaring readiness.")
    print("- Operator setup errors have no required precursor; no algorithm can be assumed to predict them.")
    print("Phase 6: REVIEW REQUIRED — do not infer final GO/NO-GO from descriptive statistics alone.")


def main():
    events = load_events()
    machines = load_telemetry()
    unknown = set(events) - set(machines)
    if unknown:
        raise ValueError(f"Events with no telemetry: {sorted(unknown)}")
    print(f"Validation dataset: {sum(len(data['time']) for data in machines.values()):,} telemetry rows; {sum(len(e) for e in events.values()):,} events; {len(machines)} machines.")
    print_phase_4(machines, events)
    print_phase_5(machines, events)
    print_phase_6(machines, events)
    print("\nALL THREE PHASES EXECUTED — statistical interpretation and approval remain pending.")


if __name__ == "__main__":
    main()
