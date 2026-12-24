import csv
import math
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
LAGS = (0, 1, 3, 6, 12)
INTERVAL = timedelta(minutes=5)
PAIRS = (
    ("motor_load", "temperature"),
    ("motor_load", "vibration"),
    ("vibration", "temperature"),
    ("coolant_pressure", "temperature"),
)
SENSORS = tuple(sorted({sensor for pair in PAIRS for sensor in pair}))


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
            raise ValueError("Cannot calculate correlation with a constant series")
        return max(-1.0, min(1.0, self.cross / denominator))


def main():
    previous = {}
    histories = defaultdict(lambda: deque(maxlen=max(LAGS)))
    results = {(first, second, lag): Correlation() for first, second in PAIRS for lag in LAGS}
    gaps = 0

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            machine = row["serial_number"]
            timestamp = datetime.fromisoformat(row["timestamp"])
            current = {sensor: float(row[sensor]) for sensor in SENSORS}

            if machine in previous and timestamp - previous[machine] != INTERVAL:
                histories[machine].clear()
                gaps += 1

            history = histories[machine]
            for first, second in PAIRS:
                for lag in LAGS:
                    if lag > len(history):
                        continue
                    previous_value = current[first] if lag == 0 else history[-lag][first]
                    results[(first, second, lag)].add(previous_value, current[second])

            history.append(current)
            previous[machine] = timestamp

    print("Cross-sensor lagged Pearson correlations (within uninterrupted 5-minute sessions)")
    print("A previous sensor reading is compared with the later sensor reading, not vice versa.")
    print(f"Nonconsecutive gaps excluded: {gaps:,}")

    for first, second in PAIRS:
        print(f"\n{first}(t-lag) vs {second}(t)")
        print(f"{'Lag':>8} {'Pairs':>12} {'Pearson':>12}")
        for lag in LAGS:
            result = results[(first, second, lag)]
            print(f"{lag * 5:>6}m {result.count:>12,} {result.result():>12.4f}")

    print("\nLagged cross-sensor associations: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
