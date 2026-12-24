import csv
import math
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
LAGS = (1, 3, 6, 12)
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
    results = {
        (a, b, lag, direction): Correlation()
        for a, b in PAIRS for lag in LAGS for direction in ("forward", "reverse")
    }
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
                    if len(history) < lag:
                        continue
                    older = history[-lag]
                    results[(first, second, lag, "forward")].add(older[first], current[second])
                    results[(first, second, lag, "reverse")].add(older[second], current[first])

            history.append(current)
            previous[machine] = timestamp

    print("Directional lag comparison (Pearson; uninterrupted 5-minute sessions)")
    print(f"Excluded discontinuities: {gaps:,}")
    for first, second in PAIRS:
        print(f"\n{first}(earlier) -> {second}(later) vs {second}(earlier) -> {first}(later)")
        print(f"{'Lag':>7} {'Pairs':>12} {'Forward':>12} {'Reverse':>12} {'Difference':>12}")
        for lag in LAGS:
            forward = results[(first, second, lag, "forward")]
            reverse = results[(first, second, lag, "reverse")]
            if forward.count != reverse.count:
                raise ValueError("Mismatched pair counts")
            a = forward.result()
            b = reverse.result()
            print(f"{lag * 5:>5}m {forward.count:>12,} {a:>12.4f} {b:>12.4f} {a - b:>12.4f}")
    print("\nDirectionality comparison: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
