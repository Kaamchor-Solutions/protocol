#!/usr/bin/env python3
"""Fail if any internal #anchor link in the built HTML points at an id that does not exist.

    python3 scripts/check_anchors.py dist/kaamchor-protocol.html [more.html ...]
"""
from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path


class Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.links: list[tuple[int, str]] = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value is None:
                continue
            if name in ("id", "name") and (name == "id" or tag == "a"):
                self.ids.add(value)
            elif name in ("href", "xlink:href") and value.startswith("#") and len(value) > 1:
                self.links.append((self.getpos()[0], value[1:]))


# Anchors the README promises; the build must keep them.
REQUIRED = [f"p{i}" for i in range(1, 9)] + [
    "layer-a", "layer-b", "layer-c", "a0-preamble", "a4-principles", "a5-bright-lines",
    "a6-amendment-and-versioning", "b1-the-four-domains", "b7-conformance",
    "kp-c-001-engagement-lifecycle", "kp-c-004-roadmap-method", "changelog",
]


def check(path: Path, required: list[str]) -> int:
    c = Collector()
    c.feed(path.read_text(encoding="utf-8"))
    bad = [(line, ref) for line, ref in c.links if ref not in c.ids]
    for line, ref in bad:
        print(f"{path}:{line}: broken internal link #{ref}")
    missing = [r for r in required if r not in c.ids]
    for r in missing:
        print(f"{path}: promised anchor #{r} is missing")
    print(f"{path}: {len(c.links)} internal links, {len(c.ids)} ids, "
          f"{len(bad)} broken, {len(missing)} missing promised anchors")
    return len(bad) + len(missing)


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    errors = 0
    for i, arg in enumerate(argv):
        errors += check(Path(arg), REQUIRED if i == 0 else [])
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
