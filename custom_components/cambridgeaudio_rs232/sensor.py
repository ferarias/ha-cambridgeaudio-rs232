"""Sensor platform for the Cambridge Audio RS-232 integration -- read-only
values that are only known after the matching query/action has run at least
once (the protocol has no polling/push, so these start unknown)."""

from __future__ import annotations

from collections.abc import Callable

from cambridgeaudio_rs232 import AzurReceiver, AzurState

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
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
    """Set up the Cambridge Audio RS-232 sensor entities from a config entry."""
    receiver = config_entry.runtime_data
    async_add_entities(
        [
            CambridgeAudioRS232Sensor(
                receiver,
                config_entry,
                translation_key="tuner_frequency",
                get_value=lambda state: state.tuner_frequency,
            ),
            CambridgeAudioRS232Sensor(
                receiver,
                config_entry,
                translation_key="tuner_station_name",
                get_value=lambda state: state.tuner_station_name,
            ),
            CambridgeAudioRS232Sensor(
                receiver,
                config_entry,
                translation_key="tuner_pty_current",
                get_value=lambda state: (
                    state.tuner_pty_current.value if state.tuner_pty_current else None
                ),
            ),
            CambridgeAudioRS232Sensor(
                receiver,
                config_entry,
                translation_key="protocol_version",
                get_value=lambda state: state.protocol_version,
                entity_category=EntityCategory.DIAGNOSTIC,
            ),
        ]
    )


class CambridgeAudioRS232Sensor(SensorEntity):
    """A read-only, push-only (never polled) receiver value."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self,
        receiver: AzurReceiver,
        config_entry: CambridgeAudioRS232ConfigEntry,
        *,
        translation_key: str,
        get_value: Callable[[AzurState], str | None],
        entity_category: EntityCategory | None = None,
    ) -> None:
        self._receiver = receiver
        self._get_value = get_value
        self._attr_translation_key = translation_key
        self._attr_entity_category = entity_category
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
        self._attr_native_value = self._get_value(state)
