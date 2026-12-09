"""Charging current, current limit and minimum charging current."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.const import EntityCategory, UnitOfElectricCurrent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_MIN_CURRENT, MIN_CURRENT
from .coordinator import GoeConfigEntry
from .entity import GoeEntity

PARALLEL_UPDATES = 1


@dataclass(frozen=True, kw_only=True)
class GoeNumberEntityDescription(NumberEntityDescription):
    """Describe a current setting: the status key it reads and writes, its bound."""

    status_key: str
    max_fn: Callable[[dict[str, Any]], int]
    # Lower bound from the minimum charging current instead of 6 A.
    min_from_minimum: bool = False
    # Only write when the value differs from the charger's.
    write_only_changes: bool = False


NUMBERS: tuple[GoeNumberEntityDescription, ...] = (
    # Volatile (RAM). Its bounds are the minimum charging current and amp, so
    # Home Assistant rejects a value outside before anything is written.
    # Written even when unchanged: no wear, and it re-applies a value the
    # charger dropped.
    GoeNumberEntityDescription(
        key="charging_current",
        translation_key="charging_current",
        status_key="amx",
        device_class=NumberDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        native_step=1,
        mode=NumberMode.SLIDER,
        max_fn=lambda s: int(s["amp"]),
        min_from_minimum=True,
    ),
    # Stored in flash; repeated writes wear it out.
    GoeNumberEntityDescription(
        key="current_limit",
        translation_key="current_limit",
        status_key="amp",
        device_class=NumberDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        native_step=1,
        mode=NumberMode.SLIDER,
        entity_category=EntityCategory.CONFIG,
        max_fn=lambda s: int(s["ama"]),
        write_only_changes=True,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GoeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the current settings of one charger."""
    async_add_entities(
        [
            *(GoeNumber(entry, description) for description in NUMBERS),
            GoeMinimumCurrentNumber(entry, MINIMUM_CURRENT),
        ]
    )


class GoeNumber(GoeEntity, NumberEntity):
    """A current setting of the charger, in whole amperes."""

    entity_description: GoeNumberEntityDescription

    @property
    def native_value(self) -> int:
        """Return the current setting from the last status."""
        return int(self.coordinator.data[self.entity_description.status_key])

    @property
    def native_min_value(self) -> int:
        """Return the lower bound, the minimum charging current where it applies."""
        if not self.entity_description.min_from_minimum:
            return MIN_CURRENT
        # A limit below the minimum would leave no settable value; the limit
        # then is the only one.
        return min(self.coordinator.minimum_current, self.native_max_value)

    @property
    def native_max_value(self) -> int:
        """Return the upper bound from the last status."""
        return self.entity_description.max_fn(self.coordinator.data)

    async def async_set_native_value(self, value: float) -> None:
        """Write the new setting to the charger."""
        # number.set_value does not enforce the step.
        amps = round(value)
        if self.entity_description.write_only_changes and amps == self.native_value:
            return
        await self.coordinator.async_write(self.entity_description.status_key, amps)


# Not a value of the charger: kept in the entry's options, where it survives
# restarts without restore logic. Changing options this way does not reload
# the entry; only the options flow does.
MINIMUM_CURRENT = NumberEntityDescription(
    key="min_charging_current",
    translation_key="min_charging_current",
    device_class=NumberDeviceClass.CURRENT,
    native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
    native_min_value=MIN_CURRENT,
    native_step=1,
    mode=NumberMode.SLIDER,
    entity_category=EntityCategory.CONFIG,
)


class GoeMinimumCurrentNumber(GoeEntity, NumberEntity):
    """The lowest charging current the integration allows and enforces."""

    entity_description: NumberEntityDescription

    @property
    def native_value(self) -> int:
        """Return the stored minimum."""
        return self.coordinator.minimum_current

    @property
    def native_max_value(self) -> int:
        """Return the current limit: a higher minimum could never apply."""
        return int(self.coordinator.data["amp"])

    async def async_set_native_value(self, value: float) -> None:
        """Store the minimum and apply it to the charger at once.

        The refresh polls, and the poll raises a charging current below the
        new minimum; it also updates the bounds of the charging current.
        """
        entry = self.coordinator.config_entry
        self.hass.config_entries.async_update_entry(
            entry, options={**entry.options, CONF_MIN_CURRENT: round(value)}
        )
        await self.coordinator.async_refresh()
