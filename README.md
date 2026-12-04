# Cambridge Audio RS-232

A Home Assistant custom integration to control a Cambridge Audio Azur 640R AV receiver over its RS-232 serial port.

It's set up through Home Assistant's "Control a device over serial" config flow, so it works both with a locally attached serial port and with an [ESPHome](https://esphome.io/) serial-passthrough proxy (for example a Home Assistant Connect AUX-2).

All protocol/device-communication code lives in a separate library, [`cambridgeaudio-rs232`](https://pypi.org/project/cambridgeaudio-rs232/) on PyPI.

## Installation

[![Add repository to Marketplace/HACS](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ferarias&repository=ha-cambridgeaudio-rs232&category=integration)

After adding the repository, install **Cambridge Audio RS-232** and restart Home Assistant. Then go to **Settings > Devices & services > Add integration**, search for **Cambridge Audio RS-232**, and select the serial port (or ESPHome serial proxy) connected to the receiver.

## Supported functionality

- Turning the receiver on and off
- Stepping the volume up or down
- Muting and unmuting
- Selecting an input source

## Known limitations

- The receiver does not push state on its own; only changes made through Home Assistant are reflected.
- Volume is step-only; there's no absolute volume level in the receiver's protocol.
- Tuner presets, bass/treble, and other advanced settings are not yet exposed.

## History

This integration started as a proposal to `home-assistant/core` (see [home-assistant/core#196121](https://github.com/home-assistant/core/pull/196121)), but Home Assistant has since stopped accepting new integrations directly into Core in favor of the [Marketplace](https://contributors.home-assistant.io/marketplace/). This repository is that integration, published the Marketplace way.
