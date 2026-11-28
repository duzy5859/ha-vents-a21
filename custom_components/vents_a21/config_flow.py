"""Kreator konfiguracji graficznej (Config Flow) dla Vents A21."""
from typing import Any
import voluptuous as vol

from homeassistant import config_entries
import homeassistant.helpers.config_validation as cv

from .a21_client import VentsA21Client
from .const import CONF_HOST, CONF_PASSWORD, CONF_PORT, DEFAULT_PASSWORD, DEFAULT_PORT, DOMAIN

class VentsA21ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]
            password = user_input[CONF_PASSWORD].strip()

            await self.async_set_unique_id(f"{host}_{port}")
            self._abort_if_unique_id_configured()

            client = VentsA21Client(host=host, port=port, password=password)
            try:
                await client.async_read_state()
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=f"Vents A21 ({host})",
                    data={
                        CONF_HOST: host,
                        CONF_PORT: port,
                        CONF_PASSWORD: password,
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): cv.string,
                vol.Optional(CONF_PORT, default=DEFAULT_PORT): cv.port,
                vol.Optional(CONF_PASSWORD, default=DEFAULT_PASSWORD): cv.string,
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
