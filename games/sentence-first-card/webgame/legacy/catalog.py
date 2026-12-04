"""Read the original referee's exact pinned stock independently of new rule data."""

import json

from ..catalog import DATA, EDITION, EXPERIMENTAL

__all__ = [
    "EDITION",
    "EXPERIMENTAL",
    "DOORS",
    "CARDS",
    "ASPECTS",
    "PROFILES",
    "FIGURES",
]
_stock = json.loads(DATA.read_bytes())
DOORS, CARDS = _stock["doors"], _stock["cards"]
ASPECTS, PROFILES = _stock["aspects"], _stock["profiles"]
FIGURES = [name for name, profile in PROFILES.items() if profile["kind"] == "figure"]
