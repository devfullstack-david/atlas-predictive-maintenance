import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
PAIRS = tuple((i, j) for i in range(len(SENSORS)) for j in range(i + 1, len(SENSORS)))


def rows():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            yield row["serial_number"], tuple(float(row[sensor]) for sensor in SENSORS)


def average_ranks(frequencies):
    ranks = {}
    previous = 0
    for value, count in sorted(frequencies.items()):
        ranks[value] = previous + (count + 1) / 2
        previous += count
    return ranks


def correlation(matrix, i, j):
    divisor = math.sqrt(matrix[i][i] * matrix[j][j])
    if divisor == 0:
        raise ValueError(f"Constant sensor: {SENSORS[i]} or {SENSORS[j]}")
    return max(-1.0, min(1.0, matrix[i][j] / divisor))


def main():
    counts = Counter()
    sums = defaultdict(lambda: [0.0] * len(SENSORS))
    frequencies = defaultdict(lambda: [Counter() for _ in SENSORS])

    for machine, values in rows():
        counts[machine] += 1
        for i, value in enumerate(values):
            if not math.isfinite(value):
                raise ValueError(f"Invalid {SENSORS[i]} value")
            sums[machine][i] += value
            frequencies[machine][i][value] += 1

    means = {}
    rank_maps = {}
    matrices = {}
    size = len(SENSORS)

    for machine in counts:
        if counts[machine] < 2:
            raise ValueError(f"Insufficient readings for {machine}")
        means[machine] = [total / counts[machine] for total in sums[machine]]
        rank_maps[machine] = [average_ranks(f) for f in frequencies[machine]]
        matrices[machine] = [[[0.0] * size for _ in range(size)] for _ in range(2)]

    for machine, values in rows():
        rank_mean = (counts[machine] + 1) / 2
        differences = (
            [value - means[machine][i] for i, value in enumerate(values)],
            [rank_maps[machine][i][value] - rank_mean for i, value in enumerate(values)],
        )
        for kind, deviations in enumerate(differences):
            matrix = matrices[machine][kind]
            for i in range(size):
                matrix[i][i] += deviations[i] * deviations[i]
                for j in range(i + 1, size):
                    matrix[i][j] += deviations[i] * deviations[j]

    for machine in sorted(counts):
        print(f"\n{machine} ({counts[machine]:,} readings)")
        print(f"{'Sensor pair':<45} {'Pearson':>10} {'Spearman':>10}")
        for i, j in PAIRS:
            pearson = correlation(matrices[machine][0], i, j)
            spearman = correlation(matrices[machine][1], i, j)
            print(f"{SENSORS[i] + ' / ' + SENSORS[j]:<45} {pearson:>10.4f} {spearman:>10.4f}")

    print("\nIndividual machine correlations: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
