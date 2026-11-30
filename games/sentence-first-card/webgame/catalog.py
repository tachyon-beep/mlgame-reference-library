"""Rule content from the exact pair used to start each match."""

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTROL = "0001.20261130T0444Z"
CANDIDATE = "0001.20261130T0820Z"
EDITORIAL = "0001.20261130T1200Z"
D23_RUNG1 = "0001.20261130T1258Z"
EDITION = os.environ.get("SENTENCE_FIRST_EDITION", CONTROL)
if EDITION not in (CONTROL, CANDIDATE, EDITORIAL, D23_RUNG1):
    raise ValueError(f"Unknown Sentence First edition {EDITION!r}")
EXPERIMENTAL = EDITION in (CANDIDATE, EDITORIAL, D23_RUNG1)
VARIANT = "emmy-stock-experiments" if EXPERIMENTAL else "base"
if EDITION == D23_RUNG1:
    VARIANT = "D23-row-I-rung-1"
DATA = (
    ROOT
    / "webgame"
    / "data"
    / (f"stock-{EDITION}.json" if EDITION != CONTROL else "stock.json")
)
STOCK = json.loads(DATA.read_text())
if STOCK["alice"] != EDITION or STOCK["docket"] != "0001.20261128T1215Z":
    raise ValueError("Selected catalogue does not match its edition pins")
DOORS, CARDS = STOCK["doors"], STOCK["cards"]
ASPECTS, PROFILES = STOCK["aspects"], STOCK["profiles"]
FIGURES = [name for name, p in PROFILES.items() if p["kind"] == "figure"]
EDITIONS = {k: STOCK[k] for k in ("alice", "docket")}
CONTENT_HASH = hashlib.sha256(DATA.read_bytes()).hexdigest()
