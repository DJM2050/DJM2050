#!/usr/bin/env python3
"""Minimal opt-in TheHive Public API v1 client.

No request is made at import time. HTTPS and certificate validation are
mandatory except for an explicitly enabled loopback-only test endpoint.
Alert creation is supported; alert-to-case promotion requires an explicit,
attributable analyst approval argument.
"""
from __future__ import annotations

import json
import ssl
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen


class TheHiveAPIError(RuntimeError):
    pass


class TheHiveClient:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: float = 10.0,
        ca_bundle: str | None = None,
        allow_insecure_loopback: bool = False,
    ) -> None:
        parsed = urlsplit(base_url)
        if parsed.scheme != "https":
            loopback = parsed.hostname in {"127.0.0.1", "localhost", "::1"}
            if not (allow_insecure_loopback and parsed.scheme == "http" and loopback):
                raise ValueError("TheHive API requires HTTPS; HTTP is allowed only for explicit loopback tests")
        if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("base_url must be an origin URL without credentials, query or fragment")
        if parsed.path not in {"", "/"}:
            raise ValueError("base_url must be an origin URL; API path is added by the client")
        if not api_key or not api_key.strip():
            raise ValueError("api_key is required")
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.context = ssl.create_default_context(cafile=ca_bundle)

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = self.base_url + "/api/v1" + path
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        request = Request(
            url,
            data=body,
            method="POST",
            headers={
                "Authorization": "Bearer " + self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=self.timeout, context=self.context) as response:
                raw = response.read()
        except HTTPError as exc:
            raise TheHiveAPIError(f"TheHive API returned HTTP {exc.code}") from exc
        except URLError as exc:
            raise TheHiveAPIError("TheHive API connection failed") from exc
        if not raw:
            return {}
        try:
            result = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise TheHiveAPIError("TheHive API returned invalid JSON") from exc
        if not isinstance(result, dict):
            raise TheHiveAPIError("TheHive API response must be a JSON object")
        return result

    def create_alert(self, alert_payload: dict[str, Any]) -> dict[str, Any]:
        required = ("type", "source", "sourceRef", "title", "description", "severity", "tlp", "pap")
        missing = [key for key in required if key not in alert_payload]
        if missing:
            raise ValueError("alert payload missing required fields: " + ", ".join(missing))
        return self._post("/alert", alert_payload)

    def promote_alert_to_case(
        self,
        alert_id: str,
        case_payload: dict[str, Any],
        *,
        analyst_approved: bool = False,
        analyst_id: str = "",
        approval_reason: str = "",
    ) -> dict[str, Any]:
        if analyst_approved is not True:
            raise PermissionError("case promotion requires explicit analyst approval")
        if not analyst_id.strip() or not approval_reason.strip():
            raise ValueError("analyst_id and approval_reason are required for attributable approval")
        if not alert_id.strip():
            raise ValueError("alert_id is required")
        required = ("title", "description", "severity", "tlp", "pap")
        missing = [key for key in required if key not in case_payload]
        if missing:
            raise ValueError("case payload missing required fields: " + ", ".join(missing))
        approved_payload = dict(case_payload)
        approved_payload["description"] = (
            str(approved_payload["description"])
            + f"\n\nAnalyst approval: {analyst_id}\nApproval reason: {approval_reason}"
        )
        return self._post("/alert/" + quote(alert_id, safe="") + "/case", approved_payload)
