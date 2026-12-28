"""Offline STIX 2.1 Indicator Bundle import/export for SEC-09.

Only a bounded, explicitly supported set of single-observable STIX patterns is
parsed. This module never evaluates pattern expressions or makes TAXII calls.
"""
from __future__ import annotations

import re
import uuid
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from .engine import IntelligenceError, normalize_value

STIX_ID = re.compile(r"^([a-z][a-z0-9-]*)--([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12})$")
PATTERN = re.compile(
    r"""^\[\s*(?:(ipv4-addr|ipv6-addr|domain-name|url):value|file:hashes\.'SHA-256')\s*=\s*'([^']+)'\s*\]$""",
    re.IGNORECASE,
)
NO_EXPIRY = "9999-12-31T23:59:59Z"


class StixError(ValueError):
    """Raised when a STIX bundle or supported pattern is invalid."""


def _stix_id(value: Any, expected_type: str) -> str:
    if not isinstance(value, str):
        raise StixError(f"{expected_type} id must be a string")
    match = STIX_ID.fullmatch(value)
    if not match or match.group(1) != expected_type:
        raise StixError(f"invalid STIX {expected_type} id")
    return value


def _pattern_value(pattern: Any) -> tuple[str, str]:
    if not isinstance(pattern, str):
        raise StixError("indicator pattern must be text")
    match = PATTERN.fullmatch(pattern.strip())
    if not match:
        raise StixError("unsupported STIX pattern; only one exact IP, domain, URL or SHA-256 observable is supported")
    if match.group(1):
        kind = {
            "ipv4-addr": "ipv4",
            "ipv6-addr": "ipv6",
            "domain-name": "domain",
            "url": "url",
        }[match.group(1).casefold()]
    else:
        kind = "sha256"
    try:
        return kind, normalize_value(kind, match.group(2))
    except IntelligenceError as exc:
        raise StixError(str(exc)) from exc


