"""DataUpdateCoordinator for Lectron EV Charger."""

from __future__ import annotations

import logging
from datetime import timedelta

import tinytuya

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_DEVICE_ID, CONF_HOST, CONF_LOCAL_KEY, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type LectronConfigEntry = ConfigEntry[LectronCoordinator]


class LectronCoordinator(DataUpdateCoordinator[dict[str, object]]):
    """Coordinator to poll the Lectron charger via tinytuya."""

    config_entry: LectronConfigEntry

    def __init__(self, hass: HomeAssistant, config_entry: LectronConfigEntry) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=config_entry,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self._device = tinytuya.Device(
            dev_id=config_entry.data[CONF_DEVICE_ID],
            address=config_entry.data[CONF_HOST],
            local_key=config_entry.data[CONF_LOCAL_KEY],
            version=3.5,
        )
        self._device.set_socketPersistent(True)
        self._device.set_socketTimeout(10)

    @property
    def device_id(self) -> str:
        """Return the device ID."""
        return self.config_entry.data[CONF_DEVICE_ID]

    async def _async_update_data(self) -> dict[str, object]:
        """Fetch data from the device."""
        try:
            status = await self.hass.async_add_executor_job(self._device.status)
        except Exception as err:
            raise UpdateFailed(f"Error communicating with charger: {err}") from err

        if not status or "dps" not in status:
            raise UpdateFailed("No data received from charger")

        return status["dps"]

    def set_dps(self, dps_index: str, value: object) -> None:
        """Send a command to the device (must be called via async_add_executor_job)."""
        self._device.set_value(int(dps_index), value)
