"""Omron Connect button platform."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Omron buttons."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    # One refresh button per device_key found in coordinator data
    seen = set()
    buttons = []
    for item in coordinator.data.values():
        if item.device_key not in seen:
            seen.add(item.device_key)
            buttons.append(OmronRefreshButton(coordinator, entry, item.device_key, item.device_name, item.device_model))
    async_add_entities(buttons)


class OmronRefreshButton(CoordinatorEntity, ButtonEntity):
    """Button to trigger a data refresh."""

    _attr_has_entity_name = True
    _attr_translation_key = "refresh"

    def __init__(self, coordinator, entry: ConfigEntry, device_key: str, device_name: str, device_model: str) -> None:
        """Initialize OmronRefreshButton."""
        super().__init__(coordinator)
        self._entry = entry
        self._device_key = device_key
        self._attr_unique_id = f"{DOMAIN}_{entry.data[CONF_EMAIL]}_{device_key}_refresh"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_key)},
            name=device_name,
            model=device_model,
            manufacturer="Omron",
        )

    async def async_press(self) -> None:
        """Handle button press."""
        await self.coordinator.async_request_refresh()
