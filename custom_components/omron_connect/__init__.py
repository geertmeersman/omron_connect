"""Omron Connect integration."""

from __future__ import annotations

from datetime import timedelta
import logging
from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace import DOMAIN as LOVELACE_DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import OmronClient
from .const import (
    CARD_FILENAME,
    CARD_REGISTERED,
    CARD_URL,
    CONF_REGION,
    DEFAULT_REGION,
    DOMAIN,
    UPDATE_INTERVAL,
)
from .exceptions import OmronAuthException, OmronServiceException
from .store import OmronStore

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.BUTTON]


async def _async_register_card(hass: HomeAssistant) -> None:
    """Serve the Lovelace card and register it as a resource."""
    if hass.data.setdefault(DOMAIN, {}).get(CARD_REGISTERED):
        return

    card_path = Path(__file__).parent / "frontend" / CARD_FILENAME
    if not await hass.async_add_executor_job(card_path.is_file):
        _LOGGER.warning("Lovelace card %s not found", card_path)
        return

    try:
        await hass.http.async_register_static_paths(
            [StaticPathConfig(CARD_URL, str(card_path), False)]
        )
    except (HomeAssistantError, RuntimeError, ValueError) as err:
        _LOGGER.error("Could not serve Lovelace card: %s", err)
        return

    hass.data[DOMAIN][CARD_REGISTERED] = True

    from homeassistant.loader import async_get_integration

    integration = await async_get_integration(hass, DOMAIN)
    url = f"{CARD_URL}?v={integration.version}"

    data = hass.data.get(LOVELACE_DOMAIN)
    resources = (
        (
            data.get("resources")
            if isinstance(data, dict)
            else getattr(data, "resources", None)
        )
        if data
        else None
    )

    if resources is None or not hasattr(resources, "async_create_item"):
        _LOGGER.warning(
            "Could not register Lovelace card automatically. Add %s as a JavaScript module under Settings -> Dashboards -> Resources",
            url,
        )
        return

    try:
        await resources.async_get_info()
        existing = [
            item
            for item in (resources.async_items() or [])
            if str(item.get("url", "")).split("?", 1)[0] == CARD_URL
        ]
        if not existing:
            await resources.async_create_item({"res_type": "module", "url": url})
            _LOGGER.debug("Lovelace card registered: %s", url)
        elif existing[0].get("url") != url:
            await resources.async_update_item(existing[0]["id"], {"url": url})
            _LOGGER.debug("Lovelace card updated: %s", url)
    except (HomeAssistantError, KeyError, TypeError, ValueError) as err:
        _LOGGER.warning(
            "Could not register Lovelace card (%s). Add %s manually as a JavaScript module.",
            err,
            url,
        )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Omron from a config entry."""
    await _async_register_card(hass)

    client = OmronClient(
        email=entry.data[CONF_EMAIL],
        region=entry.data.get(CONF_REGION, DEFAULT_REGION),
    )
    client.set_tokens(
        access_token=entry.data["access_token"],
        refresh_token=entry.data["refresh_token"],
    )

    store = OmronStore(hass, entry.entry_id)
    await store.async_load()

    async def _async_update():
        try:
            bp_history = store.get_bp_history()
            data = await hass.async_add_executor_job(client.fetch_data, bp_history)

            new_access, new_refresh = client.tokens
            if new_access and (
                new_access != entry.data.get("access_token")
                or (new_refresh and new_refresh != entry.data.get("refresh_token"))
            ):
                updated_data = {
                    **entry.data,
                    "access_token": new_access,
                    "refresh_token": new_refresh or entry.data.get("refresh_token"),
                }
                hass.config_entries.async_update_entry(entry, data=updated_data)

            new_readings = data.pop("__bp_readings__", [])
            if new_readings and store.update_bp_history(new_readings):
                await store.async_save()
            return data
        except OmronAuthException as err:
            raise ConfigEntryAuthFailed(f"Authentication error: {err}") from err
        except OmronServiceException as err:
            raise UpdateFailed(f"Service error: {err}") from err

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=DOMAIN,
        update_method=_async_update,
        update_interval=timedelta(seconds=UPDATE_INTERVAL),
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove a config entry and clean up stored data."""
    store = OmronStore(hass, entry.entry_id)
    await store.async_remove()
