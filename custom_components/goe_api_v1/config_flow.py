"""Config flow for the go-eCharger (API v1) integration."""

from __future__ import annotations

from typing import Any

import probatio
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import GoeClient, GoeConnectionError, GoeResponseError, firmware_major
from .const import (
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    FIRST_UNSUPPORTED_FIRMWARE,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)


class GoeApiV1ConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add one charger by its address."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Create the options flow."""
        return GoeApiV1OptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the address and check that an API v1 charger answers."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            client = GoeClient(host, async_get_clientsession(self.hass))
            try:
                status = await client.async_get_status()
            except GoeConnectionError:
                errors["base"] = "cannot_connect"
            except GoeResponseError:
                errors["base"] = "not_api_v1"
            else:
                if firmware_major(status) >= FIRST_UNSUPPORTED_FIRMWARE:
                    return self.async_abort(
                        reason="unsupported_firmware",
                        description_placeholders={"firmware": status["fwv"]},
                    )

                # The serial number identifies the charger; a known charger
                # at a new address only gets its address updated.
                await self.async_set_unique_id(status["sse"])
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})

                return self.async_create_entry(
                    title=f"go-eCharger {status['sse']}",
                    data={CONF_HOST: host},
                    options={CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL},
                )

        schema = probatio.Schema(
            {
                probatio.Required(
                    CONF_HOST, default=(user_input or {}).get(CONF_HOST, "")
                ): str,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )


class GoeApiV1OptionsFlow(OptionsFlowWithReload):
    """Change the update interval of a charger."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Pick the update interval."""
        if user_input is not None:
            # Keeps the other options, e.g. the minimum charging current that
            # its number entity stores here.
            return self.async_create_entry(
                data={
                    **self.config_entry.options,
                    CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                }
            )

        schema = probatio.Schema(
            {
                probatio.Required(
                    CONF_SCAN_INTERVAL,
                    default=self.config_entry.options.get(
                        CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                    ),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=MIN_SCAN_INTERVAL,
                        max=MAX_SCAN_INTERVAL,
                        step=1,
                        unit_of_measurement="s",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
