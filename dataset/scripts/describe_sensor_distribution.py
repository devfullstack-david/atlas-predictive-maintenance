import csv
import math
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")


def readings():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            yield row


def main():
    count = 0
    totals = {sensor: 0.0 for sensor in SENSORS}
    for row in readings():
        count += 1
        for sensor in SENSORS:
            totals[sensor] += float(row[sensor])

    if count == 0:
        raise ValueError("Telemetry CSV has no data rows")

    means = {sensor: totals[sensor] / count for sensor in SENSORS}
    moments = {sensor: [0.0, 0.0, 0.0] for sensor in SENSORS}

    for row in readings():
        for sensor in SENSORS:
            difference = float(row[sensor]) - means[sensor]
            squared = difference * difference
            moments[sensor][0] += squared
            moments[sensor][1] += squared * difference
            moments[sensor][2] += squared * squared

    print(f"Sensor distribution shape ({count:,} readings)")
    print(f"{'Sensor':<20} {'Skewness':>12} {'Excess kurtosis':>17}")

    for sensor in SENSORS:
        m2, m3, m4 = (value / count for value in moments[sensor])
        if m2 <= 0:
            raise ValueError(f"{sensor} has no variation")
        skewness = m3 / (m2 ** 1.5)
        excess_kurtosis = m4 / (m2 * m2) - 3.0
        if not (math.isfinite(skewness) and math.isfinite(excess_kurtosis)):
            raise ValueError(f"Non-finite shape statistics for {sensor}")
        print(f"{sensor:<20} {skewness:>12.3f} {excess_kurtosis:>17.3f}")

    print("Distribution shape review: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
