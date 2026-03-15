"""Switch platform for Lectron EV Charger."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, DPS_SWITCH
from .coordinator import LectronConfigEntry, LectronCoordinator


async def async_setup_entry(
    hass, config_entry: LectronConfigEntry, async_add_entities
) -> None:
    """Set up the Lectron charging switch."""
    coordinator = config_entry.runtime_data
    async_add_entities([LectronSwitch(coordinator)])


class LectronSwitch(CoordinatorEntity[LectronCoordinator], SwitchEntity):
    """Switch to start/stop charging."""

    has_entity_name = True
    _attr_translation_key = "charging"
    _attr_device_class = SwitchDeviceClass.SWITCH

    def __init__(self, coordinator: LectronCoordinator) -> None:
        """Initialize the switch."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}_switch"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name="Lectron EV Charger",
            manufacturer="Lectron",
            model="12A Portable Charger (J1772)",
        )

    @property
    def is_on(self) -> bool | None:
        """Return true if charging is enabled."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(DPS_SWITCH)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start charging."""
        await self.hass.async_add_executor_job(
            self.coordinator.set_dps, DPS_SWITCH, True
        )
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop charging."""
        await self.hass.async_add_executor_job(
            self.coordinator.set_dps, DPS_SWITCH, False
        )
        await self.coordinator.async_request_refresh()
