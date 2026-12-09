"""Button platform for the Cambridge Audio RS-232 integration -- one-shot
actions that have no persistent on/off/selected state of their own."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from cambridgeaudio_rs232 import AzurReceiver

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN, CambridgeAudioRS232ConfigEntry

PARALLEL_UPDATES = 1

# These change the tuned frequency/station, so the read-only tuner sensors
# (frequency/station name/PTY) need a best-effort background re-query after
# them -- there's no push, so nothing else will ever refresh them.
_TUNER_STEP_ACTIONS = {
    "tuner_frequency_up",
    "tuner_frequency_down",
    "tuner_up",
    "tuner_down",
    "tuner_search_stop",
    "tuner_auto_search",
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: CambridgeAudioRS232ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Cambridge Audio RS-232 button entities from a config entry."""
    receiver = config_entry.runtime_data
    actions: list[tuple[str, Callable[[], Awaitable[None]]]] = [
        ("cycle_surround_mode", receiver.cycle_surround_mode),
        ("cycle_dd_dts_mode", receiver.cycle_dd_dts_mode),
        ("input_select_up", receiver.input_select_up),
        ("input_select_down", receiver.input_select_down),
        ("tuner_frequency_up", receiver.tuner_frequency_up),
        ("tuner_frequency_down", receiver.tuner_frequency_down),
        ("tuner_up", receiver.tuner_up),
        ("tuner_down", receiver.tuner_down),
        ("tuner_search_stop", receiver.tuner_search_stop),
        ("tuner_auto_search", receiver.tuner_auto_search),
        ("tuner_stop_pty_select", receiver.tuner_stop_pty_select),
    ]
    async_add_entities(
        CambridgeAudioRS232Button(
            receiver,
            config_entry,
            translation_key=key,
            action=action,
            refresh_tuner_info=key in _TUNER_STEP_ACTIONS,
        )
        for key, action in actions
    )


class CambridgeAudioRS232Button(ButtonEntity):
    """A single fire-and-forget protocol command."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self,
        receiver: AzurReceiver,
        config_entry: CambridgeAudioRS232ConfigEntry,
        *,
        translation_key: str,
        action: Callable[[], Awaitable[None]],
        refresh_tuner_info: bool = False,
    ) -> None:
        self._receiver = receiver
        self._action = action
        self._refresh_tuner_info = refresh_tuner_info
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{config_entry.entry_id}_{translation_key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, config_entry.entry_id)})

    async def async_press(self) -> None:
        await self._action()
        if self._refresh_tuner_info:
            self.hass.async_create_background_task(
                self._receiver.refresh_tuner_info(),
                f"cambridgeaudio_rs232_refresh_tuner_{self.unique_id}",
            )
