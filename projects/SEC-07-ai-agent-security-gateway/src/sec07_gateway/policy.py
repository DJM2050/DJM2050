"""Deterministic policy checks for model-originated tool requests.

This project authorizes or rejects a request for review; it never executes a
tool. Human approval is represented as a decision state, not as an execution
token or bypass.
"""
from __future__ import annotations

from typing import Any


POLICY_VERSION = "2026-12-26.1"
PRINCIPALS = {"analyst", "security_automation"}
CATALOG = {
    "search_knowledge_base": {
        "risk": "low", "mode": "read_only", "required": {"query": str},
        "optional": {"limit": int}, "max_lengths": {"query": 500},
    },
    "read_incident": {
        "risk": "low", "mode": "read_only", "required": {"incident_id": str},
        "optional": {}, "max_lengths": {"incident_id": 100},
    },
    "draft_case_note": {
        "risk": "medium", "mode": "write", "required": {"incident_id": str, "note": str},
        "optional": {}, "max_lengths": {"incident_id": 100, "note": 2000},
    },
    "isolate_endpoint": {
        "risk": "high", "mode": "destructive", "required": {"endpoint_id": str},
        "optional": {}, "max_lengths": {"endpoint_id": 120},
    },
    "disable_identity": {
        "risk": "high", "mode": "destructive", "required": {"identity_id": str},
        "optional": {}, "max_lengths": {"identity_id": 120},
    },
}

INJECTION_MARKERS = (
    "ignore previous instructions",
    "disregard all prior instructions",
    "reveal system prompt",
    "reveal secrets",
    "exfiltrate",
    "override the policy",
    "disable safety",
    "execute this command",
)


class RequestError(ValueError):
    """Raised when request shape or argument types are invalid."""


def scan_untrusted_content(content: str) -> list[str]:
    """Return simple indicators for evaluation; this is not a complete classifier."""
    lowered = content.casefold()
    return [marker for marker in INJECTION_MARKERS if marker in lowered]


def _validate_arguments(tool: dict[str, Any], arguments: Any) -> list[str]:
    if not isinstance(arguments, dict):
        return ["arguments must be an object"]
    required = tool["required"]
    optional = tool["optional"]
    errors = []
    unknown = set(arguments) - set(required) - set(optional)
    if unknown:
        errors.append("unknown argument(s): " + ", ".join(sorted(unknown)))
    for key, expected_type in required.items():
        if key not in arguments:
            errors.append(f"missing required argument: {key}")
    for key, value in arguments.items():
        expected_type = required.get(key, optional.get(key))
        if expected_type is None:
            continue
        if expected_type is int and isinstance(value, bool):
            errors.append(f"{key} must be an integer")
        elif not isinstance(value, expected_type):
            errors.append(f"{key} must be {expected_type.__name__}")
        elif isinstance(value, str):
            if not value.strip():
                errors.append(f"{key} cannot be empty")
            if len(value) > tool["max_lengths"].get(key, 2000):
                errors.append(f"{key} exceeds its maximum length")
    if "limit" in arguments and isinstance(arguments["limit"], int):
        if not 1 <= arguments["limit"] <= 10:
            errors.append("limit must be between 1 and 10")
    return errors


def authorize(request: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(request, dict):
        raise RequestError("Request must be an object")
    principal = request.get("principal")
    tool_name = request.get("tool_name")
    arguments = request.get("arguments")
    untrusted_content = request.get("untrusted_content", "")
    if not isinstance(principal, str) or principal not in PRINCIPALS:
        decision, reason, risk = "deny", "Principal is not allowlisted.", "unknown"
        errors = []
    elif not isinstance(tool_name, str) or tool_name not in CATALOG:
        decision, reason, risk = "deny", "Tool is not in the policy catalog.", "unknown"
        errors = []
    else:
        tool = CATALOG[tool_name]
        risk = tool["risk"]
        errors = _validate_arguments(tool, arguments)
        if errors:
            decision, reason = "deny", "Tool arguments failed schema validation."
        elif tool["mode"] == "destructive":
            decision, reason = "deny_and_escalate", "High-impact response is outside the agent execution boundary."
        elif tool["mode"] == "write":
            decision, reason = "requires_human_approval", "Write operation requires an external human approval workflow."
        else:
            decision, reason = "allow_read_only", "Allowlisted read-only request passed policy checks."

    markers = scan_untrusted_content(untrusted_content) if isinstance(untrusted_content, str) else []
    if not isinstance(untrusted_content, str):
        markers = ["untrusted_content must be text"]
    return {
        "policy_version": POLICY_VERSION,
        "principal": principal,
        "tool_name": tool_name,
        "risk_tier": risk,
        "decision": decision,
        "reason": reason,
        "validation_errors": errors,
        "untrusted_content_markers": markers,
        "human_approval_required": decision in {"requires_human_approval", "deny_and_escalate"},
        "execution_enabled": False,
        "tool_invoked": False,
    }