def import_stix_bundle(bundle: Any) -> dict[str, Any]:
    if not isinstance(bundle, dict) or bundle.get("type") != "bundle":
        raise StixError("input must be a STIX bundle object")
    bundle_id = _stix_id(bundle.get("id"), "bundle")
    objects = bundle.get("objects")
    if not isinstance(objects, list):
        raise StixError("STIX bundle objects must be an array")

    identities: dict[str, str] = {}
    seen_ids: set[str] = set()
    for obj in objects:
        if not isinstance(obj, dict):
            raise StixError("every STIX bundle object must be a mapping")
        object_type = obj.get("type")
        object_id = obj.get("id")
        if isinstance(object_type, str) and isinstance(object_id, str):
            _stix_id(object_id, object_type)
            if object_id in seen_ids:
                raise StixError(f"duplicate STIX object id: {object_id}")
            seen_ids.add(object_id)
            if object_type == "identity":
                if obj.get("spec_version") != "2.1":
                    raise StixError(f"{object_id}: identity spec_version must be 2.1")
                try:
                    from .engine import _time
                    created = _time(obj.get("created"), f"{object_id}.created")
                    modified = _time(obj.get("modified"), f"{object_id}.modified")
                except IntelligenceError as exc:
                    raise StixError(str(exc)) from exc
                if modified < created:
                    raise StixError(f"{object_id}: identity modified cannot be earlier than created")
                name = obj.get("name")
                if isinstance(name, str) and name.strip():
                    identities[object_id] = name.strip()

    indicators = []
    skipped = []
    for obj in objects:
        if obj.get("type") != "indicator":
            if obj.get("type") != "identity":
                skipped.append({"id": obj.get("id"), "type": obj.get("type")})
            continue
        indicator_id = _stix_id(obj.get("id"), "indicator")
        if obj.get("spec_version") != "2.1":
            raise StixError(f"{indicator_id}: spec_version must be 2.1")
        if obj.get("pattern_type") != "stix":
            raise StixError(f"{indicator_id}: only STIX pattern_type is supported")
        for field in ("created", "modified", "valid_from", "pattern"):
            if field not in obj:
                raise StixError(f"{indicator_id}: missing required {field}")
        kind, value = _pattern_value(obj["pattern"])
        created = obj["created"]
        modified = obj["modified"]
        valid_from = obj["valid_from"]
        try:
            from .engine import _time
            created_dt = _time(created, f"{indicator_id}.created")
            modified_dt = _time(modified, f"{indicator_id}.modified")
            valid_from_dt = _time(valid_from, f"{indicator_id}.valid_from")
            valid_until = obj.get("valid_until", NO_EXPIRY)
            valid_until_dt = _time(valid_until, f"{indicator_id}.valid_until")
        except IntelligenceError as exc:
            raise StixError(str(exc)) from exc
        if modified_dt < created_dt:
            raise StixError(f"{indicator_id}: modified cannot be earlier than created")
        if valid_until_dt <= valid_from_dt:
            raise StixError(f"{indicator_id}: valid_until must be later than valid_from")
        confidence = obj.get("confidence", 0)
        if isinstance(confidence, bool) or not isinstance(confidence, int) or not 0 <= confidence <= 100:
            raise StixError(f"{indicator_id}: confidence must be an integer from 0 to 100")
        revoked = obj.get("revoked", False)
        if not isinstance(revoked, bool):
            raise StixError(f"{indicator_id}: revoked must be boolean")
        labels = obj.get("labels", [])
        if not isinstance(labels, list) or any(not isinstance(item, str) for item in labels):
            raise StixError(f"{indicator_id}: labels must be an array of strings")
        external_refs = obj.get("external_references", [])
        if not isinstance(external_refs, list) or any(not isinstance(item, dict) for item in external_refs):
            raise StixError(f"{indicator_id}: external_references must be an array of objects")
        created_by = obj.get("created_by_ref")
        if created_by is not None:
            _stix_id(created_by, "identity")
        source = identities.get(created_by, f"stix:{created_by or bundle_id}")
        indicator = {
            "indicator_id": indicator_id,
            "type": kind,
            "value": value,
            "source": source,
            "confidence": confidence,
            "created": valid_from_dt.isoformat().replace("+00:00", "Z"),
            "expires": valid_until_dt.isoformat().replace("+00:00", "Z"),
            "labels": sorted(set(labels)),
            "revoked": revoked,
            "name": obj.get("name", ""),
            "description": obj.get("description", ""),
            "source_created": created_dt.isoformat().replace("+00:00", "Z"),
            "source_modified": modified_dt.isoformat().replace("+00:00", "Z"),
            "external_references": external_refs,
            "source_bundle_id": bundle_id,
            "source_identity_id": created_by,
            "pattern": obj["pattern"],
        }
        indicators.append(indicator)

    return {
        "schema_version": "sec09-stix-import/v1",
        "source_bundle_id": bundle_id,
        "indicators": indicators,
        "objects_imported": len(indicators),
        "identities_resolved": len(identities),
        "objects_skipped": skipped,
        "import_policy": {
            "network_access": False,
            "taxii_access": False,
            "pattern_evaluation": False,
            "supported_pattern_scope": "single exact IPv4, IPv6, domain, URL or SHA-256 observable",
            "missing_confidence_default": 0,
            "missing_valid_until_policy": "no expiry; represented by 9999-12-31T23:59:59Z",
        },
    }


def _escape_pattern(value: str) -> str:
    if "'" in value or "\n" in value or "\r" in value:
        raise StixError("STIX observable values containing quotes or line breaks are not exportable")
    return value


