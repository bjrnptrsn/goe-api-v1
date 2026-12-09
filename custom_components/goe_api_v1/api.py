"""Client for the go-eCharger HTTP API v1."""

from __future__ import annotations

import re
from typing import Any

import aiohttp

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)

_FIRMWARE_MAJOR = re.compile(r"\d+")


class GoeError(Exception):
    """Base error of the API v1 client."""


class GoeConnectionError(GoeError):
    """The charger could not be reached."""


class GoeResponseError(GoeError):
    """Something answered, but not with an API v1 status object."""


def firmware_major(status: dict[str, Any]) -> int:
    """Return the leading number of the firmware version ("042.0" -> 42)."""
    match = _FIRMWARE_MAJOR.match(str(status.get("fwv", "")))
    if match is None:
        raise GoeResponseError(f"unreadable firmware version {status.get('fwv')!r}")
    return int(match.group())


class GoeClient:
    """Talk to one charger over its local HTTP API v1."""

    def __init__(self, host: str, session: aiohttp.ClientSession) -> None:
        """Store the host and the shared HTTP session."""
        self.host = host
        self._session = session

    async def async_get_status(self) -> dict[str, Any]:
        """Fetch `/status` and check that it is an API v1 status object.

        All values arrive as strings or lists, exactly as the charger sends
        them; converting them is the job of the entities.
        """
        url = f"http://{self.host}/status"
        try:
            async with self._session.get(url, timeout=REQUEST_TIMEOUT) as response:
                if response.status != 200:
                    raise GoeResponseError(f"{url} answered HTTP {response.status}")
                try:
                    data = await response.json(content_type=None)
                except ValueError as err:
                    raise GoeResponseError(f"{url} did not return JSON") from err
        except (aiohttp.ClientError, TimeoutError) as err:
            # repr, because a TimeoutError carries no message of its own.
            raise GoeConnectionError(f"{url} not reachable: {err!r}") from err

        if not isinstance(data, dict) or "sse" not in data:
            raise GoeResponseError(f"{url} returned no API v1 status object")
        firmware_major(data)
        return data

    async def async_set(self, key: str, value: int) -> None:
        """Set one key through `/mqtt?payload=<key>=<value>`.

        The URL is built as a literal string: passed as query parameters,
        aiohttp would encode the second "=" as %3D. The reply is not used;
        the next status request shows what the charger made of the write.
        """
        url = f"http://{self.host}/mqtt?payload={key}={value}"
        try:
            async with self._session.get(url, timeout=REQUEST_TIMEOUT) as response:
                if response.status != 200:
                    raise GoeResponseError(f"{url} answered HTTP {response.status}")
        except (aiohttp.ClientError, TimeoutError) as err:
            raise GoeConnectionError(f"{url} not reachable: {err!r}") from err
