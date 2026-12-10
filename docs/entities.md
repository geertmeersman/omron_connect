# Entities

## Sensors

All sensors belong to a single device per Omron Connect account.

| Entity | Translation key | Unit | Description |
|--------|----------------|------|-------------|
| `sensor.*_systolic` | `bp_systolic` | mmHg | Latest systolic blood pressure |
| `sensor.*_diastolic` | `bp_diastolic` | mmHg | Latest diastolic blood pressure |
| `sensor.*_pulse` | `bp_pulse` | bpm | Latest pulse |
| `sensor.*_last_measurement` | `bp_last_measurement` | — | Timestamp of the latest measurement |

## Sensor attributes

The `systolic`, `diastolic` and `pulse` sensors all carry a `history` attribute containing the full measurement history fetched from the Omron Connect cloud:

```yaml
history:
  - date: "2024-12-10T14:48:10+00:00"
    systolic: 134
    diastolic: 80
    pulse: 63
    afib: 0
  - date: "2024-03-15T07:29:00+00:00"
    systolic: 137
    diastolic: 81
    pulse: 62
    afib: 0
  ...
```

Additional attributes on the `systolic` sensor:

| Attribute | Description |
|-----------|-------------|
| `measurement_date` | ISO timestamp of the latest measurement |
| `device_model` | Omron device model name |
| `irregular_hb` | Irregular heartbeat flag from device |
| `afib_detection` | Atrial fibrillation detection flag |
| `history` | Full list of all measurements |
