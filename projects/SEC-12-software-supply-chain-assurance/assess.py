#!/usr/bin/env python3
"""Offline CycloneDX + Trivy evidence assessor; does not perform scans or remediation."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SCHEMA = "bari.sec12.assessment/v1"
SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN")
RANK = {name: index for index, name in enumerate(SEVERITIES)}
MAX_INPUT_BYTES = 20 * 1024 * 1024

class AssessmentError(ValueError):
    """Input violates the supported contract."""

def load_json(path: Path) -> tuple[dict[str, Any], str]:
    if path.stat().st_size > MAX_INPUT_BYTES:
        raise AssessmentError(f"{path.name}: input exceeds {MAX_INPUT_BYTES} byte limit")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    try:
        value = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise AssessmentError(f"{path.name}: invalid UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise AssessmentError(f"{path.name}: root must be a JSON object")
    return value, digest

def validate_sbom(sbom: dict[str, Any]) -> list[dict[str, str]]:
    if sbom.get("bomFormat") != "CycloneDX":
        raise AssessmentError("SBOM bomFormat must be CycloneDX")
    if str(sbom.get("specVersion", "")) not in {"1.4", "1.5", "1.6"}:
        raise AssessmentError("supported CycloneDX specVersion values are 1.4, 1.5 and 1.6")
    components = sbom.get("components", [])
    if not isinstance(components, list):
        raise AssessmentError("SBOM components must be an array")
    if not components:
        raise AssessmentError("SBOM must contain at least one component for this assessment profile")
    seen: set[str] = set()
    normalized: list[dict[str, str]] = []
    for index, component in enumerate(components):
        if not isinstance(component, dict):
            raise AssessmentError(f"SBOM component at index {index} must be an object")
        name, version, kind = component.get("name"), component.get("version"), component.get("type")
        if not all(isinstance(x, str) and x.strip() for x in (name, version, kind)):
            raise AssessmentError(f"SBOM component at index {index} requires non-empty name, version and type")
        identity = component.get("bom-ref") or component.get("purl") or f"{kind}:{name}@{version}"
        if not isinstance(identity, str) or not identity:
            raise AssessmentError(f"SBOM component at index {index} has invalid identity")
        if identity in seen:
            raise AssessmentError(f"duplicate SBOM component identity: {identity}")
        seen.add(identity)
        normalized.append({"identity": identity, "name": name, "version": version, "type": kind})
    return normalized

def extract_vulnerabilities(report: dict[str, Any]) -> list[dict[str, str]]:
    results = report.get("Results", [])
    if not isinstance(results, list):
        raise AssessmentError("Trivy Results must be an array")
    findings: list[dict[str, str]] = []
    for ri, result in enumerate(results):
        if not isinstance(result, dict):
            raise AssessmentError(f"Trivy result at index {ri} must be an object")
        vulnerabilities = result.get("Vulnerabilities") or []
        if not isinstance(vulnerabilities, list):
            raise AssessmentError(f"Trivy Vulnerabilities at result {ri} must be an array")
        target = str(result.get("Target", "unspecified"))
        for vi, vuln in enumerate(vulnerabilities):
            if not isinstance(vuln, dict):
                raise AssessmentError(f"Trivy vulnerability at {ri}:{vi} must be an object")
            vuln_id = vuln.get("VulnerabilityID")
            if not isinstance(vuln_id, str) or not vuln_id.strip():
                raise AssessmentError(f"Trivy vulnerability at {ri}:{vi} has no VulnerabilityID")
            severity = str(vuln.get("Severity", "UNKNOWN")).upper()
            if severity not in RANK:
                severity = "UNKNOWN"
            findings.append({
                "id": vuln_id, "severity": severity,
                "package": str(vuln.get("PkgName", "unspecified")),
                "installed_version": str(vuln.get("InstalledVersion", "unspecified")),
                "fixed_version": str(vuln.get("FixedVersion", "")),
                "target": target, "primary_url": str(vuln.get("PrimaryURL", "")),
            })
    return findings

def assess(sbom: dict[str, Any], trivy: dict[str, Any], sbom_sha256: str,
           trivy_sha256: str, fail_on: str = "CRITICAL") -> dict[str, Any]:
    if fail_on not in RANK:
        raise AssessmentError(f"unsupported fail_on severity: {fail_on}")
    components = validate_sbom(sbom)
    findings = extract_vulnerabilities(trivy)
    counts = Counter(item["severity"] for item in findings)
    blocking = [item for item in findings if item["severity"] == "UNKNOWN" or RANK[item["severity"]] <= RANK[fail_on]]
    return {
        "schema": SCHEMA,
        "policy": {"fail_on": fail_on, "decision": "fail" if blocking else "pass",
                   "blocking_findings": len(blocking)},
        "inventory": {"component_count": len(components), "components": components},
        "vulnerability_summary": {
            "total": len(findings),
            "by_severity": {severity: counts.get(severity, 0) for severity in SEVERITIES},
            "findings": findings,
        },
        "evidence": {
            "sbom_sha256": sbom_sha256, "trivy_report_sha256": trivy_sha256,
            "scanner": "Trivy report input (assessment only; no scan executed)",
        },
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sbom", type=Path, required=True)
    parser.add_argument("--trivy", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fail-on", choices=SEVERITIES, default="CRITICAL")
    args = parser.parse_args(argv)
    try:
        sbom, sbom_hash = load_json(args.sbom)
        trivy, trivy_hash = load_json(args.trivy)
        result = assess(sbom, trivy, sbom_hash, trivy_hash, args.fail_on)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (OSError, AssessmentError) as exc:
        print(f"SEC-12 input error: {exc}", file=sys.stderr)
        return 1
    print(f"SEC-12 policy={result['policy']['decision']} components={result['inventory']['component_count']} "
          f"vulnerabilities={result['vulnerability_summary']['total']} "
          f"blocking={result['policy']['blocking_findings']}")
    return 2 if result["policy"]["decision"] == "fail" else 0

if __name__ == "__main__":
    raise SystemExit(main())
