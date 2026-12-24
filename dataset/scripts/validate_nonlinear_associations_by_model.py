import csv
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
MODELS = ("Atlas CM-400", "Atlas CM-600", "Atlas CM-800 HD")
PAIRS = (
    ("vibration", "temperature"),
    ("motor_load", "temperature"),
    ("coolant_pressure", "temperature"),
)
GROUPS = 10


def readings():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        yield from csv.DictReader(source)


def main():
    sources = tuple(dict.fromkeys(source for source, _ in PAIRS))
    values = {source: [] for source in sources}

    for row in readings():
        for source in sources:
            values[source].append(float(row[source]))

    boundaries = {}
    for source in sources:
        ordered = sorted(values[source])
        n = len(ordered)
        if n < GROUPS:
            raise ValueError("Insufficient readings")
        boundaries[source] = [
            ordered[int((n - 1) * group / GROUPS)]
            for group in range(1, GROUPS)
        ]

    summaries = defaultdict(lambda: [0, 0.0, 0.0])
    for row in readings():
        model = row["machine_model"]
        if model not in MODELS:
            raise ValueError(f"Unexpected model: {model}")
        for source, target in PAIRS:
            x = float(row[source])
            y = float(row[target])
            group = bisect_right(boundaries[source], x)
            result = summaries[(source, target, model, group)]
            result[0] += 1
            result[1] += x
            result[2] += y

    print("Source deciles are defined globally and shared across models.")
    print("Cells show mean target sensor value; n is the group reading count.")
    for source, target in PAIRS:
        print(f"\n{source} -> {target} (mean {target} by global {source} decile)")
        print(f"{'Decile':>6}" + "".join(f"{model:>23}" for model in MODELS))
        for group in range(GROUPS):
            line = f"{group + 1:>6}"
            for model in MODELS:
                count, _, sum_target = summaries[(source, target, model, group)]
                cell = f"{sum_target / count:.3f} (n={count:,})" if count else "n/a"
                line += f"{cell:>23}"
            print(line)

    print("\nPer-model binned sensor associations: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
