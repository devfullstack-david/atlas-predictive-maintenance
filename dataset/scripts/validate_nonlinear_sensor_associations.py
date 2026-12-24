import csv
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
PAIRS = (
    ("vibration", "temperature"),
    ("motor_load", "temperature"),
    ("coolant_pressure", "temperature"),
)
QUANTILES = 10


def rows():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        yield from csv.DictReader(source)


def quantile_edges(values):
    values.sort()
    n = len(values)
    if n < QUANTILES:
        raise ValueError("Not enough observations")
    return [values[int((n - 1) * fraction / QUANTILES)] for fraction in range(1, QUANTILES)]


def main():
    variables = tuple(dict.fromkeys(source for source, _ in PAIRS))
    source_values = {variable: [] for variable in variables}
    for row in rows():
        for variable in variables:
            source_values[variable].append(float(row[variable]))

    edges = {variable: quantile_edges(values) for variable, values in source_values.items()}
    groups = {(source, target): defaultdict(lambda: [0, 0.0, 0.0])
              for source, target in PAIRS}

    for row in rows():
        for source, target in PAIRS:
            value = float(row[source])
            target_value = float(row[target])
            decile = bisect_right(edges[source], value)
            stats = groups[(source, target)][decile]
            stats[0] += 1
            stats[1] += value
            stats[2] += target_value

    for source, target in PAIRS:
        print(f"\n{source} -> {target}: target means by source quantile")
        print(f"{'Group':>7} {'Count':>12} {'Mean source':>15} {'Mean target':>15}")
        for index in range(QUANTILES):
            count, sum_source, sum_target = groups[(source, target)][index]
            if count:
                print(f"{index + 1:>7} {count:>12,} {sum_source / count:>15.3f} {sum_target / count:>15.3f}")
            else:
                print(f"{index + 1:>7} {0:>12,} {'n/a':>15} {'n/a':>15}")
    print("\nQuantile-binned nonlinear association review: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
