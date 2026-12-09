"""Tests for the Cambridge Audio RS-232 switch platform."""

import pytest

from homeassistant.components.switch import (
    DOMAIN as SWITCH_DOMAIN,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
)
from homeassistant.const import ATTR_ENTITY_ID, STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from .conftest import MockReceiver

SUBWOOFER_ENTITY_ID = "switch.cambridge_audio_azur_640r_subwoofer"


@pytest.mark.usefixtures("init_components")
async def test_turn_on_and_off(hass: HomeAssistant, mock_receiver: MockReceiver) -> None:
    """Turning the subwoofer switch on/off sends the matching commands."""
    mock_receiver.replies["1,08"] = "06,08"
    mock_receiver.replies["1,09"] = "06,09"

    await hass.services.async_call(
        SWITCH_DOMAIN,
        SERVICE_TURN_ON,
        {ATTR_ENTITY_ID: SUBWOOFER_ENTITY_ID},
        blocking=True,
    )
    assert "1,08" in mock_receiver.sent
    assert hass.states.get(SUBWOOFER_ENTITY_ID).state == STATE_ON

    await hass.services.async_call(
        SWITCH_DOMAIN,
        SERVICE_TURN_OFF,
        {ATTR_ENTITY_ID: SUBWOOFER_ENTITY_ID},
        blocking=True,
    )
    assert "1,09" in mock_receiver.sent
    assert hass.states.get(SUBWOOFER_ENTITY_ID).state == STATE_OFF


@pytest.mark.usefixtures("init_components")
async def test_becomes_unavailable_on_disconnect(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """A disconnect push marks switch entities unavailable."""
    mock_receiver.mock_state(None)
    await hass.async_block_till_done()

    assert hass.states.get(SUBWOOFER_ENTITY_ID).state == STATE_UNAVAILABLE
