"""Omron Connect persistent store."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
STORAGE_KEY = "omron_{entry_id}"


class OmronStore:
    """Persist Omron data across HA restarts."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        """Initialize store."""
        self._store = Store(
            hass, STORAGE_VERSION, STORAGE_KEY.format(entry_id=entry_id)
        )
        self._data: dict[str, Any] = {}

    async def async_load(self) -> None:
        """Load data from storage."""
        stored = await self._store.async_load()
        self._data = stored or {}
        _LOGGER.debug(
            "Loaded %d BP records from store", len(self._data.get("bp_history", []))
        )

    async def async_save(self) -> None:
        """Save data to storage."""
        await self._store.async_save(self._data)

    def get_bp_history(self) -> list[dict]:
        """Return stored BP history."""
        return self._data.get("bp_history", [])

    def update_bp_history(self, records: list[dict]) -> bool:
        """Merge new records, return True if anything changed."""
        existing = {r["measurementDate"]: r for r in self._data.get("bp_history", [])}
        before = len(existing)
        for r in records:
            existing[r["measurementDate"]] = r
        merged = sorted(
            existing.values(), key=lambda x: x["measurementDate"], reverse=True
        )
        self._data["bp_history"] = merged
        changed = len(existing) != before
        if changed:
            _LOGGER.debug(
                "BP history grew from %d to %d records", before, len(existing)
            )
        return changed

    async def async_remove(self) -> None:
        """Remove stored data."""
        await self._store.async_remove()
