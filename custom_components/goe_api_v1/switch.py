"""Charging allowed switch of a go-eCharger (API v1)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import GoeConfigEntry
from .entity import GoeEntity

PARALLEL_UPDATES = 1

ALLOW_CHARGING = SwitchEntityDescription(
    key="allow_charging", translation_key="allow_charging"
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GoeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the charging switch of one charger."""
    async_add_entities([GoeAllowChargingSwitch(entry, ALLOW_CHARGING)])


class GoeAllowChargingSwitch(GoeEntity, SwitchEntity):
    """Whether the charger may charge the car (`alw`)."""

    @property
    def is_on(self) -> bool:
        """Return whether charging is allowed."""
        return int(self.coordinator.data["alw"]) == 1

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Allow charging."""
        await self.coordinator.async_write("alw", 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop charging."""
        await self.coordinator.async_write("alw", 0)
