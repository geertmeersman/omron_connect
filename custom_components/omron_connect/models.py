"""Omron Connect models."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class OmronItem:
    """Omron data item."""

    name: str
    key: str
    type: str
    device_key: str
    device_name: str
    device_model: str
    state: Any
    extra_attributes: dict = field(default_factory=dict)
    unit: str | None = None
    icon: str | None = None
