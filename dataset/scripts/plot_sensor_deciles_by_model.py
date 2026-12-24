import csv
from bisect import bisect_right
from collections import defaultdict
from html import escape
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = DATASET_DIR / "validation_charts"
MODELS = ("Atlas CM-400", "Atlas CM-600", "Atlas CM-800 HD")
PAIRS = (
    ("vibration", "temperature"),
    ("motor_load", "temperature"),
    ("coolant_pressure", "temperature"),
)
COLORS = ("#2e86ab", "#e07a5f", "#6a994e")
WIDTH = 1000
HEIGHT = 520
LEFT = 95
RIGHT = 40
TOP = 75
BOTTOM = 105
DECILES = 10


def rows():
    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


def plot(source, target, summaries):
    averages = {
        model: [
            (summaries[(model, decile)][1] / summaries[(model, decile)][0])
            if summaries[(model, decile)][0] else None
            for decile in range(DECILES)
        ]
        for model in MODELS
    }
    readings = [value for series in averages.values() for value in series if value is not None]
    if not readings:
        raise ValueError(f"No readings for {source} / {target}")
    lower = min(readings)
    upper = max(readings)
    padding = max(0.2, (upper - lower) * 0.12)
    lower -= padding
    upper += padding
    plot_width = WIDTH - LEFT - RIGHT
    plot_height = HEIGHT - TOP - BOTTOM

    def x(decile):
        return LEFT + decile * plot_width / (DECILES - 1)

    def y(value):
        return TOP + (upper - value) / (upper - lower) * plot_height

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{LEFT}" y="34" font-size="21" font-family="sans-serif">{escape(source)} vs {escape(target)} by machine model</text>',
        f'<text x="{LEFT}" y="56" font-size="13" fill="#555" font-family="sans-serif">Mean temperature within globally defined source deciles</text>',
    ]
    for tick in range(6):
        value = lower + (upper - lower) * tick / 5
        position = y(value)
        lines.extend([
            f'<line x1="{LEFT}" y1="{position:.1f}" x2="{WIDTH - RIGHT}" y2="{position:.1f}" stroke="#ddd"/>',
            f'<text x="{LEFT - 10}" y="{position + 4:.1f}" text-anchor="end" font-size="12" font-family="sans-serif">{value:.1f}</text>',
        ])
    for decile in range(DECILES):
        lines.append(f'<text x="{x(decile):.1f}" y="{HEIGHT - BOTTOM + 22}" text-anchor="middle" font-size="12" font-family="sans-serif">{decile + 1}</text>')
    lines.extend([
        f'<line x1="{LEFT}" y1="{TOP}" x2="{LEFT}" y2="{HEIGHT - BOTTOM}" stroke="#333"/>',
        f'<line x1="{LEFT}" y1="{HEIGHT - BOTTOM}" x2="{WIDTH - RIGHT}" y2="{HEIGHT - BOTTOM}" stroke="#333"/>',
        f'<text x="{WIDTH / 2}" y="{HEIGHT - 73}" text-anchor="middle" font-size="13" font-family="sans-serif">{escape(source)} decile (shared cutoffs)</text>',
        f'<text x="18" y="60" font-size="12" font-family="sans-serif">Temperature (°C)</text>',
    ])
    for index, model in enumerate(MODELS):
        points = [(x(decile), y(value)) for decile, value in enumerate(averages[model]) if value is not None]
        color = COLORS[index]
        coordinates = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        lines.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        for px, py in points:
            lines.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{color}"/>')
        legend_x = LEFT + index * 305
        lines.extend([
            f'<line x1="{legend_x}" y1="{HEIGHT - 29}" x2="{legend_x + 25}" y2="{HEIGHT - 29}" stroke="{color}" stroke-width="3"/>',
            f'<text x="{legend_x + 33}" y="{HEIGHT - 24}" font-size="13" font-family="sans-serif">{escape(model)}</text>',
        ])
    lines.append("</svg>")
    output = OUTPUT_DIR / f"{source}_temperature_deciles_by_model.svg"
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Created: {output}")


def main():
    values = {source: [] for source, _ in PAIRS}
    for row in rows():
        for source in values:
            values[source].append(float(row[source]))

    limits = {}
    for source, observations in values.items():
        observations.sort()
        n = len(observations)
        if n < DECILES:
            raise ValueError("Insufficient sensor readings")
        limits[source] = [
            observations[int((n - 1) * decile / DECILES)]
            for decile in range(1, DECILES)
        ]

    summaries = {
        pair: defaultdict(lambda: [0, 0.0])
        for pair in PAIRS
    }
    for row in rows():
        model = row["machine_model"]
        if model not in MODELS:
            raise ValueError(f"Unexpected model: {model}")
        for source, target in PAIRS:
            decile = bisect_right(limits[source], float(row[source]))
            group = summaries[(source, target)][(model, decile)]
            group[0] += 1
            group[1] += float(row[target])

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for source, target in PAIRS:
        plot(source, target, summaries[(source, target)])
    print("Decile chart generation: COMPLETED (visual review pending)")


if __name__ == "__main__":
    main()
