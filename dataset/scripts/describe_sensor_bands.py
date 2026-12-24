import csv
from collections import Counter
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
BANDS = {
    "vibration": (0.5, 2.5, 4.5, 7.0, 15.0),
    "temperature": (25.0, 60.0, 75.0, 85.0, 100.0),
    "motor_load": (0.0, 30.0, 80.0, 100.0, 120.0),
    "coolant_pressure": (0.0, 2.0, 5.0, 7.0, 10.0),
}


def categorize(sensor, value):
    edges = BANDS[sensor]
    if sensor == "coolant_pressure" and value == 0:
        return "zero"
    if sensor == "motor_load":
        if value <= edges[1]:
            return "low"
        if value <= edges[2]:
            return "normal"
        if value <= edges[3]:
            return "high"
        return "overload"
    if sensor == "coolant_pressure":
        if value < edges[1]:
            return "low"
        if value <= edges[2]:
            return "normal"
        if value <= edges[3]:
            return "elevated"
        return "critical"
    if value <= edges[1]:
        return "normal"
    if value <= edges[2]:
        return "attention"
    if value <= edges[3]:
        return "elevated"
    return "critical"


def main():
    counts = {sensor: Counter() for sensor in BANDS}
    records = 0

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            records += 1
            for sensor in BANDS:
                value = float(row[sensor])
                counts[sensor][categorize(sensor, value)] += 1

    print(f"Sensor operating-band distributions ({records:,} readings)")
    for sensor, bands in counts.items():
        print(f"\n{sensor}")
        for band, count in bands.items():
            print(f"  {band}: {count:,} ({count / records * 100:.3f}%)")


if __name__ == "__main__":
    main()
