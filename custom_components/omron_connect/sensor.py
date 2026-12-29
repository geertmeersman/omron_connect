"""Omron Connect sensor platform."""

from __future__ import annotations

import logging

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .client import format_entity_name
from .const import DOMAIN
from .models import OmronItem

_LOGGER = logging.getLogger(__name__)

SENSOR_STATE_CLASS = {
    "blood_pressure": SensorStateClass.MEASUREMENT,
    "timestamp": None,
}

# Maps item key suffix → translation_key
BP_TRANSLATION_KEYS = {
    "bp_systolic": "bp_systolic",
    "bp_diastolic": "bp_diastolic",
    "bp_pulse": "bp_pulse",
    "bp_last_measurement": "bp_last_measurement",
}

BP_ITEM_SUFFIXES = (
    "bp_systolic",
    "bp_diastolic",
    "bp_pulse",
    "bp_last_measurement",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Omron sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    email = entry.data[CONF_EMAIL]

    expected_keys = [
        format_entity_name(f"{email} {suffix}") for suffix in BP_ITEM_SUFFIXES
    ]
    extra_keys = [key for key in (coordinator.data or {}) if key not in expected_keys]

    entities = [
        OmronSensor(coordinator, item_key, entry)
        for item_key in [*expected_keys, *extra_keys]
    ]
    async_add_entities(entities)


class OmronSensor(CoordinatorEntity, SensorEntity):
    """Omron sensor entity."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, item_key: str, entry: ConfigEntry) -> None:
        """Initialize OmronSensor."""
        super().__init__(coordinator)
        self._item_key = item_key
        self._entry = entry

        # Determine translation key from the last segment after _bp_
        suffix = item_key.split("_bp_", 1)[-1] if "_bp_" in item_key else None
        full_key = f"bp_{suffix}" if suffix else None
        self._translation_key = full_key if full_key in BP_TRANSLATION_KEYS else None

    @property
    def _item(self) -> OmronItem | None:
        return self.coordinator.data.get(self._item_key)

    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{DOMAIN}_{self._entry.data[CONF_EMAIL]}_{self._item_key}"

    @property
    def translation_key(self) -> str | None:
        """Return translation key."""
        return self._translation_key

    @property
    def native_value(self):
        """Return native value."""
        item = self._item
        return item.state if item else None

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Return unit of measurement."""
        item = self._item
        return item.unit if item else None

    @property
    def icon(self) -> str | None:
        """Return icon."""
        item = self._item
        return item.icon if item else None

    @property
    def state_class(self) -> SensorStateClass | None:
        """Return state class."""
        item = self._item
        return SENSOR_STATE_CLASS.get(item.type) if item else None

    @property
    def extra_state_attributes(self) -> dict:
        """Return extra state attributes."""
        item = self._item
        return item.extra_attributes if item else {}

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info."""
        item = self._item
        if item:
            return DeviceInfo(
                identifiers={(DOMAIN, item.device_key)},
                name=item.device_name,
                model=item.device_model,
                manufacturer="Omron",
            )
        email = self._entry.data[CONF_EMAIL]
        return DeviceInfo(
            identifiers={(DOMAIN, format_entity_name(f"omron_{email}"))},
            name=f"Omron {email}",
            model="Omron Connect",
            manufacturer="Omron",
        )
