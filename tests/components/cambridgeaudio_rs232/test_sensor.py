"""Tests for the Cambridge Audio RS-232 sensor platform."""

import pytest

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant

from .conftest import MockReceiver


@pytest.mark.usefixtures("init_components")
async def test_sensors_start_unknown(hass: HomeAssistant) -> None:
    """Sensors with no prior query start unknown (no push without a query)."""
    for entity_id in (
        "sensor.cambridge_audio_azur_640r_tuner_frequency",
        "sensor.cambridge_audio_azur_640r_tuner_station_name",
        "sensor.cambridge_audio_azur_640r_tuner_current_pty",
        "sensor.cambridge_audio_azur_640r_protocol_version",
    ):
        assert hass.states.get(entity_id).state == STATE_UNKNOWN


@pytest.mark.usefixtures("init_components")
async def test_protocol_version_reflects_query(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """A successful protocol-version query updates the diagnostic sensor."""
    mock_receiver.replies["5,02"] = "10,02,1.13"

    await mock_receiver.get_protocol_version()
    await hass.async_block_till_done()

    state = hass.states.get("sensor.cambridge_audio_azur_640r_protocol_version")
    assert state.state == "1.13"


@pytest.mark.usefixtures("init_components")
async def test_becomes_unavailable_on_disconnect(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """A disconnect push marks sensor entities unavailable."""
    mock_receiver.mock_state(None)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.cambridge_audio_azur_640r_protocol_version")
    assert state.state == STATE_UNAVAILABLE
