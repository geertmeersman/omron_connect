"""Omron Connect config flow."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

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
        self._reauth_entry: config_entries.ConfigEntry | None = None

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

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> FlowResult:
        """Handle reauthentication when tokens expire or are revoked."""
        entry_id = self.context.get("entry_id")
        self._reauth_entry = (
            self.hass.config_entries.async_get_entry(entry_id) if entry_id else None
        )
        self._user_input = {
            CONF_EMAIL: entry_data[CONF_EMAIL],
            CONF_REGION: entry_data.get(CONF_REGION, DEFAULT_REGION),
            CONF_COUNTRY: entry_data.get(CONF_COUNTRY, "BE"),
        }
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Confirm reauth and send a fresh OTP."""
        errors: dict[str, str] = {}
        email = self._user_input[CONF_EMAIL]

        if user_input is not None:
            client = OmronClient(
                email=email,
                region=self._user_input[CONF_REGION],
            )
            try:
                await self.hass.async_add_executor_job(
                    client.request_otp, self._user_input[CONF_COUNTRY]
                )
            except OmronAuthException:
                errors["base"] = "invalid_auth"
            except OmronServiceException:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error requesting Omron OTP for reauth")
                errors["base"] = "unknown"
            else:
                self._client = client
                return await self.async_step_otp()

        return self.async_show_form(
            step_id="reauth_confirm",
            errors=errors,
            description_placeholders={"email": email},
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
                access_token, refresh_token = self._client.tokens
                new_data = {
                    CONF_EMAIL: self._user_input[CONF_EMAIL],
                    CONF_REGION: self._user_input[CONF_REGION],
                    CONF_COUNTRY: self._user_input[CONF_COUNTRY],
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
                if self._reauth_entry is not None:
                    return self.async_update_reload_and_abort(
                        self._reauth_entry,
                        data=new_data,
                    )

                await self.async_set_unique_id(self._user_input[CONF_EMAIL].lower())
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=self._user_input[CONF_EMAIL],
                    data=new_data,
                )

        return self.async_show_form(
            step_id="otp",
            data_schema=STEP_OTP_SCHEMA,
            errors=errors,
            description_placeholders={"email": self._user_input.get(CONF_EMAIL, "")},
        )