def export_stix_bundle(indicators: Any) -> dict[str, Any]:
    if not isinstance(indicators, list):
        raise StixError("indicators must be an array")
    objects = []
    identities = {}
    seen = set()
    for index, item in enumerate(indicators):
        if not isinstance(item, dict):
            raise StixError(f"indicator {index} must be an object")
        indicator_id = item.get("indicator_id")
        if not isinstance(indicator_id, str) or not indicator_id:
            raise StixError(f"indicator {index} requires indicator_id")
        if STIX_ID.fullmatch(indicator_id):
            object_id = _stix_id(indicator_id, "indicator")
        else:
            object_id = "indicator--" + str(uuid.uuid5(uuid.NAMESPACE_URL, "bari-sec09:" + indicator_id))
        if object_id in seen:
            raise StixError(f"duplicate indicator id: {object_id}")
        seen.add(object_id)
        kind = item.get("type")
        value = item.get("value")
        try:
            normalized = normalize_value(kind, value)
        except IntelligenceError as exc:
            raise StixError(str(exc)) from exc
        pattern_kind = {
            "ipv4": "ipv4-addr:value",
            "ipv6": "ipv6-addr:value",
            "domain": "domain-name:value",
            "url": "url:value",
            "sha256": "file:hashes.'SHA-256'",
        }.get(kind)
        if pattern_kind is None:
            raise StixError(f"unsupported indicator type: {kind}")
        created = item.get("source_created") or item.get("created")
        modified = item.get("source_modified") or created
        source = item.get("source")
        if not isinstance(source, str) or not source.strip():
            raise StixError("source provenance is required for STIX export")
        identity_id = item.get("source_identity_id") or ("identity--" + str(uuid.uuid5(uuid.NAMESPACE_URL, "bari-sec09-identity:" + source.strip())))
        identity_id = _stix_id(identity_id, "identity")
        try:
            from .engine import _time
            created = _time(created, "created").isoformat().replace("+00:00", "Z")
            modified = _time(modified, "modified").isoformat().replace("+00:00", "Z")
            valid_from = _time(item.get("created"), "created").isoformat().replace("+00:00", "Z")
            expires_raw = item.get("expires")
            expires = _time(expires_raw, "expires").isoformat().replace("+00:00", "Z")
        except IntelligenceError as exc:
            raise StixError(str(exc)) from exc
        confidence = item.get("confidence")
        if isinstance(confidence, bool) or not isinstance(confidence, int) or not 0 <= confidence <= 100:
            raise StixError("confidence must be an integer from 0 to 100")
        labels = item.get("labels", [])
        if not isinstance(labels, list) or any(not isinstance(label, str) for label in labels):
            raise StixError("labels must be an array of strings")
        revoked = item.get("revoked", False)
        if not isinstance(revoked, bool):
            raise StixError("revoked must be boolean")
        identities.setdefault(identity_id, {
            "type": "identity",
            "spec_version": "2.1",
            "id": identity_id,
            "created": created,
            "modified": modified,
            "name": source.strip(),
            "identity_class": "organization",
        })
        pattern = f"[{pattern_kind} = '{_escape_pattern(normalized)}']"
        obj = {
            "type": "indicator",
            "spec_version": "2.1",
            "id": object_id,
            "created_by_ref": identity_id,
            "created": created,
            "modified": modified,
            "name": item.get("name") or f"{kind} indicator: {normalized}",
            "pattern": pattern,
            "pattern_type": "stix",
            "valid_from": valid_from,
            "confidence": confidence,
            "labels": sorted(set(labels)),
            "revoked": revoked,
        }
        if expires_raw != NO_EXPIRY:
            obj["valid_until"] = expires
        if item.get("description"):
            obj["description"] = str(item["description"])
        refs = item.get("external_references", [])
        if refs:
            if not isinstance(refs, list) or any(not isinstance(ref, dict) for ref in refs):
                raise StixError("external_references must be an array of objects")
            obj["external_references"] = refs
        objects.append(obj)

    objects = list(identities.values()) + objects
    bundle_seed = "|".join(sorted(item["id"] for item in objects))
    bundle_id = "bundle--" + str(uuid.uuid5(uuid.NAMESPACE_URL, "bari-sec09-bundle:" + bundle_seed))
    return {"type": "bundle", "id": bundle_id, "objects": objects}
