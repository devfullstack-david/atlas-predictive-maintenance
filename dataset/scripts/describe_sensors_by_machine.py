import csv
import math
from collections import defaultdict
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")


class Statistics:
    def __init__(self):
        self.count = 0
        self.mean = 0.0
        self.m2 = 0.0

    def add(self, value):
        self.count += 1
        delta = value - self.mean
        self.mean += delta / self.count
        self.m2 += delta * (value - self.mean)

    def std_dev(self):
        return math.sqrt(self.m2 / self.count) if self.count else 0.0


def print_summary(title, groups):
    print(f"\n{title}")
    print(f"{'Group':<20} {'Sensor':<20} {'Count':>10} {'Mean':>10} {'Std dev':>10}")
    for group in sorted(groups):
        for sensor in SENSORS:
            stats = groups[group][sensor]
            print(
                f"{group:<20} {sensor:<20} {stats.count:>10,} "
                f"{stats.mean:>10.3f} {stats.std_dev():>10.3f}"
            )


def main():
    by_model = defaultdict(lambda: {sensor: Statistics() for sensor in SENSORS})
    by_machine = defaultdict(lambda: {sensor: Statistics() for sensor in SENSORS})

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            for sensor in SENSORS:
                value = float(row[sensor])
                by_model[row["machine_model"]][sensor].add(value)
                by_machine[row["serial_number"]][sensor].add(value)

    print_summary("Sensor statistics by machine model", by_model)
    print_summary("Sensor statistics by individual machine", by_machine)


if __name__ == "__main__":
    main()
