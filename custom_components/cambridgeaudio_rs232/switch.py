"""Switch platform for the Cambridge Audio RS-232 integration."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from cambridgeaudio_rs232 import AzurReceiver, AzurState

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN, CambridgeAudioRS232ConfigEntry

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: CambridgeAudioRS232ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Cambridge Audio RS-232 switch entities from a config entry."""
    receiver = config_entry.runtime_data
    async_add_entities(
        [
            CambridgeAudioRS232Switch(
                receiver,
                config_entry,
                translation_key="subwoofer",
                get_value=lambda state: state.sub_on,
                turn_on=receiver.sub_on,
                turn_off=receiver.sub_off,
            ),
            CambridgeAudioRS232Switch(
                receiver,
                config_entry,
                translation_key="stereo_plus_sw",
                get_value=lambda state: state.stereo_plus_sw,
                turn_on=lambda: receiver.set_stereo_plus_sw(enabled=True),
                turn_off=lambda: receiver.set_stereo_plus_sw(enabled=False),
            ),
            CambridgeAudioRS232Switch(
                receiver,
                config_entry,
                translation_key="tuner_mono",
                get_value=lambda state: state.tuner_mono,
                turn_on=lambda: receiver.set_tuner_mono(mono=True),
                turn_off=lambda: receiver.set_tuner_mono(mono=False),
            ),
        ]
    )


class CambridgeAudioRS232Switch(SwitchEntity):
    """A boolean amplifier/tuner setting, exposed as an HA switch."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_assumed_state = True

    def __init__(
        self,
        receiver: AzurReceiver,
        config_entry: CambridgeAudioRS232ConfigEntry,
        *,
        translation_key: str,
        get_value: Callable[[AzurState], bool | None],
        turn_on: Callable[[], Awaitable[None]],
        turn_off: Callable[[], Awaitable[None]],
    ) -> None:
        self._receiver = receiver
        self._get_value = get_value
        self._turn_on = turn_on
        self._turn_off = turn_off
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{config_entry.entry_id}_{translation_key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, config_entry.entry_id)})
        self._async_update_from_state(receiver.state)

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._receiver.subscribe(self._async_on_state_update))

    @callback
    def _async_on_state_update(self, state: AzurState | None) -> None:
        if state is None:
            self._attr_available = False
        else:
            self._attr_available = True
            self._async_update_from_state(state)
        self.async_write_ha_state()

    @callback
    def _async_update_from_state(self, state: AzurState) -> None:
        self._attr_is_on = self._get_value(state)

    async def async_turn_on(self, **kwargs) -> None:
        await self._turn_on()

    async def async_turn_off(self, **kwargs) -> None:
        await self._turn_off()
