import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSORS = ("vibration", "temperature", "motor_load", "coolant_pressure")
MODELS = ("Atlas CM-400", "Atlas CM-600", "Atlas CM-800 HD")
SIZE = len(SENSORS)


def rows():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            yield row["machine_model"], tuple(float(row[sensor]) for sensor in SENSORS)


def average_ranks(frequencies):
    ranks = {}
    previous = 0
    for value, count in sorted(frequencies.items()):
        ranks[value] = previous + (count + 1) / 2
        previous += count
    return ranks


def print_matrix(title, products):
    print(title)
    print(f"{'Sensor':<20}" + "".join(f"{name:>19}" for name in SENSORS))
    for i, sensor in enumerate(SENSORS):
        values = []
        for j in range(SIZE):
            denominator = math.sqrt(products[i][i] * products[j][j])
            if denominator == 0:
                raise ValueError(f"Constant sensor: {sensor} or {SENSORS[j]}")
            value = max(-1.0, min(1.0, products[i][j] / denominator))
            values.append(f"{value:>19.4f}")
        print(f"{sensor:<20}" + "".join(values))


def main():
    counts = Counter()
    sums = {model: [0.0] * SIZE for model in MODELS}
    frequencies = {model: [Counter() for _ in SENSORS] for model in MODELS}

    for model, values in rows():
        if model not in counts and model not in MODELS:
            raise ValueError(f"Unexpected model: {model}")
        counts[model] += 1
        for i, value in enumerate(values):
            if not math.isfinite(value):
                raise ValueError(f"Invalid {SENSORS[i]} value")
            sums[model][i] += value
            frequencies[model][i][value] += 1

    means = {}
    rank_maps = {}
    products = {}
    for model in MODELS:
        if counts[model] < 2:
            raise ValueError(f"Insufficient readings for {model}")
        means[model] = [total / counts[model] for total in sums[model]]
        rank_maps[model] = [average_ranks(group) for group in frequencies[model]]
        products[model] = [[[0.0] * SIZE for _ in range(SIZE)] for _ in range(2)]

    for model, values in rows():
        deviations = [value - means[model][i] for i, value in enumerate(values)]
        rank_mean = (counts[model] + 1) / 2
        ranked = [rank_maps[model][i][value] - rank_mean for i, value in enumerate(values)]
        for kind, differences in enumerate((deviations, ranked)):
            matrix = products[model][kind]
            for i in range(SIZE):
                for j in range(i, SIZE):
                    matrix[i][j] += differences[i] * differences[j]

    for model in MODELS:
        print(f"\n{model} ({counts[model]:,} readings)")
        for kind, title in enumerate(("Pearson", "Spearman (average ranks for ties)")):
            matrix = products[model][kind]
            for i in range(SIZE):
                for j in range(i):
                    matrix[i][j] = matrix[j][i]
            print_matrix(title, matrix)

    print("\nModel correlations: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
