"""Rule content from the exact pair used to start each match."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "webgame" / "data" / "stock.json"
STOCK = json.loads(DATA.read_text())
DOORS, CARDS = STOCK["doors"], STOCK["cards"]
ASPECTS, PROFILES = STOCK["aspects"], STOCK["profiles"]
FIGURES = [name for name, p in PROFILES.items() if p["kind"] == "figure"]
EDITIONS = {k: STOCK[k] for k in ("alice", "docket")}
CONTENT_HASH = hashlib.sha256(DATA.read_bytes()).hexdigest()
