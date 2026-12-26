"""Optional local-model analyst drafting CLI; all output remains non-executable."""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .engine import assess, load_incident
from .llm import LocalOllamaProvider, generate_draft


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a citation-validated SEC-03 analyst draft.")
    parser.add_argument("--input", required=True, help="Validated incident JSON file")
    parser.add_argument("--model", required=True, help="Name of a locally installed Ollama model")
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434/api/generate",
                        help="Loopback Ollama-compatible endpoint; remote hosts are rejected")
    parser.add_argument("--output", help="Optional JSON output path")
    args = parser.parse_args()

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    incident = load_incident(payload)
    assessment = assess(incident)
    provider = LocalOllamaProvider(model=args.model, endpoint=args.endpoint)
    result = generate_draft(asdict(incident), assessment, provider)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
