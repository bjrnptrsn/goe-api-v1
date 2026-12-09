"""Status polling for one charger."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import GoeClient, GoeError
from .const import (
    CONF_MIN_CURRENT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    LOGGER,
    MIN_CURRENT,
    UNREACHABLE_ISSUE_AFTER,
    UNREACHABLE_SINCE,
)

type GoeConfigEntry = ConfigEntry[GoeCoordinator]


class GoeCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Poll `/status` and share the result with all entities of a charger.

    A failed poll marks the data as stale, so the entities become unavailable
    instead of showing the last known values: an automation must never act on
    a charging current or car state the charger no longer reports.
    """

    config_entry: GoeConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: GoeConfigEntry, client: GoeClient
    ) -> None:
        """Set up polling at the interval from the options."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                seconds=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
        )
        self.client = client
        self._enforce_failed = False

    @property
    def minimum_current(self) -> int:
        """Return the minimum charging current; entries without one get 6 A."""
        minimum: int = self.config_entry.options.get(CONF_MIN_CURRENT, MIN_CURRENT)
        return minimum

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch the current status.

        This also runs the first refresh at setup, so an outage is tracked
        while the entry is in setup-retry as well.
        """
        try:
            status = await self.client.async_get_status()
        except GoeError as err:
            self._async_track_outage()
            raise UpdateFailed(str(err)) from err
        self.hass.data.get(UNREACHABLE_SINCE, {}).pop(self.config_entry.entry_id, None)
        ir.async_delete_issue(self.hass, DOMAIN, self._unreachable_issue_id)
        return await self._async_enforce_minimum(status)

    async def _async_enforce_minimum(self, status: dict[str, Any]) -> dict[str, Any]:
        """Raise a charging current below the minimum to the minimum.

        The user chose the minimum, so a lower value from elsewhere (go-e app,
        another controller) is lifted at the next poll; setting a higher
        minimum refreshes at once. At most the current limit: the charger
        ignores `amx` above `amp`. A failed write leaves the status as read;
        the next poll tries again.
        """
        target = min(self.minimum_current, int(status["amp"]))
        if int(status["amx"]) >= target:
            self._enforce_failed = False
            return status
        try:
            await self.client.async_set("amx", target)
        except GoeError as err:
            # Once per streak of failures, not on every poll.
            if not self._enforce_failed:
                LOGGER.warning(
                    "Could not raise the charging current to the minimum of %s A: %s",
                    target,
                    err,
                )
                self._enforce_failed = True
            return status
        self._enforce_failed = False
        LOGGER.info(
            "Raised the charging current from %s A to the minimum of %s A",
            status["amx"],
            target,
        )
        return {**status, "amx": str(target)}

    @callback
    def _async_track_outage(self) -> None:
        """Note when the outage began and raise a repair issue once it lasts."""
        entry = self.config_entry
        now = dt_util.utcnow()
        since = self.hass.data.setdefault(UNREACHABLE_SINCE, {}).setdefault(
            entry.entry_id, now
        )
        if now - since < UNREACHABLE_ISSUE_AFTER:
            return
        # Creating it again on every failed poll only replaces it.
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            self._unreachable_issue_id,
            config_entry_id=entry.entry_id,
            is_fixable=False,
            # After a restart the outage is counted afresh.
            is_persistent=False,
            severity=ir.IssueSeverity.ERROR,
            translation_key="unreachable",
            translation_placeholders={
                "name": entry.title,
                "host": entry.data[CONF_HOST],
                "minutes": str(int(UNREACHABLE_ISSUE_AFTER.total_seconds() // 60)),
            },
        )

    @property
    def _unreachable_issue_id(self) -> str:
        """Return the ID of this entry's repair issue for a silent charger."""
        return f"unreachable_{self.config_entry.entry_id}"

    async def async_write(self, key: str, value: int) -> None:
        """Write one key and show the written value until the next poll.

        The charger reports the written value at once, but the car's charger
        takes a few seconds to follow with current and power, so an immediate
        status request would show the new setting next to the old power.
        Setting the data also moves the next poll one full interval ahead;
        that poll shows what the charger took and what the car draws.

        The other values come from the last poll and are never stale here:
        Home Assistant skips unavailable entities in entity services, and all
        entities of the charger share this coordinator, so a write only runs
        after a successful poll.
        """
        try:
            await self.client.async_set(key, value)
        except GoeError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="write_failed"
            ) from err
        self.async_set_updated_data({**self.data, key: str(value)})
