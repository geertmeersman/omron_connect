<img src="https://github.com/geertmeersman/omron_connect/raw/main/custom_components/omron_connect/brand/logo.png"
     alt="Omron Connect"
     align="right"
     style="width: 200px;margin-right: 10px;" />

# Omron Connect for Home Assistant

A Home Assistant integration to monitor your blood pressure and health data from the Omron Connect platform.

---

<!-- [START BADGES] -->
<!-- Please keep comment here to allow auto update -->

[![maintainer](https://img.shields.io/badge/maintainer-Geert%20Meersman-green?style=for-the-badge&logo=github)](https://github.com/geertmeersman)
[![buyme_coffee](https://img.shields.io/badge/Buy%20me%20an%20Omer-donate-yellow?style=for-the-badge&logo=buymeacoffee)](https://www.buymeacoffee.com/geertmeersman)

[![MIT License](https://img.shields.io/github/license/geertmeersman/omron_connect?style=flat-square)](https://github.com/geertmeersman/omron_connect/blob/master/LICENSE)

[![Open your Home Assistant instance and open the repository inside the Home Assistant Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg?style=flat-square)](https://my.home-assistant.io/redirect/hacs_repository/?owner=geertmeersman&repository=omron_connect&category=integration)

[![GitHub issues](https://img.shields.io/github/issues/geertmeersman/omron_connect)](https://github.com/geertmeersman/omron_connect/issues)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](https://github.com/geertmeersman/omron_connect/pulls)

[![Hacs and Hassfest validation](https://github.com/geertmeersman/omron_connect/actions/workflows/validate.yml/badge.svg)](https://github.com/geertmeersman/omron_connect/actions/workflows/validate.yml)
[![Python](https://img.shields.io/badge/Python-FFD43B?logo=python)](https://github.com/geertmeersman/omron_connect/search?l=python)

[![manifest version](https://img.shields.io/github/manifest-json/v/geertmeersman/omron_connect/master?filename=custom_components%2Fomron_connect%2Fmanifest.json)](https://github.com/geertmeersman/omron_connect)
[![github release](https://img.shields.io/github/v/release/geertmeersman/omron_connect?logo=github)](https://github.com/geertmeersman/omron_connect/releases)
[![github release date](https://img.shields.io/github/release-date/geertmeersman/omron_connect)](https://github.com/geertmeersman/omron_connect/releases)
[![github last-commit](https://img.shields.io/github/last-commit/geertmeersman/omron_connect)](https://github.com/geertmeersman/omron_connect/commits)
[![github contributors](https://img.shields.io/github/contributors/geertmeersman/omron_connect)](https://github.com/geertmeersman/omron_connect/graphs/contributors)

<!-- [END BADGES] -->

## Features

| Platform | Entities |
| --- | --- |
| `sensor` | Systolic, Diastolic, Pulse, Last measurement |

### Bundled Lovelace card

The integration ships a built-in Lovelace card that is automatically registered as a resource. No manual installation needed.

```yaml
type: custom:omron-connect-bp-card
device_id: <your_device_id>
```

The card shows:
- Latest systolic, diastolic and pulse values with ESH blood pressure category
- Sparkline chart of the full measurement history
- History table with the last 10 measurements
- AFib and irregular heartbeat badges when detected
- Multilingual: NL, EN, FR, DE

→ Full Lovelace documentation: [docs/lovelace.md](docs/lovelace.md)
→ Entity reference: [docs/entities.md](docs/entities.md)
→ Troubleshooting: [docs/troubleshooting.md](docs/troubleshooting.md)

## Authentication

Omron Connect uses **OTP (One-Time Password)** authentication — no password is stored. During setup:

1. Enter your email address, region and country code
2. A one-time code is sent to your email
3. Enter the code in Home Assistant
4. Tokens are stored securely in HA storage and refreshed automatically

## Installation

### Using [HACS](https://hacs.xyz/) (recommended)

[![Open your Home Assistant instance and open the repository inside the Home Assistant Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg?style=flat-square)](https://my.home-assistant.io/redirect/hacs_repository/?owner=geertmeersman&repository=omron_connect&category=integration)

1. Search for `Omron Connect` in HACS and install it
2. Restart Home Assistant
3. Add the **Omron Connect** integration via Settings → Devices & Services → Add Integration
4. Enter your email, region (`EU`, `US` or `JP`) and country code (e.g. `BE`)
5. Check your email for the OTP code and enter it

### Manual

1. Copy the `custom_components/omron_connect` directory to your `config/custom_components/` folder
2. Restart Home Assistant
3. Add the **Omron Connect** integration via Settings → Devices & Services → Add Integration

## Supported regions

| Region | API URL |
|--------|---------|
| EU | `vlt-mobile-api.prd.eu.ohiomron.eu` |
| US | `vlt-mobile-api.prd.us.ohiomron.com` |
| JP | `vlt-mobile-api.prd.jp.ohiomron.jp` |

## Data storage

All blood pressure measurements are stored locally in HA storage (`omron_connect_{entry_id}`). This means:
- History is preserved across HA restarts
- New measurements are merged with existing history on every update
- Data is never lost even if the Omron cloud removes older records

## Contributions are welcome!

If you want to contribute to this please read the [Contribution guidelines](CONTRIBUTING.md).

## Code origin

The code of this Home Assistant integration has been written by analysing the API calls made by the Omron Connect mobile application to the Omron Connect cloud platform. Goal is to make blood pressure and health data available in Home Assistant for automations and dashboards.

I have no link with Omron Healthcare.

## License

[MIT](LICENSE) © [Geert Meersman](https://github.com/geertmeersman)
