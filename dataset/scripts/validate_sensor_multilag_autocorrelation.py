import csv
import math
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
LAGS = (1, 3, 6, 12)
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
    previous_times = {}
    histories = defaultdict(lambda: deque(maxlen=max(LAGS)))
    correlations = defaultdict(
        lambda: {sensor: {lag: Correlation() for lag in LAGS} for sensor in SENSORS}
    )
    gaps = defaultdict(int)

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            timestamp = datetime.fromisoformat(row["timestamp"])
            current = tuple(float(row[sensor]) for sensor in SENSORS)
            if machine in previous_times and timestamp - previous_times[machine] != INTERVAL:
                histories[machine].clear()
                gaps[machine] += 1

            history = histories[machine]
            for lag in LAGS:
                if len(history) < lag:
                    continue
                older = history[-lag]
                for sensor, prior, value in zip(SENSORS, older, current):
                    correlations[machine][sensor][lag].add(prior, value)

            history.append(current)
            previous_times[machine] = timestamp

    print("Autocorrelation by machine (only uninterrupted 5-minute sequences)")
    print("Lags: 1=5 min, 3=15 min, 6=30 min, 12=60 min")
    for machine in sorted(previous_times):
        print(f"\n{machine} (gaps excluded: {gaps[machine]:,})")
        print(f"{'Sensor':<20} {'5 min':>10} {'15 min':>10} {'30 min':>10} {'60 min':>10} {'Pairs (60m)':>14}")
        for sensor in SENSORS:
            stats = correlations[machine][sensor]
            if any(stats[lag].count < 2 for lag in LAGS):
                raise ValueError(f"Too few continuous pairs for {machine} / {sensor}")
            values = "".join(f"{stats[lag].result():>10.4f}" for lag in LAGS)
            print(f"{sensor:<20} {values} {stats[12].count:>14,}")

    print("\nMultilag autocorrelation: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
