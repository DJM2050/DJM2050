#!/usr/bin/env python3
"""Replay all synthetic endpoint/network fixtures through the v2.1 SOC pipeline.

The command performs local file processing only. It does not contact Wazuh,
Security Onion, TheHive, Shuffle, or any other network service.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]


def _load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load integration module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_pipeline(fixtures_dir: Path, output_dir: Path) -> dict[str, Any]:
    endpoint = _load_module(
        "bari_wazuh_normalizer",
        ROOT / "security-lab/v2.1/adapter/normalize_event.py",
    )
    network = _load_module(
        "bari_network_normalizer",
        ROOT / "security-lab/v2.1/adapter/normalize_network_event.py",
    )
    bridge = _load_module(
        "bari_case_bridge",
        ROOT / "security-lab/v2.1/integration/case_bridge.py",
    )
    correlator = _load_module(
        "bari_event_correlator",
        ROOT / "security-lab/v2.1/integration/correlate_events.py",
    )

    source_records = [
        ("wazuh", fixtures_dir / "wazuh_alert.json", endpoint.normalize),
        ("zeek", fixtures_dir / "zeek_conn.json", network.normalize),
        ("suricata", fixtures_dir / "suricata_eve_alert.json", network.normalize),
    ]
    event_dir = output_dir / "events"
    event_dir.mkdir(parents=True, exist_ok=True)
    events = []
    for label, fixture_path, normalizer in source_records:
        raw = json.loads(fixture_path.read_text(encoding="utf-8"))
        event = normalizer(raw)
        bridge.validate_event(event)
        event_path = event_dir / f"{label}-event.json"
        event_path.write_text(json.dumps(event, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        events.append(event)

    groups = correlator.correlate(events, window_seconds=300)
    groups_path = output_dir / "correlation-groups.json"
    groups_path.write_text(json.dumps(groups, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    state_db = output_dir / "state" / "case-bridge.sqlite3"
    case_output = output_dir / "thehive-case-drafts.jsonl"
    created, duplicates = bridge.process_groups(groups, state_db, case_output)
    return {
        "source_events_normalized": len(events),
        "correlation_groups": len(groups),
        "correlated_multi_source_groups": sum(1 for group in groups if len(group["events"]) > 1),
        "case_drafts_created": created,
        "duplicate_groups_skipped": duplicates,
        "correlation_groups_file": str(groups_path),
        "event_files": [str(event_dir / f"{label}-event.json") for label, _, _ in source_records],
        "case_drafts": str(case_output),
        "remote_services_contacted": False,
        "response_actions_executed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixtures",
        type=Path,
        default=ROOT / "security-lab/v2.1/fixtures",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / ".security-lab/v2.1-demo",
    )
    args = parser.parse_args()
    result = run_pipeline(args.fixtures, args.output_dir)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
