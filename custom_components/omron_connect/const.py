"""Omron Connect constants."""

DOMAIN = "omron_connect"
PLATFORMS = ["sensor"]

# API base URLs per region
BASE_URLS = {
    "EU": "https://vlt-mobile-api.prd.eu.ohiomron.eu/prd",
    "US": "https://vlt-mobile-api.prd.us.ohiomron.com/prd",
    "JP": "https://vlt-mobile-api.prd.jp.ohiomron.jp/prd",
}

DEFAULT_REGION = "EU"
APP_NAME = "OCM"

REQUEST_TIMEOUT = 30
UPDATE_INTERVAL = 3600  # 1 hour

CONF_REGION = "region"

CARD_FILENAME = "omron-connect-bp-card.js"
CARD_URL = "/omron_connect/omron-connect-bp-card.js"
CARD_REGISTERED = "card_registered"
