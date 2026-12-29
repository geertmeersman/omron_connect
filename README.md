<img src="https://github.com/geertmeersman/omron_connect/raw/main/custom_components/omron_connect/brand/logo.png"
     alt="Omron Connect"
     align="right"
     style="width: 200px; margin-right: 10px;" />
# Omron Connect for Home Assistant

A Home Assistant integration to monitor your blood pressure and health data from the Omron Connect platform.

[![Maintainer](https://img.shields.io/badge/maintainer-Geert%20Meersman-green?style=for-the-badge&logo=github)](https://github.com/geertmeersman)
[![Buy me an Omer](https://img.shields.io/badge/Buy%20me%20an%20Omer-donate-yellow?style=for-the-badge&logo=buymeacoffee)](https://www.buymeacoffee.com/geertmeersman)

[![MIT License](https://img.shields.io/github/license/geertmeersman/omron_connect?style=flat-square)](https://github.com/geertmeersman/omron_connect/blob/master/LICENSE)
[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg?style=flat-square)](https://github.com/hacs/integration)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg?style=flat-square)](https://my.home-assistant.io/redirect/hacs_repository/?owner=geertmeersman&repository=omron_connect&category=integration)

[![GitHub Issues](https://img.shields.io/github/issues/geertmeersman/omron_connect)](https://github.com/geertmeersman/omron_connect/issues)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](https://github.com/geertmeersman/omron_connect/pulls)

[![Validation Status](https://github.com/geertmeersman/omron_connect/actions/workflows/validate.yml/badge.svg)](https://github.com/geertmeersman/omron_connect/actions/workflows/validate.yml)
[![Python](https://img.shields.io/badge/Python-FFD43B?logo=python)](https://github.com/geertmeersman/omron_connect/search?l=python)
[![Latest Release](https://img.shields.io/github/v/release/geertmeersman/omron_connect?logo=github)](https://github.com/geertmeersman/omron_connect/releases)
[![Downloads (latest release)](https://img.shields.io/github/downloads/geertmeersman/omron_connect/latest/total)](https://github.com/geertmeersman/omron_connect/releases/latest)
[![Last Commit](https://img.shields.io/github/last-commit/geertmeersman/omron_connect)](https://github.com/geertmeersman/omron_connect/commits)

## Features

- 🩺 Blood pressure sensors (systolic, diastolic, pulse)
- 📅 Last measurement sensor
- 💾 Local history storage (preserved across restarts)
- 📥 One-click CSV export of measurement history from the Lovelace card
- ⚠️ AFib and irregular heartbeat detection
- 🔄 Automatic token refresh and built-in OTP re-authentication
- 🌍 Supports EU, US and JP regions

---

## Table of contents

- [Omron Connect for Home Assistant](#omron-connect-for-home-assistant)
  - [Features](#features)
  - [Table of contents](#table-of-contents)
  - [Sensors](#sensors)
  - [Installation](#installation)
    - [Using the Home Assistant Marketplace (recommended)](#using-the-home-assistant-marketplace-recommended)
    - [Manual Installation](#manual-installation)
  - [Authentication](#authentication)
  - [Supported regions](#supported-regions)
  - [Lovelace card](#lovelace-card)
  - [Contributions](#contributions)
  - [Troubleshooting](#troubleshooting)
  - [Code origin](#code-origin)
  - [License](#license)

## Sensors

| Platform | Entities |
| --- | --- |
| `sensor` | Systolic, Diastolic, Pulse, Last measurement |

→ Full entity reference: [docs/entities.md](docs/entities.md)

## Installation

### Using the [Home Assistant Marketplace](https://www.home-assistant.io/integrations/marketplace/) (recommended)

**Click on this button:**

[![Open your Home Assistant instance and open the repository inside the Home Assistant Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg?style=flat-square)](https://my.home-assistant.io/redirect/hacs_repository/?owner=geertmeersman&repository=omron_connect&category=integration)

**or follow these steps:**

1. Simply search for `Omron Connect` in the Home Assistant Marketplace and install it easily.
2. Restart Home Assistant
3. Go to **Settings > Devices & Services > Integrations** and add `Omron Connect`.
4. Enter your email, region (`EU`, `US` or `JP`) and country code (e.g. `BE`).
5. Check your email for the OTP code and enter it.

### Manual Installation

1. Copy the `custom_components/omron_connect` directory to `config/custom_components/omron_connect` in your Home Assistant setup.
2. Restart Home Assistant.
3. Follow steps 3–5 from the Marketplace installation.

---

## Authentication

Omron Connect uses **OTP (One-Time Password)** authentication — no password is stored. During setup:

1. Enter your email address, region and country code
2. A one-time code is sent to your email
3. Enter the code in Home Assistant
4. Tokens are stored securely in HA storage, refreshed automatically and persisted when rotated. If a token expires or is revoked, Home Assistant will prompt you to re-authenticate via OTP without losing your stored history.

---

## Supported regions

| Region | API URL |
|--------|---------|
| EU | `vlt-mobile-api.prd.eu.ohiomron.eu` |
| US | `vlt-mobile-api.prd.us.ohiomron.com` |
| JP | `vlt-mobile-api.prd.jp.ohiomron.jp` |

---

## Lovelace card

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
- **CSV export button** to download the full measurement history directly in your browser (no files saved on the Home Assistant server)
- Multilingual: NL, EN, FR, DE

→ Full Lovelace documentation: [docs/lovelace.md](docs/lovelace.md)

---

## Contributions

Contributions are welcome! Please read the [Contribution Guidelines](CONTRIBUTING.md) before submitting a PR.

---

## Troubleshooting

→ Full troubleshooting guide: [docs/troubleshooting.md](docs/troubleshooting.md)

---

## Code origin

The code of this integration has been written by analysing the API calls made by the Omron Connect mobile application to the Omron Connect cloud platform.

🚨 **Disclaimer:** This project is not affiliated with Omron Healthcare.

---

## License

[MIT](LICENSE) © [Geert Meersman](https://github.com/geertmeersman)
