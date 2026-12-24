import csv
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
PERCENTILES = (1, 5, 25, 50, 75, 95, 99)
BOUNDS = {
    "vibration": (0.5, 15.0),
    "temperature": (25.0, 100.0),
    "motor_load": (0.0, 120.0),
    "coolant_pressure": (0.0, 10.0),
}


def percentile(sorted_values, percentage):
    position = (len(sorted_values) - 1) * percentage / 100
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    fraction = position - lower
    return sorted_values[lower] * (1 - fraction) + sorted_values[upper] * fraction


def main():
    path = DATASET_DIR / "machine_telemetry.csv"

    for sensor in SENSORS:
        values = []
        with path.open(encoding="utf-8", newline="") as source:
            for row in csv.DictReader(source):
                values.append(float(row[sensor]))

        if not values:
            raise ValueError(f"No telemetry data for {sensor}")

        values.sort()
        minimum, maximum = BOUNDS[sensor]
        at_minimum = sum(value == minimum for value in values)
        at_maximum = sum(value == maximum for value in values)

        print(f"\n{sensor} ({len(values):,} readings)")
        print("Percentiles:", " ".join(
            f"P{p}={percentile(values, p):.3f}" for p in PERCENTILES
        ))
        print(f"At lower bound ({minimum:g}): {at_minimum:,} ({100 * at_minimum / len(values):.3f}%)")
        print(f"At upper bound ({maximum:g}): {at_maximum:,} ({100 * at_maximum / len(values):.3f}%)")


if __name__ == "__main__":
    main()
