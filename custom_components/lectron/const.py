"""Constants for the Lectron EV Charger integration."""

from homeassistant.const import Platform

DOMAIN = "lectron"
PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.SWITCH]

CONF_DEVICE_ID = "device_id"
CONF_LOCAL_KEY = "local_key"
CONF_HOST = "host"

DEFAULT_SCAN_INTERVAL = 30

# DPS index mapping
DPS_TOTAL_ENERGY = "1"
DPS_WORK_STATE = "3"
DPS_CHARGE_CURRENT_SET = "4"
DPS_POWER = "10"
DPS_CONNECTION_STATE = "13"
DPS_WORK_MODE = "14"
DPS_BALANCE_ENERGY = "15"
DPS_ENERGY_CHARGE = "17"
DPS_CLEAR_ENERGY = "18"
DPS_MAC_ADDRESS = "22"
DPS_FIRMWARE = "23"
DPS_TEMPERATURE = "24"
DPS_WIFI_STATE = "27"
DPS_SWITCH = "103"
DPS_MAX_CURRENT = "106"

WORK_STATES = [
    "charger_free",
    "charger_insert",
    "charger_wait",
    "charging",
    "charge_done",
    "charge_fault",
]

WORK_MODES = [
    "charge_now",
    "charge_schedule",
]

CONNECTION_STATES = [
    "controlpi_12v",
    "controlpi_9v",
    "controlpi_6v",
    "controlpi_off",
]
