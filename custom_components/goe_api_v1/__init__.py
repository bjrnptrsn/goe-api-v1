"""The go-eCharger (API v1) integration."""

from __future__ import annotations

from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import GoeClient
from .coordinator import GoeConfigEntry, GoeCoordinator

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.SWITCH,
]


async def async_setup_entry(hass: HomeAssistant, entry: GoeConfigEntry) -> bool:
    """Set up a charger from a config entry.

    If the charger does not answer, the first refresh raises
    ConfigEntryNotReady and Home Assistant retries the setup by itself.
    """
    client = GoeClient(entry.data[CONF_HOST], async_get_clientsession(hass))
    coordinator = GoeCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GoeConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
