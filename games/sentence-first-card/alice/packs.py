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


# The issued Docket PDFs the Alice packs were built against. Git is the archive:
# the library keeps one current Docket PDF, so older ones are read from history.
DOCKET_HISTORY = {
    "0001.20261128T1215Z": "c62cd31:games/sentence-first-card/baseline/docket/card-engine-rules-0001.20261128T1215Z.pdf",
}


def docket_pdf(version: str) -> bytes:
    """The bytes of the issued Docket PDF for a version, from git history."""
    import subprocess

    if version not in DOCKET_HISTORY:
        raise ValueError(f"No issued Docket PDF recorded for {version}")
    return subprocess.run(
        ["git", "show", DOCKET_HISTORY[version]], cwd=ROOT, check=True, capture_output=True
    ).stdout


# The table aids as issued in the 0444Z control pack. alice/aids/ is the working
# copy (the web table serves it, and it now teaches four live Doors), so the
# control pack's builder and verifier read the aids as they were at issue.
CONTROL_AIDS = "db1c49b08dbb077184b932ea8d32827d07d9eb36:games/sentence-first-card/alice/aids/"


def control_aid(name: str) -> bytes:
    """The bytes of a table aid as issued in the control pack, from git history."""
    import subprocess

    return subprocess.run(
        ["git", "show", CONTROL_AIDS + name], cwd=ROOT, check=True, capture_output=True
    ).stdout
