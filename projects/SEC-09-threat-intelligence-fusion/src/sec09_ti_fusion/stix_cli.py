"""CLI for offline STIX 2.1 bundle import and export."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .stix21 import export_stix_bundle, import_stix_bundle


def import_main() -> int:
    parser = argparse.ArgumentParser(description="Import a local STIX 2.1 indicator bundle.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    bundle = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = import_stix_bundle(bundle)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"objects_imported": result["objects_imported"], "objects_skipped": len(result["objects_skipped"])}))
    return 0


def export_main() -> int:
    parser = argparse.ArgumentParser(description="Export normalized indicators as a STIX 2.1 bundle.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    bundle = export_stix_bundle(payload.get("indicators"))
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"bundle_id": bundle["id"], "objects_exported": len(bundle["objects"])}))
    return 0
