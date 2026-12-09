"""Constants for the go-eCharger (API v1) integration."""

import logging
from datetime import datetime, timedelta

from homeassistant.util.hass_dict import HassEntryKey

DOMAIN = "goe_api_v1"
LOGGER = logging.getLogger(__package__)

# Seconds between two status requests.
DEFAULT_SCAN_INTERVAL = 10
MIN_SCAN_INTERVAL = 5
MAX_SCAN_INTERVAL = 300

# Car state (`car`): the enum states of the car state sensor, which the
# binary sensors derive from.
CAR_STATES = {1: "ready", 2: "charging", 3: "waiting_for_car", 4: "complete"}

# Charging current in amperes. 6 A is the lowest current the charging standard
# lets a car draw. The minimum charging current is kept in the entry's options
# under this key.
CONF_MIN_CURRENT = "min_charging_current"
MIN_CURRENT = 6

# A charger silent for this long gets a repair issue; short Wi-Fi or tunnel
# dropouts stay below it.
UNREACHABLE_ISSUE_AFTER = timedelta(minutes=15)

# When each entry's charger stopped answering. Kept in hass.data rather than
# in the coordinator: every setup retry and every reload builds a new
# coordinator, which would restart the count.
UNREACHABLE_SINCE: HassEntryKey[datetime] = HassEntryKey(DOMAIN)

# Firmware 050 and newer runs on hardware V3 and later. Those chargers speak
# the HTTP API v2, which other integrations cover completely, so they are
# refused here even though they still answer API v1.
FIRST_UNSUPPORTED_FIRMWARE = 50
