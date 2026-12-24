import csv
import math
from collections import Counter
from itertools import combinations
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")


def readings():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            yield tuple(float(row[sensor]) for sensor in SENSORS)


def average_ranks(frequencies):
    ranks = {}
    previous = 0
    for value, count in sorted(frequencies.items()):
        ranks[value] = previous + (count + 1) / 2
        previous += count
    return ranks


def matrix(title, variances, covariances):
    print(f"\n{title}")
    print(f"{'Sensor':<20}" + "".join(f"{sensor:>19}" for sensor in SENSORS))
    for i, sensor in enumerate(SENSORS):
        cells = []
        for j in range(len(SENSORS)):
            denominator = math.sqrt(variances[i] * variances[j])
            if denominator == 0:
                raise ValueError(f"Constant sensor: {SENSORS[i]} or {SENSORS[j]}")
            correlation = covariances[i][j] / denominator
            cells.append(f"{max(-1.0, min(1.0, correlation)):>19.4f}")
        print(f"{sensor:<20}" + "".join(cells))


def main():
    n = 0
    sums = [0.0] * len(SENSORS)
    frequencies = [Counter() for _ in SENSORS]

    for values in readings():
        n += 1
        for i, value in enumerate(values):
            if not math.isfinite(value):
                raise ValueError(f"Non-finite value in {SENSORS[i]}")
            sums[i] += value
            frequencies[i][value] += 1

    if n < 2:
        raise ValueError("At least two telemetry readings are required")

    means = [total / n for total in sums]
    ranks = [average_ranks(counts) for counts in frequencies]
    rank_mean = (n + 1) / 2
    size = len(SENSORS)
    pearson = [[0.0] * size for _ in range(size)]
    spearman = [[0.0] * size for _ in range(size)]

    for values in readings():
        differences = [value - means[i] for i, value in enumerate(values)]
        rank_differences = [ranks[i][value] - rank_mean for i, value in enumerate(values)]
        for i in range(size):
            for j in range(i, size):
                pearson[i][j] += differences[i] * differences[j]
                spearman[i][j] += rank_differences[i] * rank_differences[j]

    for matrix_values in (pearson, spearman):
        for i in range(size):
            for j in range(i):
                matrix_values[i][j] = matrix_values[j][i]

    print(f"Sensor correlation matrices ({n:,} telemetry readings)")
    matrix("Pearson (linear correlation)", [pearson[i][i] for i in range(size)], pearson)
    matrix("Spearman (rank correlation, ties averaged)", [spearman[i][i] for i in range(size)], spearman)
    print("\nCorrelation calculation: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
