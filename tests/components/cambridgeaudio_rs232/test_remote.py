"""Tests for the Cambridge Audio RS-232 OSD remote platform."""

import pytest

from homeassistant.components.remote import (
    ATTR_COMMAND,
    ATTR_DELAY_SECS,
    ATTR_NUM_REPEATS,
    DOMAIN as REMOTE_DOMAIN,
    SERVICE_SEND_COMMAND,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
)
from homeassistant.const import ATTR_ENTITY_ID, STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .conftest import MockReceiver

ENTITY_ID = "remote.cambridge_audio_azur_640r_osd"


@pytest.mark.usefixtures("init_components")
async def test_turn_on_and_off(hass: HomeAssistant, mock_receiver: MockReceiver) -> None:
    """Turning the OSD remote on/off sends the matching commands."""
    mock_receiver.replies["1,13"] = "06,13"
    mock_receiver.replies["1,14"] = "06,14"

    await hass.services.async_call(
        REMOTE_DOMAIN, SERVICE_TURN_ON, {ATTR_ENTITY_ID: ENTITY_ID}, blocking=True
    )
    assert "1,13" in mock_receiver.sent
    assert hass.states.get(ENTITY_ID).state == STATE_ON

    await hass.services.async_call(
        REMOTE_DOMAIN, SERVICE_TURN_OFF, {ATTR_ENTITY_ID: ENTITY_ID}, blocking=True
    )
    assert "1,14" in mock_receiver.sent
    assert hass.states.get(ENTITY_ID).state == STATE_OFF


@pytest.mark.usefixtures("init_components")
async def test_send_command_repeats(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """`num_repeats` presses the command that many times."""
    mock_receiver.replies["1,15"] = "06,15"

    await hass.services.async_call(
        REMOTE_DOMAIN,
        SERVICE_SEND_COMMAND,
        {
            ATTR_ENTITY_ID: ENTITY_ID,
            ATTR_COMMAND: ["up"],
            ATTR_NUM_REPEATS: 3,
            ATTR_DELAY_SECS: 0,
        },
        blocking=True,
    )

    assert mock_receiver.sent.count("1,15") == 3


@pytest.mark.usefixtures("init_components")
async def test_send_invalid_command_raises(hass: HomeAssistant) -> None:
    """An unknown OSD command is rejected before touching the receiver."""
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            REMOTE_DOMAIN,
            SERVICE_SEND_COMMAND,
            {ATTR_ENTITY_ID: ENTITY_ID, ATTR_COMMAND: ["not-a-real-command"]},
            blocking=True,
        )
