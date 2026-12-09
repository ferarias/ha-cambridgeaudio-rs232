"""Tests for the Cambridge Audio RS-232 button platform."""

import pytest

from homeassistant.components.button import DOMAIN as BUTTON_DOMAIN, SERVICE_PRESS
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant

from .conftest import MockReceiver

CYCLE_SURROUND_ENTITY_ID = "button.cambridge_audio_azur_640r_cycle_surround_mode"
TUNER_UP_ENTITY_ID = "button.cambridge_audio_azur_640r_tuner_up"


@pytest.mark.usefixtures("init_components")
async def test_press_sends_command(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """Pressing a plain action button sends its protocol command."""
    mock_receiver.replies["4,02"] = "09,02,PRO LOGIC"

    await hass.services.async_call(
        BUTTON_DOMAIN,
        SERVICE_PRESS,
        {ATTR_ENTITY_ID: CYCLE_SURROUND_ENTITY_ID},
        blocking=True,
    )

    assert "4,02" in mock_receiver.sent


@pytest.mark.usefixtures("init_components")
async def test_tuner_step_press_refreshes_tuner_info(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """A tuner-stepping button triggers a background tuner-info refresh."""
    mock_receiver.replies["3,04"] = "08,04"
    mock_receiver.replies["3,14"] = "08,14,09525"
    mock_receiver.replies["3,15"] = "08,15,TESTFM"
    mock_receiver.replies["3,16"] = "08,16,00"

    await hass.services.async_call(
        BUTTON_DOMAIN,
        SERVICE_PRESS,
        {ATTR_ENTITY_ID: TUNER_UP_ENTITY_ID},
        blocking=True,
    )
    await hass.async_block_till_done()

    assert "3,04" in mock_receiver.sent
    assert "3,14" in mock_receiver.sent
    assert "3,15" in mock_receiver.sent
    assert "3,16" in mock_receiver.sent
