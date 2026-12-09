# [go-eCharger (API v1)](https://github.com/bjrnptrsn/goe-api-v1) for Home Assistant

<p align="center">
  <a href="https://github.com/bjrnptrsn/goe-api-v1"><img src="https://raw.githubusercontent.com/bjrnptrsn/goe-api-v1/main/custom_components/goe_api_v1/brand/icon.png" alt="go-eCharger (API v1) logo" width="128"/></a>
</p>

<p align="center">
  <a href="#installation"><img src="https://img.shields.io/badge/HACS-Custom-orange.svg" alt="HACS - Home Assistant Community Store"/></a>
  <a href="https://github.com/bjrnptrsn/goe-api-v1/releases"><img src="https://img.shields.io/github/v/release/bjrnptrsn/goe-api-v1" alt="Release"/></a>
</p>

<p align="center">
  🇬🇧 English · <a href="LIESMICH.md">🇩🇪 Deutsch</a>
</p>

A local Home Assistant integration for go-eCharger wallboxes that speak the
older HTTP API v1: hardware V2 (and possibly V1) with firmware before 050.

## Features

Each charger becomes a device with these controls:

- **Charging current** in whole amperes, from the minimum current up to the
  maximum current. It is not stored permanently, so it can be changed as often
  as needed, e.g. for solar surplus charging. A restart of the charger can
  reset it.
- **Maximum current:** the highest charging current, stored permanently in the
  charger. Its storage wears with every change, so set it rarely; setting the
  value it already has does not write anything.
- **Minimum current:** the lowest charging current, e.g. for a car that
  charges poorly at low currents. The charging current cannot be set below
  it, and a lower value, e.g. from the go-e app, is raised at the next
  update. 6 A means no restriction.
- **Allow charging:** start or stop charging.

A new setting is shown right away and checked against what the charger
reports at the next update.

> [!IMPORTANT]
> The controls, raising to the minimum current included, need the charger's
> local HTTP API v1. Turn it on in the go-e app, in the advanced internet
> settings, while the phone is connected to the charger's own hotspot; over
> the cloud or the home Wi-Fi the switch may be greyed out. Without it all
> sensors work, but the charger does not take any change.

And these sensors:

- **Power** of the charging car, in kW.
- **Total energy** the charger has delivered over its lifetime, ready for the
  energy dashboard.
- **Session energy** of the current charging session.
- **Car state:** ready with no car, charging, waiting for the car, or charging
  complete with the car still connected.
- **Car connected** and **Charging** as on/off sensors, e.g. for automations.
- **Error**, **temperature** and the number of **reboots** of the charger, as
  diagnostics.
- **Voltage, current, power and power factor per phase** and the **cable
  current rating**, as diagnostics that are disabled by default. Enable them
  in the entity settings when you need them.

The integration asks the charger for its status every 10 seconds by default.
To change how often, set the **Update interval** under Settings → Devices &
services → go-eCharger (API v1) → Configure. When the charger does not
answer, all its entities become unavailable instead of keeping old values. If
it stays silent for more than 15 minutes, a message appears under Settings →
Repairs; it goes away by itself as soon as the charger answers again.

## Supported chargers

- **Tested:** go-eCharger hardware V2 with firmware 042.
- **Untested:** hardware V1. It probably works the same way, but no device was
  available to check.
- **Not supported:** hardware V3 and newer (firmware 050 and later). Use an
  integration for the go-e HTTP API v2 for those; setup refuses them.

## Prerequisites

- Home Assistant 2026.11 or newer.
- A fixed IP address for the charger, e.g. a DHCP reservation in your router:
  the integration reaches the charger by its address.
- For the controls: the local HTTP API v1 allowed in the go-e app (see
  above).

## Installation

Install the integration via the **Marketplace**:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bjrnptrsn&repository=goe-api-v1&category=integration)

1. Click the button above. It opens this repository in the Marketplace
   (**Settings → Marketplace**); a repository outside the Marketplace catalog
   needs a connected GitHub account.
2. Click **Install**.
3. **Restart Home Assistant.**
4. Add the charger with the button below, or go to **Settings → Devices &
   services → Add integration** and search for **go-eCharger (API v1)**. Enter
   the charger's IP address.

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=goe_api_v1)

<details>
<summary>Manual installation (without the Marketplace)</summary>

1. Download the [latest release](https://github.com/bjrnptrsn/goe-api-v1/releases).
2. Copy `custom_components/goe_api_v1` into your `custom_components` folder.
3. **Restart Home Assistant.**
4. Add the charger as in step 4 above.

</details>

## Troubleshooting

| Problem | Solution |
| :--- | :--- |
| The charger does not take a change | Allow the local HTTP API v1 in the go-e app (see above). |
| Setup: "The charger did not answer" | Check the address and that the charger is on the network. |
| Setup: "not as a go-eCharger with HTTP API v1" | The address belongs to another device, or the charger does not speak API v1. |
| Setup refuses firmware 050 or newer | Hardware V3 and newer is not supported; use an integration for the go-e HTTP API v2. |
| All entities are unavailable | The charger does not answer: check its power and network. After 15 minutes a message appears under Settings → Repairs. |
| The charger got a new IP address | Add the integration again with the new address; the existing charger takes it over and keeps its entities. |
| The charging current is back at the maximum current | A restart of the charger can reset it, as it is not stored permanently. Set it again, or let your automation do it. |

### Debug logging

With debug logging on, the log shows every status request and whether it
succeeded, and each time the integration raised the charging current to the
minimum current.

#### Option 1: Via the UI (for issues you can reproduce)

1. Go to **Settings → Devices & services → go-eCharger (API v1)**.
2. Click the **⋮ menu** (top right) and select **Enable debug logging**.
3. Reproduce the issue, then disable logging. The file downloads
   automatically.

#### Option 2: Via YAML (for sporadic issues)

Add this to your `configuration.yaml` (requires a restart):

```yaml
logger:
  default: info
  logs:
    custom_components.goe_api_v1: debug
```

Debug logging then stays active across restarts, so the log already holds the
details when an issue shows up that you cannot trigger on purpose. Remove the
entry once you are done, as the log grows considerably.

#### Finding and sharing the log

Go to **Settings → System → Logs**. The page shows a condensed list of errors
and warnings; debug entries only appear after selecting **Show raw logs** in
the **⋮ menu**. The download button next to it saves the log as a file. To
share only the integration's entries:

```bash
grep 'goe_api_v1' home-assistant_*.log > goe_api_v1.log
```

## Known limitations

- Local network only: no cloud, no MQTT.
- Changes made elsewhere, e.g. in the go-e app, show up at the next status
  request, so up to one update interval later.
- After a change of the charging current, current and power follow once the
  car has adjusted, a few seconds later; they show up at the next update.

## Contributing

Found a bug or have an idea? [Open an issue](https://github.com/bjrnptrsn/goe-api-v1/issues) on GitHub.

## License

MIT License
