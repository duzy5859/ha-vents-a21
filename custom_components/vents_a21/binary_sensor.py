"""Sensory binarne (alarm filtra, by-pass) dla Vents A21."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        VentsA21BinarySensor(data["coordinator"], entry, "filter_alarm", "Alarm filtra", BinarySensorDeviceClass.PROBLEM, "mdi:air-filter"),
        VentsA21BinarySensor(data["coordinator"], entry, "bypass", "Stan By-pass", BinarySensorDeviceClass.OPENING, "mdi:valve"),
    ])

class VentsA21BinarySensor(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry: ConfigEntry, key: str, name: str, dev_class, icon: str) -> None:
        super().__init__(coordinator)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_class = dev_class
        self._attr_icon = icon
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": f"Rekuperator Vents A21 ({entry.data['host']})",
            "manufacturer": "Vents / Blauberg",
            "model": "A21 Controller",
        }

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get(self.key, False))
