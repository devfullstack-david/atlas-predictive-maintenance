import csv
import math
from collections import defaultdict
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")


class Covariance:
    def __init__(self):
        self.count = 0
        self.mean_x = 0.0
        self.mean_y = 0.0
        self.m2_x = 0.0
        self.m2_y = 0.0
        self.cross = 0.0

    def add(self, x, y):
        self.count += 1
        dx = x - self.mean_x
        dy = y - self.mean_y
        self.mean_x += dx / self.count
        self.mean_y += dy / self.count
        self.m2_x += dx * (x - self.mean_x)
        self.m2_y += dy * (y - self.mean_y)
        self.cross += dx * (y - self.mean_y)

    def pearson(self):
        denominator = math.sqrt(self.m2_x * self.m2_y)
        if denominator <= 0:
            raise ValueError("Cannot calculate correlation for a constant series")
        return self.cross / denominator


def main():
    machines = defaultdict(lambda: {sensor: Covariance() for sensor in SENSORS})

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            hours = float(row["operating_hours"])
            for sensor in SENSORS:
                machines[row["serial_number"]][sensor].add(hours, float(row[sensor]))

    print("Pearson correlation: operating hours vs. sensors (by machine)")
    print(f"{'Machine':<20} {'Readings':>10}" + "".join(f"{sensor:>19}" for sensor in SENSORS))

    for machine in sorted(machines):
        stats = machines[machine]
        print(
            f"{machine:<20} {stats[SENSORS[0]].count:>10,}"
            + "".join(f"{stats[sensor].pearson():>19.4f}" for sensor in SENSORS)
        )

    print("Operating-hours correlation: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
