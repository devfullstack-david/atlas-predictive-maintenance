import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from collections import Counter

TIMEZONE = timezone(timedelta(hours=-3))
READING_INTERVAL = timedelta(minutes=5)
SIMULATION_END = datetime(2026, 12, 23, tzinfo=TIMEZONE)
RULES = [
    ('SPINDLE_FAILURE', 15, 0.9, (24, 72), (8, 48), (6, 12, 12, 0)),
    ('TOOL_FAILURE', 30, 0.7, (2, 16), (0.5, 2), (4, 8, 35, 0)),
    ('COOLING_SYSTEM_FAILURE', 20, 0.75, (4, 24), (2, 8), (1, 10, 8, -3)),
    ('MOTOR_AXIS_FAILURE', 10, 0.9, (48, 120), (8, 48), (5, 25, 35, 0)),
    ('LUBRICATION_FAILURE', 15, 0.85, (16, 72), (2, 12), (3, 30, 30, 0)),
    ('OPERATOR_SETUP_ERROR', 10, 0, (0, 0), (0.25, 2), (0, 0, 0, 0)),
]
TELEMETRY_FIELDS = [
    'serial_number',
    'machine_model',
    'timestamp',
    'vibration',
    'temperature',
    'operating_hours',
    'motor_load',
    'coolant_pressure',
]
EVENT_FIELDS = [
    'event_id',
    'serial_number',
    'event_type',
    'failure_type',
    'start_timestamp',
    'end_timestamp',
    'maintenance_type',
]

def clip(value, minimum, maximum):
    return round(max(minimum, min(maximum, value)), 3)

def generate(output_dir, seed):
    random_generator = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = [output_dir / 'machine_telemetry.csv', output_dir / 'machine_events.csv']
    for path, fields in zip(paths, (TELEMETRY_FIELDS, EVENT_FIELDS)):
        if path.exists():
            with path.open(newline='') as csv_file:
                reader = csv.reader(csv_file)
                if next(reader, None) != fields or next(reader, None) is not None:
                    raise FileExistsError(f'{path} already contains data or has an unexpected header.')
    events = []
    counts = Counter()
    rows = 0
    with paths[0].open('w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(TELEMETRY_FIELDS)
        for model, code, machine_count, start in [('Atlas CM-400', 'CM400', 4, (2024, 1, 1)), ('Atlas CM-600', 'CM600', 3, (2025, 2, 1)), ('Atlas CM-800 HD', 'CM800HD', 3, (2026, 1, 1))]:
            for machine_index in range(1, machine_count + 1):
                serial_number = f'ATLAS-{code}-{machine_index:02}'
                timestamp = datetime(*start, 6, tzinfo=TIMEZONE)
                initial = random_generator.uniform(0, 30000) if code == 'CM400' else 0
                operating_ticks = 0
                next_preventive = round(random_generator.uniform(450, 550) * 12)
                downtime_end = timestamp
                recovery = 0
                wear = 0.0
                noise = 0.0

                def schedule():
                    rule = random_generator.choices(RULES, weights=[r[1] for r in RULES])[0]
                    interval = round(random_generator.uniform(300, 450) * 12 / (1 + min((initial + operating_ticks / 12) / 30000, 1) * 0.12))
                    window = round(random_generator.uniform(*rule[3]) * 12) if random_generator.random() < rule[2] else 0
                    severity = random_generator.choices([0.35, 0.7, 1.2], [25, 50, 25])[0]
                    return (operating_ticks + interval, rule, window, severity)
                failure_due, rule, window, severity = schedule()
                while timestamp < SIMULATION_END:
                    if timestamp.weekday() >= 5 or not 6 <= timestamp.hour < 22 or timestamp < downtime_end:
                        timestamp += READING_INTERVAL
                        continue
                    if operating_ticks >= failure_due or operating_ticks >= next_preventive:
                        failure = operating_ticks >= failure_due
                        hours = random_generator.uniform(*rule[4]) if failure else random_generator.triangular(2, 8, 2)
                        finish = timestamp + READING_INTERVAL * max(1, round(hours * 12))
                        if finish >= SIMULATION_END:
                            break
                        if failure:
                            events.append((serial_number, 'FAILURE', rule[0], timestamp, finish, ''))
                            counts[rule[0]] += 1
                            events.append((serial_number, 'MAINTENANCE', '', timestamp, finish, 'CORRECTIVE'))
                            wear *= 0.25
                            failure_due, rule, window, severity = schedule()
                        else:
                            events.append((serial_number, 'MAINTENANCE', '', timestamp, finish, 'PREVENTIVE'))
                            next_preventive = operating_ticks + round(random_generator.uniform(450, 550) * 12)
                            wear *= 0.5
                            if window and failure_due - operating_ticks < window:
                                failure_due += round((window - (failure_due - operating_ticks)) * 0.5)
                        downtime_end = finish
                        recovery = random_generator.randint(3, 12)
                        timestamp = finish
                        continue
                    progress = max(0, 1 - (failure_due - operating_ticks) / window) if window else 0
                    factor = progress * severity * random_generator.uniform(0.7, 1.3)
                    wear = min(1, wear + 4e-05)
                    noise = 0.85 * noise + random_generator.gauss(0, 0.35)
                    vibration_shift, temperature_shift, load_shift, pressure_shift = rule[5]
                    pressure_shift = pressure_shift if machine_index % 3 else -pressure_shift
                    load0 = 55 + noise * 8 + random_generator.gauss(0, 7)
                    warm = min(1, (timestamp.hour * 60 + timestamp.minute - 360) / 60)
                    transient = random_generator.gauss(0, 0.4) if recovery else 0
                    values = [clip(1.4 + wear + noise * 0.3 + random_generator.gauss(0, 0.2) + vibration_shift * factor + transient, 0.5, 15), clip(32 + warm * 12 + 0.15 * (load0 - 55) + wear * 4 + random_generator.gauss(0, 1.5) + temperature_shift * factor, 25, 100), round(initial + operating_ticks / 12, 6), clip(load0 + load_shift * factor, 0, 120), clip(3.5 + noise * 0.2 + random_generator.gauss(0, 0.25) + pressure_shift * factor, 0, 10)]
                    writer.writerow([serial_number, model, timestamp.isoformat(), *values])
                    rows += 1
                    operating_ticks += 1
                    recovery = max(0, recovery - 1)
                    timestamp += READING_INTERVAL
    events.sort(key=lambda event: (event[3], event[0], event[1]))
    with paths[1].open('w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(EVENT_FIELDS)
        for event_id, event in enumerate(events, 1):
            writer.writerow([event_id, *event[:3], event[3].isoformat(), event[4].isoformat(), event[5]])
    print(f'Telemetry: {rows}; events: {len(events)}; failures: {sum(counts.values())}; categories: {dict(counts)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate synthetic Atlas Steelworks data')
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--seed', type=int, default=42)
    arguments = parser.parse_args()
    generate(arguments.output_dir, arguments.seed)
