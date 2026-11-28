"""Encja wentylatora / centrali rekuperacyjnej dla Vents A21."""
from typing import Any
from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util.percentage import (
    ordered_list_item_to_percentage,
    percentage_to_ordered_list_item,
)
from .const import DOMAIN, SPEED_LIST

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([VentsA21Fan(data["coordinator"], data["client"], entry)])

class VentsA21Fan(CoordinatorEntity, FanEntity):
    _attr_has_entity_name = True
    _attr_name = "Wentylator"
    _attr_icon = "mdi:air-conditioner"
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED | FanEntityFeature.TURN_ON | FanEntityFeature.TURN_OFF
    )

    def __init__(self, coordinator, client, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self.client = client
        self._attr_unique_id = f"{entry.entry_id}_fan"
        self._attr_speed_count = len(SPEED_LIST)
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": f"Rekuperator Vents A21 ({entry.data['host']})",
            "manufacturer": "Vents / Blauberg",
            "model": "A21 Controller",
        }

    @property
    def is_on(self) -> bool:
        return self.coordinator.data.get("power", True)

    @property
    def percentage(self) -> int:
        speed_str = str(self.coordinator.data.get("speed", 1))
        if speed_str in SPEED_LIST:
            return ordered_list_item_to_percentage(SPEED_LIST, speed_str)
        return 33

    async def async_turn_on(self, percentage: int | None = None, preset_mode: str | None = None, **kwargs: Any) -> None:
        await self.client.async_set_power(True)
        if percentage:
            await self.async_set_percentage(percentage)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.client.async_set_power(False)
        await self.coordinator.async_request_refresh()

    async def async_set_percentage(self, percentage: int) -> None:
        if percentage == 0:
            await self.async_turn_off()
            return
        speed_str = percentage_to_ordered_list_item(SPEED_LIST, percentage)
        await self.client.async_set_speed(int(speed_str))
        await self.coordinator.async_request_refresh()
