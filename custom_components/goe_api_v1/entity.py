"""Base entity for the go-eCharger (API v1) integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import GoeConfigEntry, GoeCoordinator


class GoeEntity(CoordinatorEntity[GoeCoordinator]):
    """An entity of one charger, keyed by its serial number."""

    _attr_has_entity_name = True

    def __init__(self, entry: GoeConfigEntry, description: EntityDescription) -> None:
        """Attach the entity to the charger's device."""
        super().__init__(entry.runtime_data)
        self.entity_description = description
        # The config flow always sets the serial number as unique_id.
        serial = str(entry.unique_id)
        self._attr_unique_id = f"{serial}_{description.key}"
        # No configuration_url: the charger has no web interface. No hardware
        # version: V1 and V2 cannot be told apart from the status object.
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, serial)},
            manufacturer="go-e",
            model="go-eCharger",
            name=f"go-eCharger {serial}",
            serial_number=serial,
            sw_version=str(entry.runtime_data.data["fwv"]),
        )
