#!/usr/bin/env python3
"""Read-only Elasticsearch-compatible search transport for SOC source adapters.

This client is intentionally narrow: it only calls the search endpoint, requires
TLS by default, caps page size and response bytes, and never exposes mutation APIs.
It does not assume that Wazuh and Security Onion use identical index mappings.
"""
from __future__ import annotations

import base64
import json
import re
import ssl
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen


class SearchClientError(RuntimeError):
    """A sanitized source-search failure."""


_INDEX_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._,*-]{0,254}$")


class ReadOnlySearchClient:
    def __init__(
        self,
        base_url: str,
        username: str,
        password: str,
        *,
        timeout: float = 10.0,
        ca_bundle: str | None = None,
        allow_insecure_loopback: bool = False,
        max_response_bytes: int = 10 * 1024 * 1024,
    ) -> None:
        parsed = urlsplit(base_url)
        loopback = parsed.hostname in {"127.0.0.1", "localhost", "::1"}
        if parsed.scheme != "https" and not (
            allow_insecure_loopback and parsed.scheme == "http" and loopback
        ):
            raise ValueError("source search requires HTTPS; HTTP is allowed only for explicit loopback tests")
        if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("base_url must be an origin URL without embedded credentials, query or fragment")
        if parsed.path not in {"", "/"}:
            raise ValueError("base_url must be an origin URL")
        if not username or not password:
            raise ValueError("username and password are required")
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        if max_response_bytes < 1024:
            raise ValueError("max_response_bytes must be at least 1024")
        self.base_url = base_url.rstrip("/")
        self._auth = "Basic " + base64.b64encode(
            (username + ":" + password).encode("utf-8")
        ).decode("ascii")
        self.timeout = timeout
        self.context = ssl.create_default_context(cafile=ca_bundle)
        self.max_response_bytes = max_response_bytes

    @staticmethod
    def _validate_index(index: str) -> str:
        if not isinstance(index, str) or not _INDEX_PATTERN.fullmatch(index):
            raise ValueError("index must be an explicit Elasticsearch index or data-stream pattern")
        if ".." in index or index.startswith(("_", "-")):
            raise ValueError("index pattern contains a prohibited prefix or sequence")
        return index

    def search(
        self,
        index: str,
        query: dict[str, Any],
        *,
        size: int = 100,
        search_after: list[Any] | None = None,
        sort: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Execute one bounded read-only search page and return its JSON response."""
        index = self._validate_index(index)
        if not isinstance(query, dict):
            raise ValueError("query must be a JSON object")
        if not isinstance(size, int) or isinstance(size, bool) or not 1 <= size <= 500:
            raise ValueError("size must be an integer between 1 and 500")
        payload: dict[str, Any] = {"size": size, "query": query}
        if sort is not None:
            if not isinstance(sort, list) or not sort:
                raise ValueError("sort must be a non-empty list when supplied")
            payload["sort"] = sort
        if search_after is not None:
            if not isinstance(search_after, list) or not search_after:
                raise ValueError("search_after must be a non-empty list when supplied")
            if "sort" not in payload:
                raise ValueError("search_after requires an explicit deterministic sort")
            payload["search_after"] = search_after

        url = self.base_url + "/" + quote(index, safe=",*-._") + "/_search"
        request = Request(
            url,
            data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": self._auth,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=self.timeout, context=self.context) as response:
                raw = response.read(self.max_response_bytes + 1)
        except HTTPError as exc:
            raise SearchClientError(f"source search returned HTTP {exc.code}") from exc
        except URLError as exc:
            raise SearchClientError("source search connection failed") from exc
        if len(raw) > self.max_response_bytes:
            raise SearchClientError("source search response exceeded configured byte limit")
        try:
            result = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SearchClientError("source search returned invalid JSON") from exc
        if not isinstance(result, dict) or not isinstance(result.get("hits"), dict):
            raise SearchClientError("source search response does not contain a hits object")
        hits = result["hits"].get("hits")
        if not isinstance(hits, list):
            raise SearchClientError("source search response does not contain a hits list")
        return result
