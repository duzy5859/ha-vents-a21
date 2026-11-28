"""Czujniki temperatur, sprawności i filtrów dla Vents A21."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN

SENSORS = [
    ("temp_outdoor", "Temperatura czerpni", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, "mdi:thermometer-chevron-down"),
    ("temp_supply", "Temperatura nawiewu", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, "mdi:thermometer-chevron-up"),
    ("temp_exhaust", "Temperatura wywiewu", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, "mdi:home-thermometer"),
    ("temp_extract", "Temperatura wyrzutni", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, "mdi:cloud-upload"),
    ("efficiency", "Sprawność odzysku ciepła", PERCENTAGE, None, "mdi:percent"),
    ("filter_days", "Pozostało do wymiany filtra", UnitOfTime.DAYS, None, "mdi:air-filter"),
]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        VentsA21Sensor(data["coordinator"], entry, key, name, unit, dev_class, icon)
        for key, name, unit, dev_class, icon in SENSORS
    ])

class VentsA21Sensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry: ConfigEntry, key: str, name: str, unit: str | None, dev_class, icon: str) -> None:
        super().__init__(coordinator)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dev_class
        self._attr_icon = icon
        if dev_class == SensorDeviceClass.TEMPERATURE or unit == PERCENTAGE:
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": f"Rekuperator Vents A21 ({entry.data['host']})",
            "manufacturer": "Vents / Blauberg",
            "model": "A21 Controller",
        }

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)
