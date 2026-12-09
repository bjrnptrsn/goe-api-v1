"""Binary sensors of a go-eCharger (API v1), derived from the car state."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CAR_STATES
from .coordinator import GoeConfigEntry
from .entity import GoeEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class GoeBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describe a binary sensor and how to read it from the status object."""

    is_on_fn: Callable[[dict[str, Any]], bool | None]


def _car_state_in(status: dict[str, Any], *states: str) -> bool | None:
    """Whether the car state is one of these; unknown like the car state sensor."""
    car_state = CAR_STATES.get(int(status["car"]))
    return None if car_state is None else car_state in states


BINARY_SENSORS: tuple[GoeBinarySensorEntityDescription, ...] = (
    # "Waiting for car" is a plugged-in car that does not draw current yet.
    GoeBinarySensorEntityDescription(
        key="car_connected",
        translation_key="car_connected",
        device_class=BinarySensorDeviceClass.PLUG,
        is_on_fn=lambda s: _car_state_in(s, "charging", "waiting_for_car", "complete"),
    ),
    # Named by its device class.
    GoeBinarySensorEntityDescription(
        key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        is_on_fn=lambda s: _car_state_in(s, "charging"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GoeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the binary sensors of one charger."""
    async_add_entities(
        GoeBinarySensor(entry, description) for description in BINARY_SENSORS
    )


class GoeBinarySensor(GoeEntity, BinarySensorEntity):
    """A yes/no value from the charger's status object."""

    entity_description: GoeBinarySensorEntityDescription

    @property
    def is_on(self) -> bool | None:
        """Return the value from the last status."""
        return self.entity_description.is_on_fn(self.coordinator.data)
