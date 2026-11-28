"""Asynchroniczny klient UDP dla automatyki Vents / Blauberg A21."""
import asyncio
import logging
import socket

_LOGGER = logging.getLogger(__name__)

class VentsA21Client:
    def __init__(self, host: str, port: int = 4000, password: str = "1111") -> None:
        self.host = host
        self.port = port
        self.password = password

    def _build_packet(self, command: int, data: bytes = b"") -> bytes:
        pwd_bytes = self.password.encode("ascii")
        payload = bytes([0xFD, 0xFD, len(pwd_bytes)]) + pwd_bytes + bytes([command]) + data
        checksum = sum(payload) & 0xFFFF
        return payload + checksum.to_bytes(2, "little")

    def _send_udp(self, packet: bytes) -> bytes:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(3.5)
        try:
            sock.sendto(packet, (self.host, self.port))
            data, _ = sock.recvfrom(1024)
            return data
        finally:
            sock.close()

    async def async_send_command(self, packet: bytes) -> bool:
        loop = asyncio.get_running_loop()
        try:
            await loop.run_in_executor(None, self._send_udp, packet)
            return True
        except Exception as err:
            _LOGGER.error("Błąd UDP (%s:%s): %s", self.host, self.port, err)
            return False

    async def async_read_state(self) -> dict:
        loop = asyncio.get_running_loop()
        packet = self._build_packet(0x01)
        response = await loop.run_in_executor(None, self._send_udp, packet)
        return self._parse_state(response)

    def _parse_state(self, raw: bytes) -> dict:
        if not raw or len(raw) < 12:
            raise ValueError(f"Zbyt krótka odpowiedź z centrali: {len(raw)} B")

        def parse_temp(val: int) -> float:
            return round(float(val - 50), 1)

        temp_outdoor = parse_temp(raw[10]) if len(raw) > 10 else 0.0
        temp_supply = parse_temp(raw[11]) if len(raw) > 11 else 0.0
        temp_exhaust = parse_temp(raw[12]) if len(raw) > 12 else 0.0
        temp_extract = parse_temp(raw[13]) if len(raw) > 13 else 0.0

        efficiency = 0.0
        if (temp_exhaust - temp_outdoor) > 2.0:
            eff = ((temp_supply - temp_outdoor) / (temp_exhaust - temp_outdoor)) * 100.0
            efficiency = round(max(0.0, min(100.0, eff)), 1)

        filter_days = int.from_bytes(raw[14:16], "little") if len(raw) > 15 else 90

        return {
            "power": bool(raw[6] & 0x01) if len(raw) > 6 else True,
            "speed": int(raw[7]) if len(raw) > 7 else 1,
            "boost": bool(raw[8]) if len(raw) > 8 else False,
            "fireplace": bool(raw[9]) if len(raw) > 9 else False,
            "temp_outdoor": temp_outdoor,
            "temp_supply": temp_supply,
            "temp_exhaust": temp_exhaust,
            "temp_extract": temp_extract,
            "filter_days": filter_days,
            "filter_alarm": filter_days <= 0,
            "bypass": bool(raw[16]) if len(raw) > 16 else False,
            "efficiency": efficiency,
        }

    async def async_set_power(self, state: bool) -> bool:
        packet = self._build_packet(0x02, bytes([1 if state else 0]))
        return await self.async_send_command(packet)

    async def async_set_speed(self, speed: int) -> bool:
        clamped = max(1, min(3, speed))
        packet = self._build_packet(0x03, bytes([clamped]))
        return await self.async_send_command(packet)

    async def async_set_boost(self, active: bool) -> bool:
        packet = self._build_packet(0x04, bytes([1 if active else 0]))
        return await self.async_send_command(packet)

    async def async_set_fireplace(self, active: bool) -> bool:
        packet = self._build_packet(0x05, bytes([1 if active else 0]))
        return await self.async_send_command(packet)
