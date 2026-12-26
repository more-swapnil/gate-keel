#!/usr/bin/env python3
"""Read the single authoritative Gate-Keel version."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "VERSION"


def read_kit_version() -> str:
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    if not version:
        raise SystemExit("VERSION is empty.")
    return version


if __name__ == "__main__":
    print(read_kit_version())
