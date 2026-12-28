"""Provenance-aware local indicator fusion; no feeds or network access."""
from __future__ import annotations

from datetime import datetime, timezone
from ipaddress import ip_address
import re
import json
from typing import Any
from urllib.parse import urlsplit, urlunsplit


SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")
DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}$")


class IntelligenceError(ValueError):
    """Raised when indicator or observable data is malformed."""


def _time(value: Any, label: str) -> datetime:
    if not isinstance(value, str):
        raise IntelligenceError(f"{label} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise IntelligenceError(f"{label} is invalid") from exc
    if parsed.tzinfo is None:
        raise IntelligenceError(f"{label} must include a timezone")
    return parsed.astimezone(timezone.utc)


def normalize_value(kind: str, value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise IntelligenceError("Indicator value must be non-empty text")
    value = value.strip()
    if kind in {"ipv4", "ipv6", "ip"}:
        try:
            address = ip_address(value)
        except ValueError as exc:
            raise IntelligenceError("Invalid IP indicator") from exc
        if kind == "ipv4" and address.version != 4 or kind == "ipv6" and address.version != 6:
            raise IntelligenceError("IP version does not match indicator type")
        return str(address)
    if kind == "domain":
        value = value.rstrip(".").encode("idna").decode("ascii").lower()
        if not DOMAIN_RE.fullmatch(value):
            raise IntelligenceError("Invalid domain indicator")
        return value
    if kind == "sha256":
        if not SHA256_RE.fullmatch(value):
            raise IntelligenceError("SHA-256 indicators must contain 64 hexadecimal characters")
        return value.lower()
    if kind == "url":
        try:
            parsed = urlsplit(value)
            port = parsed.port
        except ValueError as exc:
            raise IntelligenceError("Invalid URL indicator") from exc
        if parsed.scheme.casefold() not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
            raise IntelligenceError("URL indicators must be absolute HTTP(S) URLs without embedded credentials")
        hostname = parsed.hostname
        try:
            host_ip = ip_address(hostname)
            normalized_host = f"[{host_ip.compressed}]" if host_ip.version == 6 else host_ip.compressed
        except ValueError:
            try:
                normalized_host = hostname.rstrip(".").encode("idna").decode("ascii").lower()
            except UnicodeError as exc:
                raise IntelligenceError("Invalid URL hostname") from exc
            if not DOMAIN_RE.fullmatch(normalized_host):
                raise IntelligenceError("Invalid URL hostname")
        scheme = parsed.scheme.casefold()
        if port is not None and not (scheme == "http" and port == 80 or scheme == "https" and port == 443):
            normalized_host += f":{port}"
        return urlunsplit((scheme, normalized_host, parsed.path or "/", parsed.query, parsed.fragment))
    raise IntelligenceError(f"Unsupported indicator type: {kind}")


def _canonical_type(kind: str, normalized_value: str) -> str:
    if kind in {"ip", "ipv4", "ipv6"}:
        return "ipv6" if ":" in normalized_value else "ipv4"
    return kind


def fuse(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise IntelligenceError("Input must be an object")
    as_of = _time(payload.get("as_of"), "as_of")
    indicators = payload.get("indicators")
    observables = payload.get("observables")
    if not isinstance(indicators, list) or not isinstance(observables, list):
        raise IntelligenceError("indicators and observables must be arrays")

    active = []
    seen_ids: set[str] = set()
    for index, indicator in enumerate(indicators):
        if not isinstance(indicator, dict):
            raise IntelligenceError(f"Indicator {index} must be an object")
        required = ("indicator_id", "type", "value", "source", "confidence", "created", "expires")
        if any(key not in indicator for key in required):
            raise IntelligenceError(f"Indicator {index} is missing required fields")
        indicator_id = indicator["indicator_id"]
        if not isinstance(indicator_id, str) or not indicator_id or indicator_id in seen_ids:
            raise IntelligenceError("Indicator IDs must be non-empty and unique")
        seen_ids.add(indicator_id)
        if not isinstance(indicator["source"], str) or not indicator["source"].strip():
            raise IntelligenceError("Indicator source provenance is required")
        confidence = indicator["confidence"]
        if isinstance(confidence, bool) or not isinstance(confidence, int) or not 0 <= confidence <= 100:
            raise IntelligenceError("confidence must be an integer from 0 to 100")
        created = _time(indicator["created"], f"{indicator_id}.created")
        expires = _time(indicator["expires"], f"{indicator_id}.expires")
        if expires <= created:
            raise IntelligenceError("Indicator expiry must be later than creation")
        if indicator.get("revoked", False):
            continue
        if created > as_of or expires <= as_of:
            continue
        labels = indicator.get("labels", [])
        if not isinstance(labels, list) or any(not isinstance(label, str) for label in labels):
            raise IntelligenceError("labels must be a list of strings")
        external_references = indicator.get("external_references", [])
        if not isinstance(external_references, list) or any(not isinstance(ref, dict) for ref in external_references):
            raise IntelligenceError("external_references must be a list of objects")
        normalized = normalize_value(indicator["type"], indicator["value"])
        active.append({
            "indicator_id": indicator_id,
            "type": _canonical_type(indicator["type"], normalized),
            "value": normalized,
            "source": indicator["source"],
            "confidence": confidence,
            "created": created.isoformat(),
            "expires": expires.isoformat(),
            "labels": sorted(set(labels)),
            "external_references": external_references,
            "name": indicator.get("name", ""),
            "description": indicator.get("description", ""),
        })

    grouped: dict[tuple[str, str], dict[str, Any]] = {}
    for item in active:
        key = (item["type"], item["value"])
        target = grouped.setdefault(key, {
            "type": item["type"], "value": item["value"], "indicator_ids": [],
            "sources": [], "labels": [], "max_confidence": 0, "expiries": [], "external_references": [],
        })
        target["indicator_ids"].append(item["indicator_id"])
        target["sources"].append(item["source"])
        target["labels"].extend(item["labels"])
        target["max_confidence"] = max(target["max_confidence"], item["confidence"])
        target["expiries"].append(item["expires"])
        target["external_references"].extend(item["external_references"])

    fused = []
    for item in grouped.values():
        item["indicator_ids"] = sorted(set(item["indicator_ids"]))
        item["sources"] = sorted(set(item["sources"]))
        item["labels"] = sorted(set(item["labels"]))
        item["expiries"] = sorted(item["expiries"])
        item["external_references"] = sorted(
            {json.dumps(ref, sort_keys=True): ref for ref in item["external_references"]}.values(),
            key=lambda ref: json.dumps(ref, sort_keys=True),
        )
        fused.append(item)

    matches = []
    for index, observable in enumerate(observables):
        if not isinstance(observable, dict) or "type" not in observable or "value" not in observable:
            raise IntelligenceError(f"Observable {index} must contain type and value")
        normalized = normalize_value(observable["type"], observable["value"])
        observable_type = _canonical_type(observable["type"], normalized)
        for item in fused:
            if item["type"] == observable_type and item["value"] == normalized:
                matches.append({
                    "observable_id": observable.get("observable_id", f"observable-{index + 1}"),
                    "type": item["type"],
                    "value": item["value"],
                    "indicator_ids": item["indicator_ids"],
                    "sources": item["sources"],
                    "confidence": item["max_confidence"],
                    "labels": item["labels"],
                    "external_references": item["external_references"],
                })

    return {
        "as_of": as_of.isoformat(),
        "input_indicator_count": len(indicators),
        "active_indicator_count": len(active),
        "fused_indicator_count": len(fused),
        "observable_count": len(observables),
        "match_count": len(matches),
        "matches": matches,
        "policy": {
            "mode": "local_feed_fusion",
            "external_feed_connections": False,
            "automated_blocking": False,
            "automated_response": False,
        },
        "disclaimer": "Indicator matches are contextual enrichment, not proof of malicious activity. Validate source quality, recency and confidence.",
    }
