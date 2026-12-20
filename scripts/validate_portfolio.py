#!/usr/bin/env python3
"""Dependency-free QA for the DJM2050 GitHub profile README and its visual assets."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"


class ReadmeHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.images: list[tuple[str, str]] = []
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag.lower() == "img":
            self.images.append((values.get("src") or "", values.get("alt") or ""))
        elif tag.lower() == "a":
            self.links.append(values.get("href") or "")


def local_path(value: str) -> Path | None:
    value = value.strip()
    if not value or value.startswith("#"):
        return None
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc:
        return None
    path = parsed.path
    if not path:
        return None
    return (ROOT / path).resolve()


def main() -> int:
    errors: list[str] = []
    if not README.is_file():
        print("ERROR: README.md is missing")
        return 1

    text = README.read_text(encoding="utf-8")
    parser = ReadmeHTMLParser()
    parser.feed(text)

    markdown_images = [
        (match.group(2), match.group(1))
        for match in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", text)
    ]
    images = parser.images + markdown_images
    for src, alt in images:
        if not alt.strip():
            errors.append(f"Image has missing alt text: {src or '<empty src>'}")
        path = local_path(src)
        if path is not None:
            try:
                path.relative_to(ROOT.resolve())
            except ValueError:
                errors.append(f"Image path escapes repository: {src}")
                continue
            if not path.is_file():
                errors.append(f"Referenced image does not exist: {src}")
            elif path.suffix.lower() == ".svg":
                try:
                    root = ET.parse(path).getroot()
                    if root.tag.split("}")[-1] != "svg":
                        errors.append(f"Referenced SVG has invalid root: {src}")
                    if not any(node.tag.split("}")[-1] == "title" for node in root.iter()):
                        errors.append(f"Referenced SVG has no <title>: {src}")
                    if not any(node.tag.split("}")[-1] == "desc" for node in root.iter()):
                        errors.append(f"Referenced SVG has no <desc>: {src}")
                except ET.ParseError as exc:
                    errors.append(f"Referenced SVG is not valid XML ({src}): {exc}")

    markdown_links = [
        match.group(1)
        for match in re.finditer(r"(?<!!)\[[^\]]+\]\(([^)]+)\)", text)
    ]
    for href in parser.links + markdown_links:
        path = local_path(href)
        if path is None:
            continue
        try:
            path.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"Relative link escapes repository: {href}")
            continue
        if not path.exists():
            errors.append(f"Referenced local file does not exist: {href}")

    if errors:
        print("\n".join(f"ERROR: {item}" for item in errors))
        return 1

    print(f"PASS: README parsed; {len(images)} images have alt text and valid local assets; "
          f"{len(parser.links) + len(markdown_links)} links checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
