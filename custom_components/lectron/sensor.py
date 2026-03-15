"""Sensor platform for Lectron EV Charger."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    UnitOfEnergy,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONNECTION_STATES,
    DOMAIN,
    DPS_BALANCE_ENERGY,
    DPS_CHARGE_CURRENT_SET,
    DPS_CONNECTION_STATE,
    DPS_ENERGY_CHARGE,
    DPS_FIRMWARE,
    DPS_MAX_CURRENT,
    DPS_POWER,
    DPS_TEMPERATURE,
    DPS_TOTAL_ENERGY,
    DPS_WORK_MODE,
    DPS_WORK_STATE,
    WORK_MODES,
    WORK_STATES,
)
from .coordinator import LectronConfigEntry, LectronCoordinator


@dataclass(frozen=True, kw_only=True)
class LectronSensorDescription(SensorEntityDescription):
    """Describe a Lectron sensor."""

    dps_index: str
    scale: float | None = None
    enum_options: list[str] | None = None


SENSOR_DESCRIPTIONS: tuple[LectronSensorDescription, ...] = (
    LectronSensorDescription(
        key="total_energy",
        translation_key="total_energy",
        dps_index=DPS_TOTAL_ENERGY,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        scale=0.01,
    ),
    LectronSensorDescription(
        key="work_state",
        translation_key="work_state",
        dps_index=DPS_WORK_STATE,
        device_class=SensorDeviceClass.ENUM,
        enum_options=WORK_STATES,
    ),
    LectronSensorDescription(
        key="charge_current_setting",
        translation_key="charge_current_setting",
        dps_index=DPS_CHARGE_CURRENT_SET,
    ),
    LectronSensorDescription(
        key="power",
        translation_key="power",
        dps_index=DPS_POWER,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
    ),
    LectronSensorDescription(
        key="connection_state",
        translation_key="connection_state",
        dps_index=DPS_CONNECTION_STATE,
        device_class=SensorDeviceClass.ENUM,
        enum_options=CONNECTION_STATES,
        entity_registry_enabled_default=False,
    ),
    LectronSensorDescription(
        key="work_mode",
        translation_key="work_mode",
        dps_index=DPS_WORK_MODE,
        device_class=SensorDeviceClass.ENUM,
        enum_options=WORK_MODES,
    ),
    LectronSensorDescription(
        key="balance_energy",
        translation_key="balance_energy",
        dps_index=DPS_BALANCE_ENERGY,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        scale=0.01,
    ),
    LectronSensorDescription(
        key="session_energy",
        translation_key="session_energy",
        dps_index=DPS_ENERGY_CHARGE,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        scale=0.01,
    ),
    LectronSensorDescription(
        key="temperature",
        translation_key="temperature",
        dps_index=DPS_TEMPERATURE,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.FAHRENHEIT,
    ),
    LectronSensorDescription(
        key="firmware",
        translation_key="firmware",
        dps_index=DPS_FIRMWARE,
        entity_registry_enabled_default=False,
    ),
    LectronSensorDescription(
        key="max_current",
        translation_key="max_current",
        dps_index=DPS_MAX_CURRENT,
        entity_registry_enabled_default=False,
    ),
)


async def async_setup_entry(
    hass, config_entry: LectronConfigEntry, async_add_entities
) -> None:
    """Set up Lectron sensors."""
    coordinator = config_entry.runtime_data
    async_add_entities(
        LectronSensor(coordinator, description)
        for description in SENSOR_DESCRIPTIONS
    )


class LectronSensor(CoordinatorEntity[LectronCoordinator], SensorEntity):
    """Representation of a Lectron sensor."""

    entity_description: LectronSensorDescription
    has_entity_name = True

    def __init__(
        self,
        coordinator: LectronCoordinator,
        description: LectronSensorDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.device_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name="Lectron EV Charger",
            manufacturer="Lectron",
            model="12A Portable Charger (J1772)",
        )
        if description.enum_options:
            self._attr_options = description.enum_options

    @property
    def native_value(self):
        """Return the sensor value."""
        if self.coordinator.data is None:
            return None
        raw = self.coordinator.data.get(self.entity_description.dps_index)
        if raw is None:
            return None
        if self.entity_description.scale is not None:
            return round(raw * self.entity_description.scale, 2)
        return raw
