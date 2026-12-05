"""Where the Alice playtest packs live and what they are called.

Each pack is a study edition the web table can still serve. Built files are named
sentence-first-card-<serial>-<UTC time>-<part> (John, 4 December 2026), so the
pack for edition 0001.20261130T0444Z is
playtest-packs/sentence-first-card-0001-20261130T0444Z-playtest-pack.zip.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "playtest-packs"


def pack(edition: str) -> Path:
    """The pack file for an edition written 0001.<time> or 0001-<time>."""
    found = re.fullmatch(r"(\d{4})[.-](\d{8}T\d{4}Z)", edition)
    if not found:
        raise ValueError(f"Not an edition: {edition}")
    serial, time = found.groups()
    return PACKS / f"sentence-first-card-{serial}-{time}-playtest-pack.zip"
