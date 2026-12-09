# Changelog

All notable changes to this project are documented in this file.

## 0.1.0 - 2026-12-09

### ✨ Features

- **Add a charger by its address:** setup checks that a go-eCharger with HTTP
  API v1 answers and refuses chargers with firmware 050 or newer.
- **Update interval:** how often the charger is asked for its status can be
  changed under Configure.
- **Sensors:** each charger is a device with power, energy, car state, error,
  temperature and reboots, plus per-phase values as diagnostics.
- **Car connected and Charging:** two on/off sensors show whether a car is
  plugged in and whether it is charging.
- **Control:** charging current, maximum current and a switch to allow or stop
  charging.
- **Minimum current:** a setting next to the maximum current keeps the
  charging current at or above a chosen value, also when it is lowered
  elsewhere.
- **Repair message:** a charger that does not answer for more than 15 minutes
  is reported under Repairs until it answers again.
- **Translations:** the integration is available in 18 languages.
