import csv
import math
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")


def percentile(values, percent):
    position = (len(values) - 1) * percent / 100
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    fraction = position - lower
    return values[lower] * (1 - fraction) + values[upper] * fraction


def analyze(sensor):
    values = []
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            values.append(float(row[sensor]))

    if not values:
        raise ValueError(f"No readings for {sensor}")

    values.sort()
    q1 = percentile(values, 25)
    median = percentile(values, 50)
    q3 = percentile(values, 75)
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    low_outliers = sum(value < lower_fence for value in values)
    high_outliers = sum(value > upper_fence for value in values)

    print(f"\n{sensor} ({len(values):,} readings)")
    print(f"Q1={q1:.3f} Median={median:.3f} Q3={q3:.3f} IQR={iqr:.3f}")
    print(f"IQR fences: [{lower_fence:.3f}, {upper_fence:.3f}]")
    print(f"Below lower fence: {low_outliers:,} ({100 * low_outliers / len(values):.3f}%)")
    print(f"Above upper fence: {high_outliers:,} ({100 * high_outliers / len(values):.3f}%)")


def main():
    for sensor in SENSORS:
        analyze(sensor)
    print("\nDistribution and IQR outlier review: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
