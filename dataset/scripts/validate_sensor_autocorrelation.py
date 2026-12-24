import csv
import math
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
INTERVAL = timedelta(minutes=5)


class Correlation:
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

    def result(self):
        denominator = math.sqrt(self.m2_x * self.m2_y)
        if denominator <= 0:
            raise ValueError("Cannot correlate a constant series")
        return max(-1.0, min(1.0, self.cross / denominator))


def main():
    previous = {}
    correlations = defaultdict(lambda: {sensor: Correlation() for sensor in SENSORS})
    skipped_gaps = defaultdict(int)

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            timestamp = datetime.fromisoformat(row["timestamp"])
            current = tuple(float(row[sensor]) for sensor in SENSORS)

            if machine in previous:
                prior_time, prior_values = previous[machine]
                if timestamp - prior_time == INTERVAL:
                    for sensor, old_value, new_value in zip(SENSORS, prior_values, current):
                        correlations[machine][sensor].add(old_value, new_value)
                else:
                    skipped_gaps[machine] += 1
            previous[machine] = timestamp, current

    print("Lag-1 autocorrelation: consecutive 5-minute readings by machine")
    print(f"{'Machine':<20} {'Pairs':>10} {'Gaps':>8}" + "".join(f"{sensor:>19}" for sensor in SENSORS))

    for machine in sorted(previous):
        group = correlations[machine]
        pairs = group[SENSORS[0]].count
        if pairs < 2:
            raise ValueError(f"Not enough consecutive pairs for {machine}")
        print(
            f"{machine:<20} {pairs:>10,} {skipped_gaps[machine]:>8,}"
            + "".join(f"{group[sensor].result():>19.4f}" for sensor in SENSORS)
        )

    print("Lag-1 autocorrelation: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
