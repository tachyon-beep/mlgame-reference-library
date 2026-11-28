"""Load printed D6 slots, preserving a single identity for multi-clause skills."""
from functools import lru_cache
import json
from pathlib import Path


@lru_cache(maxsize=1)
def groups():
    base = Path(__file__).resolve().parents[1]
    data = json.loads((base / "skill-sets.json").read_text())
    ids = {r["id"] for r in json.loads((base / "mechanics.json").read_text())["mechanics"]}
    for group, slots in data["groups"].items():
        if [s["face"] for s in slots] != list(range(1, 7)):
            raise ValueError(f"Incomplete D6 group {group}")
        for slot in slots:
            if slot["id"] != f"skill.{group}.{slot['face']}":
                raise ValueError(f"Invalid slot identity in {group}")
            if not set(slot["refs"] + slot.get("scarcity_replaces_refs", [])) <= ids:
                raise ValueError(f"Unknown effect in {slot['id']}")
    return data["groups"]
