import csv
from collections import defaultdict
from html import escape
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = DATASET_DIR / "validation_charts"
MODELS = ("Atlas CM-400", "Atlas CM-600", "Atlas CM-800 HD")
SENSORS = {
    "vibration": (0.5, 15.0),
    "temperature": (25.0, 100.0),
    "motor_load": (0.0, 120.0),
    "coolant_pressure": (0.0, 10.0),
}
COLORS = ("#2e86ab", "#e07a5f", "#6a994e")
BINS = 40
WIDTH = 1040
HEIGHT = 500
LEFT = 80
RIGHT = 25
TOP = 75
BOTTOM = 75


def plot(sensor, values, totals):
    maximum = max(count / totals[model] for model, group in values.items() for count in group)
    plot_width = WIDTH - LEFT - RIGHT
    plot_height = HEIGHT - TOP - BOTTOM
    minimum, limit = SENSORS[sensor]
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{LEFT}" y="32" font-size="20" font-family="sans-serif">{escape(sensor)} — readings by machine model</text>',
        f'<line x1="{LEFT}" y1="{TOP}" x2="{LEFT}" y2="{HEIGHT-BOTTOM}" stroke="#333"/>',
        f'<line x1="{LEFT}" y1="{HEIGHT-BOTTOM}" x2="{WIDTH-RIGHT}" y2="{HEIGHT-BOTTOM}" stroke="#333"/>',
    ]
    for tick in range(5):
        y = TOP + plot_height * tick / 4
        percentage = maximum * (1 - tick / 4) * 100
        lines.extend([
            f'<line x1="{LEFT}" y1="{y:.1f}" x2="{WIDTH-RIGHT}" y2="{y:.1f}" stroke="#ddd"/>',
            f'<text x="{LEFT-8}" y="{y+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="12">{percentage:.1f}%</text>',
        ])
    for tick in range(6):
        x = LEFT + plot_width * tick / 5
        value = minimum + (limit - minimum) * tick / 5
        lines.append(f'<text x="{x:.1f}" y="{HEIGHT-BOTTOM+22}" text-anchor="middle" font-family="sans-serif" font-size="12">{value:.1f}</text>')

    for index, model in enumerate(MODELS):
        counts = values[model]
        points = []
        for bin_index, count in enumerate(counts):
            x = LEFT + plot_width * (bin_index + 0.5) / BINS
            y = TOP + plot_height * (1 - count / totals[model] / maximum)
            points.append(f"{x:.1f},{y:.1f}")
        color = COLORS[index]
        lines.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        legend_x = LEFT + index * 300
        lines.extend([
            f'<line x1="{legend_x}" y1="{HEIGHT-25}" x2="{legend_x+20}" y2="{HEIGHT-25}" stroke="{color}" stroke-width="3"/>',
            f'<text x="{legend_x+27}" y="{HEIGHT-20}" font-family="sans-serif" font-size="13">{escape(model)}</text>',
        ])

    lines.extend([
        f'<text x="{WIDTH/2}" y="{HEIGHT-48}" font-family="sans-serif" font-size="12" text-anchor="middle">Sensor value</text>',
        '<text x="18" y="55" font-family="sans-serif" font-size="12">Share per bin</text>',
        '</svg>',
    ])
    output = OUTPUT_DIR / f"{sensor}_histogram.svg"
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Created: {output}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    counts = {sensor: {model: [0] * BINS for model in MODELS} for sensor in SENSORS}
    totals = defaultdict(int)

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            model = row["machine_model"]
            if model not in MODELS:
                raise ValueError(f"Unexpected model: {model}")
            totals[model] += 1
            for sensor, (minimum, maximum) in SENSORS.items():
                value = float(row[sensor])
                bin_index = max(0, min(BINS - 1, int((value - minimum) / (maximum - minimum) * BINS)))
                counts[sensor][model][bin_index] += 1

    for sensor in SENSORS:
        plot(sensor, counts[sensor], totals)
    print("Histogram generation: COMPLETED (visual review pending)")


if __name__ == "__main__":
    main()
