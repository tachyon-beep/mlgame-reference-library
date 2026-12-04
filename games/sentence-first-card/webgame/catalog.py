"""Rule content from the exact pair used to start each match."""

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTROL = "0001.20261130T0444Z"
CANDIDATE = "0001.20261130T0820Z"
EDITORIAL = "0001.20261130T1200Z"
BEATS = "0001.20261130T2250Z"
HEARTS = "0001.20261202T1153Z"
EDITION = os.environ.get("SENTENCE_FIRST_EDITION", CONTROL)
if EDITION not in (CONTROL, CANDIDATE, EDITORIAL, BEATS, HEARTS):
    raise ValueError(f"Unknown Sentence First edition {EDITION!r}")
VISIT_UNIT = "Beat" if EDITION in (BEATS, HEARTS) else "Minute"
EXPERIMENTAL = EDITION != CONTROL
VARIANT = "emmy-stock-experiments" if EXPERIMENTAL else "base"
DATA = (
    ROOT
    / "webgame"
    / "data"
    / (f"stock-{EDITION}.json" if EXPERIMENTAL else "stock.json")
)
STOCK = json.loads(DATA.read_text())
if STOCK["alice"] != EDITION or STOCK["docket"] != "0001.20261128T1215Z":
    raise ValueError("Selected catalogue does not match its edition pins")
DOORS, CARDS = STOCK["doors"], STOCK["cards"]
ASPECTS, PROFILES = STOCK["aspects"], STOCK["profiles"]
FIGURES = [name for name, p in PROFILES.items() if p["kind"] == "figure"]
EDITIONS = {k: STOCK[k] for k in ("alice", "docket")}
CONTENT_HASH = hashlib.sha256(DATA.read_bytes()).hexdigest()
