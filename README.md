# Cambridge Audio RS-232

A Home Assistant custom integration to control a [Cambridge Audio Azur 640R AV receiver](https://www.cambridgeaudio.com/eur/es/faqs/azur-640r-user-manual) over its RS-232 serial port.

It's set up through Home Assistant's "Control a device over serial" config flow, so it works both with a locally attached serial port and with an [ESPHome](https://esphome.io/) serial-passthrough proxy (for example, Nabu Casa's [Connect AUX-2](https://www.nabucasa.com/hardware/aux-2/)).

All protocol/device-communication code lives in a separate library, [`cambridgeaudio-rs232`](https://pypi.org/project/cambridgeaudio-rs232/) on PyPI.

## Installation

[![Add repository to Marketplace/HACS](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ferarias&repository=ha-cambridgeaudio-rs232&category=integration)

After adding the repository, install **Cambridge Audio RS-232** and restart Home Assistant. Then go to **Settings > Devices & services > Add integration**, search for **Cambridge Audio RS-232**, and select the serial port (or ESPHome serial proxy) connected to the receiver.

## Supported functionality

### Media player

- Turning the receiver on and off
- Volume up/down, absolute volume set, and mute/unmute
- Selecting an input source (Tuner, DVD, Video 1-3, Rec 1-2, Aux, CD, 7.1 Direct In)
- Surround mode and DD/DTS mode shown as extra state attributes

### Amplifier settings (number/select/switch entities)

- Bass, treble, and LFE trim level
- Dynamic range compression (off/1/4/half/3/4/full)
- Input mode (analogue/digital) and video source type (S-Video/Component/Composite)
- Subwoofer on/off and Stereo + subwoofer on/off

### Tuner

- Tuner band (FM/AM), tuner mode (frequency/search/preset), and display mode
- Frequency and station-name sensors, plus a PTY (program type) sensor and search-by-PTY select
- Tuner presets: select a stored preset, and a `store_preset` entity service to save the current frequency into a preset slot (1-15)
- Buttons for frequency/preset step up-down, auto search, search stop, and stopping a PTY search

### On-screen display

- A `remote` entity to navigate the OSD (up/down/left/right/enter), supporting repeat/delay options

### Buttons

- Cycling surround mode and DD/DTS mode, and stepping the input selector up/down

### Diagnostics

- A protocol-version sensor

## Known limitations

- The receiver does not push state on its own; only changes made through Home Assistant (or queried after a related action) are reflected.

## History

This integration started as a proposal to `home-assistant/core` (see [home-assistant/core#196121](https://github.com/home-assistant/core/pull/196121)), but Home Assistant has since stopped accepting new integrations directly into Core in favor of the [Marketplace](https://contributors.home-assistant.io/marketplace/). This repository is that integration, published the Marketplace way.
