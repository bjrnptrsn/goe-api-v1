# go-eCharger (API v1)

A local Home Assistant integration for go-eCharger wallboxes that speak the
older HTTP API v1: hardware V2 (and possibly V1) with firmware before 050.

> **Under construction.** Adding a charger already works, but there are no
> sensors or controls yet.

## Supported chargers

- **Tested:** go-eCharger hardware V2 with firmware 042.
- **Untested:** hardware V1. It probably works the same way, but no device was
  available to check.
- **Not supported:** hardware V3 and newer (firmware 050 and later). Use an
  integration for the go-e HTTP API v2 for those; setup refuses them.
