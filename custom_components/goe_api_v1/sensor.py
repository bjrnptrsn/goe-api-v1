"""Sensors of a go-eCharger (API v1)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .const import CAR_STATES
from .coordinator import GoeConfigEntry
from .entity import GoeEntity

PARALLEL_UPDATES = 0

# Code 10 is the charger's catch-all for "other"; any code it does not name
# is reported the same way instead of falling outside the enum options.
ERRORS = {0: "none", 1: "rccb", 3: "phase", 8: "no_ground"}
ERROR_OTHER = "internal"

PHASES = ("L1", "L2", "L3")


@dataclass(frozen=True, kw_only=True)
class GoeSensorEntityDescription(SensorEntityDescription):
    """Describe a sensor and how to read its value from the status object."""

    value_fn: Callable[[dict[str, Any]], StateType]


def _energy_total(status: dict[str, Any]) -> float | None:
    """Lifetime energy in kWh; 0 means no reading.

    A total_increasing sensor that drops to 0 counts as a meter reset, and the
    next reading would add the whole lifetime energy to the statistics again.
    """
    value = int(status["eto"])
    return value / 10 if value else None


def _temperature(status: dict[str, Any]) -> float:
    """Highest of the temperature probes (`tma`), else `tmp`.

    Firmware 042 reports a fixed `tmp`. What the probes in `tma` measure is
    undocumented; for a charger the hottest point is what matters. `tma` is
    missing from the documentation for firmware 033, so older firmware falls
    back to `tmp`.
    """
    probes = [value for value in status.get("tma") or [] if value is not None]
    if probes:
        return float(max(probes))
    return float(status["tmp"])


def _cable_current(status: dict[str, Any]) -> int | None:
    """Current coding of the cable in A; 0 means no cable."""
    return int(status["cbl"]) or None


def _phase_sensors(phase: int) -> tuple[GoeSensorEntityDescription, ...]:
    """Voltage, current, power and power factor of one phase (0-based)."""
    name = PHASES[phase]
    suffix = name.lower()
    placeholders = {"phase": name}
    return (
        GoeSensorEntityDescription(
            key=f"voltage_{suffix}",
            translation_key="voltage_phase",
            translation_placeholders=placeholders,
            device_class=SensorDeviceClass.VOLTAGE,
            state_class=SensorStateClass.MEASUREMENT,
            native_unit_of_measurement=UnitOfElectricPotential.VOLT,
            suggested_display_precision=0,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            value_fn=lambda s: int(s["nrg"][phase]),
        ),
        GoeSensorEntityDescription(
            key=f"current_{suffix}",
            translation_key="current_phase",
            translation_placeholders=placeholders,
            device_class=SensorDeviceClass.CURRENT,
            state_class=SensorStateClass.MEASUREMENT,
            native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            suggested_display_precision=1,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            value_fn=lambda s: int(s["nrg"][4 + phase]) / 10,
        ),
        GoeSensorEntityDescription(
            key=f"power_{suffix}",
            translation_key="power_phase",
            translation_placeholders=placeholders,
            device_class=SensorDeviceClass.POWER,
            state_class=SensorStateClass.MEASUREMENT,
            native_unit_of_measurement=UnitOfPower.WATT,
            suggested_unit_of_measurement=UnitOfPower.KILO_WATT,
            suggested_display_precision=1,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            value_fn=lambda s: int(s["nrg"][7 + phase]) * 100,
        ),
        GoeSensorEntityDescription(
            key=f"power_factor_{suffix}",
            translation_key="power_factor_phase",
            translation_placeholders=placeholders,
            device_class=SensorDeviceClass.POWER_FACTOR,
            state_class=SensorStateClass.MEASUREMENT,
            native_unit_of_measurement=PERCENTAGE,
            suggested_display_precision=0,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            value_fn=lambda s: int(s["nrg"][12 + phase]),
        ),
    )


SENSORS: tuple[GoeSensorEntityDescription, ...] = (
    # Native W, shown in kW: the suggested unit fixes the statistics unit when
    # the entity is created, so they continue an existing kW statistic.
    GoeSensorEntityDescription(
        key="power",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
        suggested_unit_of_measurement=UnitOfPower.KILO_WATT,
        suggested_display_precision=2,
        value_fn=lambda s: int(s["nrg"][11]) * 10,
    ),
    GoeSensorEntityDescription(
        key="energy_total",
        translation_key="energy_total",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        suggested_display_precision=1,
        value_fn=_energy_total,
    ),
    GoeSensorEntityDescription(
        key="session_energy",
        translation_key="session_energy",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        suggested_display_precision=2,
        # Deca-watt-seconds: 360 000 dWs = 1 kWh.
        value_fn=lambda s: int(s["dws"]) / 360_000,
    ),
    GoeSensorEntityDescription(
        key="car_state",
        translation_key="car_state",
        device_class=SensorDeviceClass.ENUM,
        options=list(CAR_STATES.values()),
        value_fn=lambda s: CAR_STATES.get(int(s["car"])),
    ),
    GoeSensorEntityDescription(
        key="error",
        translation_key="error",
        device_class=SensorDeviceClass.ENUM,
        options=[*ERRORS.values(), ERROR_OTHER],
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda s: ERRORS.get(int(s["err"]), ERROR_OTHER),
    ),
    GoeSensorEntityDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_temperature,
    ),
    GoeSensorEntityDescription(
        key="reboots",
        translation_key="reboots",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda s: int(s["rbc"]),
    ),
    *(sensor for phase in range(len(PHASES)) for sensor in _phase_sensors(phase)),
    GoeSensorEntityDescription(
        key="cable_current",
        translation_key="cable_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=_cable_current,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GoeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of one charger."""
    async_add_entities(GoeSensor(entry, description) for description in SENSORS)


class GoeSensor(GoeEntity, SensorEntity):
    """A value from the charger's status object."""

    entity_description: GoeSensorEntityDescription

    @property
    def native_value(self) -> StateType:
        """Return the converted value from the last status."""
        return self.entity_description.value_fn(self.coordinator.data)
