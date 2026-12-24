import csv
import math
from collections import defaultdict
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")


def rows():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        yield from csv.DictReader(source)


def main():
    counts = defaultdict(int)
    sums = defaultdict(lambda: {sensor: 0.0 for sensor in SENSORS})

    for row in rows():
        model = row["machine_model"]
        counts[model] += 1
        for sensor in SENSORS:
            sums[model][sensor] += float(row[sensor])

    means = {
        model: {sensor: sums[model][sensor] / count for sensor in SENSORS}
        for model, count in counts.items()
    }
    moments = defaultdict(lambda: {sensor: [0.0, 0.0, 0.0] for sensor in SENSORS})

    for row in rows():
        model = row["machine_model"]
        for sensor in SENSORS:
            delta = float(row[sensor]) - means[model][sensor]
            squared = delta * delta
            moment = moments[model][sensor]
            moment[0] += squared
            moment[1] += squared * delta
            moment[2] += squared * squared

    print("Sensor distribution shape by machine model")
    print(f"{'Model':<17} {'Sensor':<20} {'Count':>10} {'Skewness':>12} {'Excess kurtosis':>17}")

    for model in sorted(counts):
        for sensor in SENSORS:
            m2, m3, m4 = (value / counts[model] for value in moments[model][sensor])
            if m2 <= 0:
                raise ValueError(f"No variation in {model} / {sensor}")
            skewness = m3 / m2 ** 1.5
            excess_kurtosis = m4 / (m2 * m2) - 3
            if not (math.isfinite(skewness) and math.isfinite(excess_kurtosis)):
                raise ValueError(f"Invalid shape statistics for {model} / {sensor}")
            print(f"{model:<17} {sensor:<20} {counts[model]:>10,} {skewness:>12.3f} {excess_kurtosis:>17.3f}")

    print("Model distribution comparison: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
