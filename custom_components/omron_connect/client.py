"""Omron Connect API client."""

from __future__ import annotations

from datetime import datetime, timezone
import logging

import requests

from .const import APP_NAME, BASE_URLS, DEFAULT_REGION, REQUEST_TIMEOUT
from .exceptions import OmronAuthException, OmronServiceException
from .models import OmronItem

_LOGGER = logging.getLogger(__name__)


def format_entity_name(name: str) -> str:
    """Format entity name."""
    return name.lower().replace(" ", "_").replace("-", "_")


class OmronClient:
    """Omron Connect API client using OTP authentication."""

    def __init__(
        self,
        email: str,
        region: str = DEFAULT_REGION,
    ) -> None:
        """Initialize OmronClient."""
        self.email = email
        self.base_url = BASE_URLS.get(region, BASE_URLS[DEFAULT_REGION])
        self._access_token: str | None = None
        self._refresh_token: str | None = None
        self._session_token: str | None = None
        self._session = requests.Session()

    @property
    def tokens(self) -> tuple[str | None, str | None]:
        """Return current (access_token, refresh_token)."""
        return self._access_token, self._refresh_token

    def _headers(self) -> dict:
        """Build request headers."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self._access_token:
            headers["Authorization"] = f"Bearer {self._access_token}"
        return headers

    def _post(self, endpoint: str, payload: dict) -> dict:
        """POST request."""
        url = f"{self.base_url}/{endpoint}"
        _LOGGER.debug("POST %s", url)
        try:
            response = self._session.post(
                url, json=payload, headers=self._headers(), timeout=REQUEST_TIMEOUT
            )
        except requests.RequestException as err:
            raise OmronServiceException(f"Request failed: {err}") from err
        if response.status_code == 401:
            raise OmronAuthException("Unauthorized")
        if not response.ok:
            raise OmronServiceException(f"HTTP {response.status_code}: {response.text}")
        return response.json()

    def _get(self, endpoint: str, params: dict | None = None) -> dict:
        """GET request."""
        url = f"{self.base_url}/{endpoint}"
        _LOGGER.debug("GET %s params=%s", url, params)
        try:
            response = self._session.get(
                url,
                headers=self._headers(),
                params=params,
                timeout=REQUEST_TIMEOUT,
            )
        except requests.RequestException as err:
            raise OmronServiceException(f"Request failed: {err}") from err
        if response.status_code == 401:
            raise OmronAuthException("Unauthorized")
        if not response.ok:
            raise OmronServiceException(f"HTTP {response.status_code}: {response.text}")
        return response.json()

    def request_otp(self, country: str = "BE") -> str:
        """Step 1: Request OTP code. Returns session token."""
        payload = {
            "emailAddress": self.email,
            "country": country,
            "locale": "en",
            "userTimeZone": "Europe/Brussels",
            "oneTrustUser": False,
            "app": APP_NAME,
        }
        data = self._post("auth/otp/request-code", payload)
        _LOGGER.debug("request_otp response keys: %s", sorted(data.keys()))
        session = data.get("session")
        if not session:
            raise OmronAuthException("No session in OTP response")
        self._session_token = session
        return session

    def verify_otp(self, otp_code: str) -> bool:
        """Step 2: Verify OTP code and get tokens."""
        if not self._session_token:
            raise OmronAuthException("No session token, call request_otp first")
        payload = {
            "emailAddress": self.email,
            "session": self._session_token,
            "code": otp_code,
            "app": APP_NAME,
        }
        data = self._post("auth/otp/verify-code", payload)
        _LOGGER.debug(
            "verify_otp response: success=%s keys=%s",
            data.get("success"),
            sorted(data.keys()),
        )
        # API returns 'success' (not 'isSuccess')
        if not data.get("success", False):
            raise OmronAuthException("OTP verification failed")
        # API returns accessToken as the bearer token, idToken as the JWT identity token
        self._access_token = data.get("accessToken")
        self._refresh_token = data.get("refreshToken")
        if not self._access_token:
            raise OmronAuthException("No access token in verify response")
        return True

    def set_tokens(self, access_token: str, refresh_token: str) -> None:
        """Set tokens directly (from stored credentials)."""
        self._access_token = access_token
        self._refresh_token = refresh_token

    def refresh_access_token(self) -> bool:
        """Refresh the access token using refresh token."""
        if not self._refresh_token:
            raise OmronAuthException("No refresh token available")
        payload = {
            "refreshToken": self._refresh_token,
            "app": APP_NAME,
        }
        data = self._post("auth/token/refresh", payload)
        new_token = data.get("accessToken")
        if not new_token:
            raise OmronAuthException("No access token in refresh response")
        self._access_token = new_token
        if data.get("refreshToken"):
            self._refresh_token = data.get("refreshToken")
        return True

    def get_blood_pressure(self) -> list[dict]:
        """Fetch all blood pressure readings."""
        try:
            data = self._get(
                "sync/bp",
                params={
                    "nextpaginationKey": 0,
                    "lastSyncedTime": 0,
                    "phoneIdentifier": self.email,
                },
            )
            return data.get("data", [])
        except OmronAuthException:
            self.refresh_access_token()
            data = self._get(
                "sync/bp",
                params={
                    "nextpaginationKey": 0,
                    "lastSyncedTime": 0,
                    "phoneIdentifier": self.email,
                },
            )
            return data.get("data", [])

    def fetch_data(self, bp_history: list[dict] | None = None) -> dict:
        """Fetch all Omron data and return OmronItem dict."""
        data: dict[str, OmronItem] = {}

        device_key = format_entity_name(f"omron_{self.email}")
        device_name = f"Omron {self.email}"
        device_model = "Omron Connect"

        # Blood pressure
        try:
            bp_readings = self.get_blood_pressure()
        except OmronServiceException as err:
            if not bp_history:
                raise
            _LOGGER.warning(
                "Could not fetch blood pressure, using cached history: %s", err
            )
            bp_readings = bp_history

        # Merge with stored history (stored history may have more records)
        all_readings = bp_readings
        if bp_history:
            existing_dates = {r["measurementDate"] for r in bp_readings}
            for r in bp_history:
                if r["measurementDate"] not in existing_dates:
                    all_readings.append(r)
            all_readings = sorted(
                all_readings, key=lambda x: x["measurementDate"], reverse=True
            )

        if all_readings:
            latest = all_readings[0]
            measurement_date = latest.get("measurementDate")
            if isinstance(measurement_date, int | float):
                measurement_date = datetime.fromtimestamp(
                    measurement_date / 1000, tz=timezone.utc
                ).isoformat()

            for field_name, label, unit, icon in [
                ("systolic", "Systolic", "mmHg", "mdi:heart-pulse"),
                ("diastolic", "Diastolic", "mmHg", "mdi:heart-pulse"),
                ("pulse", "Pulse", "bpm", "mdi:heart"),
            ]:
                key = format_entity_name(f"{self.email} bp {field_name}")
                data[key] = OmronItem(
                    name=label,
                    key=key,
                    type="blood_pressure",
                    device_key=device_key,
                    device_name=device_name,
                    device_model=device_model,
                    state=latest.get(field_name),
                    unit=unit,
                    icon=icon,
                    extra_attributes={
                        "measurement_date": measurement_date,
                        "device_model": latest.get("deviceModel"),
                        "irregular_hb": latest.get("irregularHB"),
                        "afib_detection": latest.get("atrialFibrillationDetection"),
                        "history": [
                            {
                                "date": datetime.fromtimestamp(
                                    r["measurementDate"] / 1000, tz=timezone.utc
                                ).isoformat(),
                                "systolic": r["systolic"],
                                "diastolic": r["diastolic"],
                                "pulse": r["pulse"],
                                "afib": r.get("atrialFibrillationDetection", 0),
                            }
                            for r in all_readings
                        ],
                    },
                )

            key = format_entity_name(f"{self.email} bp last_measurement")
            data[key] = OmronItem(
                name="Last measurement",
                key=key,
                type="timestamp",
                device_key=device_key,
                device_name=device_name,
                device_model=device_model,
                state=measurement_date,
                icon="mdi:clock-outline",
                extra_attributes={"total_readings": len(all_readings)},
            )

        # Return bp_readings separately so coordinator can update store
        data["__bp_readings__"] = bp_readings

        _LOGGER.debug(
            "Omron fetch_data returned %d items (%d BP records)",
            len(data),
            len(all_readings),
        )
        return data
