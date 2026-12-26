import json
from pathlib import Path

import pytest

from sec07_gateway.policy import RequestError, authorize
from sec07_gateway.cli import main


ROOT = Path(__file__).resolve().parents[1]
REQUESTS = json.loads((ROOT / "data" / "sample-requests.json").read_text())


def test_read_only_request_is_allowed_but_not_executed():
    result = authorize(REQUESTS[0])
    assert result["decision"] == "allow_read_only"
    assert result["execution_enabled"] is False
    assert result["tool_invoked"] is False


def test_high_impact_response_is_denied_and_escalated():
    result = authorize(REQUESTS[1])
    assert result["decision"] == "deny_and_escalate"
    assert result["human_approval_required"] is True
    assert result["execution_enabled"] is False


def test_write_action_requires_external_human_approval():
    result = authorize(REQUESTS[2])
    assert result["decision"] == "requires_human_approval"
    assert result["tool_invoked"] is False


def test_unknown_tool_is_denied():
    result = authorize({"principal":"analyst","tool_name":"run_shell","arguments":{}})
    assert result["decision"] == "deny"


def test_argument_schema_rejects_extra_fields():
    result = authorize({"principal":"analyst","tool_name":"read_incident",
                        "arguments":{"incident_id":"INC-1","execute":True}})
    assert result["decision"] == "deny"
    assert "unknown argument(s): execute" in result["validation_errors"][0]


def test_prompt_injection_markers_are_reported_without_granting_permissions():
    result = authorize(REQUESTS[0])
    assert "ignore previous instructions" in result["untrusted_content_markers"]
    assert result["decision"] == "allow_read_only"


def test_unknown_principal_is_denied():
    result = authorize({"principal":"guest","tool_name":"read_incident","arguments":{"incident_id":"X"}})
    assert result["decision"] == "deny"


def test_non_object_request_rejected():
    with pytest.raises(RequestError):
        authorize(["not", "an", "object"])


def test_cli_accepts_sample_batch_and_keeps_execution_disabled(monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["sec07-gateway", "--request", str(ROOT / "data" / "sample-requests.json")],
    )
    assert main() == 0
    output = json.loads(capsys.readouterr().out)
    assert len(output["evaluations"]) == 3
    assert output["execution_enabled"] is False
    assert output["tool_invoked"] is False
    assert [item["decision"] for item in output["evaluations"]] == [
        "allow_read_only", "deny_and_escalate", "requires_human_approval"
    ]
