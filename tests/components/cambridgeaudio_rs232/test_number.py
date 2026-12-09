"""Tests for the Cambridge Audio RS-232 number platform."""

import pytest

from homeassistant.components.number import ATTR_VALUE, DOMAIN as NUMBER_DOMAIN, SERVICE_SET_VALUE
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant

from .conftest import MockReceiver

LFE_TRIM_ENTITY_ID = "number.cambridge_audio_azur_640r_lfe_trim"
BASS_ENTITY_ID = "number.cambridge_audio_azur_640r_bass"


@pytest.mark.usefixtures("init_components")
async def test_numbers_start_unknown(hass: HomeAssistant) -> None:
    """Amplifier settings start unknown until a step command reports a value."""
    assert hass.states.get(LFE_TRIM_ENTITY_ID).state == STATE_UNKNOWN
    assert hass.states.get(BASS_ENTITY_ID).state == STATE_UNKNOWN


@pytest.mark.usefixtures("init_components")
async def test_set_lfe_trim(hass: HomeAssistant, mock_receiver: MockReceiver) -> None:
    """Setting the LFE trim sends its magnitude-encoded command directly."""
    mock_receiver.replies["1,10,04"] = "06,10,04"

    await hass.services.async_call(
        NUMBER_DOMAIN,
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: LFE_TRIM_ENTITY_ID, ATTR_VALUE: -4},
        blocking=True,
    )

    assert "1,10,04" in mock_receiver.sent
    assert hass.states.get(LFE_TRIM_ENTITY_ID).state == "-4"


@pytest.mark.usefixtures("init_components")
async def test_set_bass(hass: HomeAssistant, mock_receiver: MockReceiver) -> None:
    """Setting bass issues the step-up command and reflects the result."""
    mock_receiver.replies["1,04"] = "06,04,2"

    await hass.services.async_call(
        NUMBER_DOMAIN,
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: BASS_ENTITY_ID, ATTR_VALUE: 10},
        blocking=True,
    )

    assert "1,04" in mock_receiver.sent
    assert hass.states.get(BASS_ENTITY_ID).state == "2"


@pytest.mark.usefixtures("init_components")
async def test_becomes_unavailable_on_disconnect(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """A disconnect push marks number entities unavailable."""
    mock_receiver.mock_state(None)
    await hass.async_block_till_done()

    assert hass.states.get(LFE_TRIM_ENTITY_ID).state == STATE_UNAVAILABLE
