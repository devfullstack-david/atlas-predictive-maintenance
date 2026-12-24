import csv
import math
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")


class Summary:
    def __init__(self):
        self.count = 0
        self.mean = 0.0
        self.squared_deviations = 0.0
        self.minimum = math.inf
        self.maximum = -math.inf

    def add(self, value):
        self.count += 1
        difference = value - self.mean
        self.mean += difference / self.count
        self.squared_deviations += difference * (value - self.mean)
        self.minimum = min(self.minimum, value)
        self.maximum = max(self.maximum, value)

    def standard_deviation(self):
        return math.sqrt(self.squared_deviations / self.count)


def main():
    summaries = {sensor: Summary() for sensor in SENSORS}
    path = DATASET_DIR / "machine_telemetry.csv"

    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if not set(SENSORS).issubset(reader.fieldnames or []):
            raise ValueError("Telemetry file is missing required sensor columns")

        for row in reader:
            for sensor, summary in summaries.items():
                value = float(row[sensor])
                if not math.isfinite(value):
                    raise ValueError(f"Non-finite value in {sensor}")
                summary.add(value)

    print("Sensor descriptive statistics (all machines)")
    print(f"{'Sensor':<20} {'Count':>12} {'Mean':>12} {'Std dev':>12} {'Min':>10} {'Max':>10}")

    for sensor, summary in summaries.items():
        if not summary.count:
            raise ValueError(f"No telemetry records for {sensor}")
        print(
            f"{sensor:<20} {summary.count:>12,} "
            f"{summary.mean:>12.3f} {summary.standard_deviation():>12.3f} "
            f"{summary.minimum:>10.3f} {summary.maximum:>10.3f}"
        )


if __name__ == "__main__":
    main()
