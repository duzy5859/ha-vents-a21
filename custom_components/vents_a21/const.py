"""Stałe dla integracji Vents / Blauberg A21."""
from typing import Final

DOMAIN: Final = "vents_a21"
DEFAULT_PORT: Final = 4000
DEFAULT_PASSWORD: Final = "1111"
DEFAULT_SCAN_INTERVAL: Final = 15

CONF_HOST: Final = "host"
CONF_PORT: Final = "port"
CONF_PASSWORD: Final = "password"

# Komendy UDP protokołu A21
CMD_READ_STATE: Final = 0x01
CMD_SET_POWER: Final = 0x02
CMD_SET_SPEED: Final = 0x03
CMD_SET_BOOST: Final = 0x04
CMD_SET_FIREPLACE: Final = 0x05

# Biegi
SPEED_1: Final = "1"
SPEED_2: Final = "2"
SPEED_3: Final = "3"
SPEED_LIST: Final = [SPEED_1, SPEED_2, SPEED_3]
