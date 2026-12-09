"""Tests for the Cambridge Audio RS-232 select platform."""

import pytest

from homeassistant.components.select import (
    ATTR_OPTION,
    DOMAIN as SELECT_DOMAIN,
    SERVICE_SELECT_OPTION,
)
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant

from custom_components.cambridgeaudio_rs232.const import DOMAIN

from .conftest import MockReceiver

TUNER_BAND_ENTITY_ID = "select.cambridge_audio_azur_640r_tuner_band"
TUNER_PRESET_ENTITY_ID = "select.cambridge_audio_azur_640r_tuner_preset"


@pytest.mark.usefixtures("init_components")
async def test_select_option(hass: HomeAssistant, mock_receiver: MockReceiver) -> None:
    """Selecting an option sends the matching protocol command."""
    mock_receiver.replies["3,09,01"] = "08,09,01"

    await hass.services.async_call(
        SELECT_DOMAIN,
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: TUNER_BAND_ENTITY_ID, ATTR_OPTION: "am"},
        blocking=True,
    )

    assert "3,09,01" in mock_receiver.sent
    assert hass.states.get(TUNER_BAND_ENTITY_ID).state == "am"


@pytest.mark.usefixtures("init_components")
async def test_select_tuner_preset_refreshes_tuner_info(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """Selecting a tuner preset triggers a background tuner-info refresh."""
    mock_receiver.replies["3,12,05"] = "08,12,05"
    mock_receiver.replies["3,14"] = "08,14,09525"
    mock_receiver.replies["3,15"] = "08,15,TESTFM"
    mock_receiver.replies["3,16"] = "08,16,00"

    await hass.services.async_call(
        SELECT_DOMAIN,
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: TUNER_PRESET_ENTITY_ID, ATTR_OPTION: "5"},
        blocking=True,
    )
    await hass.async_block_till_done()

    assert "3,12,05" in mock_receiver.sent
    assert "3,14" in mock_receiver.sent
    assert hass.states.get(TUNER_PRESET_ENTITY_ID).state == "5"


@pytest.mark.usefixtures("init_components")
async def test_store_preset_service(
    hass: HomeAssistant, mock_receiver: MockReceiver
) -> None:
    """The `store_preset` entity service stores the current frequency."""
    mock_receiver.replies["3,11,07"] = "08,11,07"

    await hass.services.async_call(
        DOMAIN,
        "store_preset",
        {ATTR_ENTITY_ID: TUNER_PRESET_ENTITY_ID, "preset": 7},
        blocking=True,
    )

    assert "3,11,07" in mock_receiver.sent
