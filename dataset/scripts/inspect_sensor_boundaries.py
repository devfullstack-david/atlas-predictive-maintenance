import csv
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent
SENSOR_LIMITS = {
    "coolant_pressure": 0.0,
    "motor_load": 120.0,
}


def main():
    results = {sensor: Counter() for sensor in SENSOR_LIMITS}
    examples = {sensor: [] for sensor in SENSOR_LIMITS}

    with (DATASET_DIR / "machine_telemetry.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            for sensor, boundary in SENSOR_LIMITS.items():
                if float(row[sensor]) != boundary:
                    continue
                serial = row["serial_number"]
                results[sensor][serial] += 1
                if len(examples[sensor]) < 10:
                    examples[sensor].append(
                        (serial, row["timestamp"], row["vibration"],
                         row["temperature"], row["motor_load"], row["coolant_pressure"])
                    )

    for sensor, boundary in SENSOR_LIMITS.items():
        total = sum(results[sensor].values())
        print(f"\n{sensor} == {boundary:g}: {total:,} readings")
        print("By machine:")
        for serial, count in sorted(results[sensor].items()):
            print(f"  {serial}: {count}")
        print("Examples (machine, timestamp, vibration, temperature, motor_load, coolant_pressure):")
        for example in examples[sensor]:
            print("  " + ", ".join(example))

    print("\nBoundary occurrence review: COMPLETED (interpretation pending)")


if __name__ == "__main__":
    main()
