# Lovelace card

The integration ships a built-in Lovelace card that is automatically registered as a resource when the integration loads. No manual installation needed.

## Card: `custom:omron-connect-bp-card`

```yaml
type: custom:omron-connect-bp-card
device_id: <your_device_id>
show_chart: true
show_history: true
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `device_id` | required | The HA device ID of your Omron Connect account |
| `show_chart` | `true` | Show sparkline chart of systolic, diastolic and pulse |
| `show_history` | `true` | Show history table with last 10 measurements |

### Finding your device_id

1. Go to **Settings → Devices & Services → Omron Connect**
2. Click on your device
3. The device ID is visible in the URL: `.../config/devices/device/<device_id>`

Or use the visual editor — the card editor shows a dropdown of all available Omron Connect devices.

### Features

- **Header**: device name, last measurement date, total measurement count, ESH blood pressure category badge
- **Values**: systolic (red), diastolic (blue), pulse (green) — click for more info
- **AFib / irregular HB badges** when detected
- **Sparkline chart**: trend of all three values over time
- **History table**: last 10 measurements with date, values and ESH category per measurement
- **Multilingual**: NL, EN, FR, DE — follows your HA language setting

### ESH Blood pressure categories

| Category | Systolic | Diastolic | Color |
|----------|----------|-----------|-------|
| Optimal | < 120 | < 80 | Green |
| Normal | < 130 | < 85 | Light green |
| High normal | < 140 | < 90 | Yellow |
| Grade 1 | < 160 | < 100 | Orange |
| Grade 2 | < 180 | < 110 | Red |
| Grade 3 | ≥ 180 | ≥ 110 | Dark red |
