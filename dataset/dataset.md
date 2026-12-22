# Atlas Steelworks — Dataset specification

## Machine telemetry (machine_telemetry.csv)
One reading per machine per hour. Single Brazilian plant; timestamps use São Paulo time (UTC-03:00), consistently across both files.

| Field | Definition |
|---|---|
| serial_number | Unique machine identifier: ATLAS-CM400-01 through 04, ATLAS-CM600-01 through 03, ATLAS-CM800HD-01 through 03. |
| machine_model | Atlas CM-400, Atlas CM-600, Atlas CM-800 HD. |
| timestamp | Date and time of reading. |
| vibration | Vibration velocity, mm/s RMS. |
| temperature | Motor housing temperature, °C. |
| operating_hours | Cumulative actual operating hours since installation; never reset after maintenance. |
| motor_load | Percentage of nominal motor load. |
| coolant_pressure | Coolant pressure in bar. |

## Synthetic value ranges

| Measurement | Normal / low | Attention / high | Critical / overload |
|---|---|---|---|
| Vibration (mm/s RMS) | 0.5–2.5 normal | >2.5–4.5 attention; >4.5–7 elevated | >7–15 |
| Temperature (°C) | 25–60 normal | >60–75 attention; >75–85 elevated | >85–100 |
| Motor load (%) | 0–30 low; >30–80 normal | >80–100 high | >100–120 overload |
| Coolant pressure (bar) | 0 off; >0 and <2 low; 2–5 normal | >5–7 elevated | >7–10 |

Initial operating hours: new machines 0–5,000; intermediate >5,000–15,000; older >15,000–30,000. The counter may exceed 30,000. Two eight-hour shifts Monday–Friday, up to 16 operating hours per day, excluding downtime and idle periods.

These ranges are simulation parameters, not certified equipment limits. Normal operating measurements should predominate. Motor load, temperature and vibration may correlate; overloads are uncommon and temporary. Coolant pressure may be zero when off. Failure signatures vary by model and machine; not every failure has a detectable precursor. Exact distributions and idle-state handling remain to be defined.

## Machine events (machine_events.csv)

| Field | Definition |
|---|---|
| event_id | Unique sequential integer starting at 1. |
| serial_number | Same machine identifier as telemetry. |
| event_type | failure or maintenance. |
| failure_type | One of the six categories below for failures; empty for maintenance. |
| start_timestamp | Event start date and time. |
| end_timestamp | Event end date and time; initial dataset contains completed events only. |

Failure categories: SPINDLE_FAILURE, TOOL_FAILURE, COOLING_SYSTEM_FAILURE, MOTOR_AXIS_FAILURE, LUBRICATION_FAILURE, OPERATOR_SETUP_ERROR. Operator setup errors may have no detectable sensor precursor.

## Integration and validation
Join by serial number and time. Use only information available before the prediction cutoff for model features. Validate unique telemetry keys (serial_number, timestamp), unique event IDs, matching serial numbers, consistent model mapping, valid timestamps and event end >= start, permitted categories and measurement ranges. Exact generation distributions, simulation dates and cleaning implementation remain pending. The CSVs currently contain headers only.
