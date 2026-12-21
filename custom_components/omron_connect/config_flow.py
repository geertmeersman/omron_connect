"""Omron Connect config flow."""

from __future__ import annotations

import logging

from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL
from homeassistant.data_entry_flow import FlowResult
import voluptuous as vol

from .client import OmronClient
from .const import BASE_URLS, CONF_REGION, DEFAULT_REGION, DOMAIN
from .exceptions import OmronAuthException, OmronServiceException

_LOGGER = logging.getLogger(__name__)

CONF_OTP = "otp_code"
CONF_COUNTRY = "country"

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_EMAIL): str,
        vol.Required(CONF_REGION, default=DEFAULT_REGION): vol.In(
            list(BASE_URLS.keys())
        ),
        vol.Required(CONF_COUNTRY, default="BE"): str,
    }
)

STEP_OTP_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_OTP): str,
    }
)


class OmronConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Omron Connect config flow (OTP-based)."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize."""
        self._client: OmronClient | None = None
        self._user_input: dict = {}

    async def async_step_user(self, user_input: dict | None = None) -> FlowResult:
        """Step 1: collect email + region, send OTP."""
        errors: dict[str, str] = {}

        if user_input is not None:
            client = OmronClient(
                email=user_input[CONF_EMAIL],
                region=user_input[CONF_REGION],
            )
            try:
                await self.hass.async_add_executor_job(
                    client.request_otp, user_input[CONF_COUNTRY]
                )
            except OmronAuthException:
                errors["base"] = "invalid_auth"
            except OmronServiceException:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error requesting Omron OTP")
                errors["base"] = "unknown"
            else:
                self._client = client
                self._user_input = user_input
                return await self.async_step_otp()

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_SCHEMA,
            errors=errors,
        )

    async def async_step_otp(self, user_input: dict | None = None) -> FlowResult:
        """Step 2: verify OTP code."""
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                await self.hass.async_add_executor_job(
                    self._client.verify_otp, user_input[CONF_OTP].strip()
                )
            except OmronAuthException:
                errors["base"] = "invalid_auth"
            except OmronServiceException:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error verifying Omron OTP")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(self._user_input[CONF_EMAIL].lower())
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=self._user_input[CONF_EMAIL],
                    data={
                        CONF_EMAIL: self._user_input[CONF_EMAIL],
                        CONF_REGION: self._user_input[CONF_REGION],
                        CONF_COUNTRY: self._user_input[CONF_COUNTRY],
                        "access_token": self._client._access_token,
                        "refresh_token": self._client._refresh_token,
                    },
                )

        return self.async_show_form(
            step_id="otp",
            data_schema=STEP_OTP_SCHEMA,
            errors=errors,
            description_placeholders={"email": self._user_input.get(CONF_EMAIL, "")},
        )
