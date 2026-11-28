"""Przełączniki trybów pracy (Party / Kominek) dla Vents A21."""
from typing import Any
from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        VentsA21Switch(data["coordinator"], data["client"], entry, "boost", "Tryb Party (Boost)", "mdi:fan-plus", "async_set_boost"),
        VentsA21Switch(data["coordinator"], data["client"], entry, "fireplace", "Tryb Kominek", "mdi:fireplace", "async_set_fireplace"),
    ])

class VentsA21Switch(CoordinatorEntity, SwitchEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, client, entry: ConfigEntry, key: str, name: str, icon: str, method_name: str) -> None:
        super().__init__(coordinator)
        self.client = client
        self.key = key
        self.method_name = method_name
        self._attr_name = name
        self._attr_icon = icon
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": f"Rekuperator Vents A21 ({entry.data['host']})",
            "manufacturer": "Vents / Blauberg",
            "model": "A21 Controller",
        }

    @property
    def is_on(self) -> bool:
        return self.coordinator.data.get(self.key, False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        setter = getattr(self.client, self.method_name)
        await setter(True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        setter = getattr(self.client, self.method_name)
        await setter(False)
        await self.coordinator.async_request_refresh()
