"""Five evaluated settings of the same linear Veteran policy on the presentation board."""
import json
from pathlib import Path

import calibrated_lineup
from policy_packs import load_policies


STUDY = Path(__file__).resolve().parent / "experiments" / "policy_scale_v5"
PACK_SHA256 = "77755cc94feea36dcdcdcb4f6fe326f87ca18cf93d4f49445aee9a255b9f9c9e"
SUMMARY_SHA256 = "f025be8c2263e5f99159bee261030275b606394124021f9336c3bc20e104caf9"


def load_lineup():
    parents, catalog = calibrated_lineup.load_lineup()
    pack = STUDY / "results/policies.json"
    calibrated_lineup._checked(pack, PACK_SHA256)
    report = json.loads(calibrated_lineup._checked(STUDY / "results/summary.json", SUMMARY_SHA256))
    calibrated_lineup._checked(STUDY / "protocol.rst", report["protocol_sha256"])
    scaled = load_policies(pack, rules_version=5)
    if set(scaled) != set(report["scales"]):
        raise ValueError("The confidence settings differ from the evaluated settings")
    models = {"reference": parents["reference"]}
    opponents = []
    for key in report["scales"]:
        scale = float(key)
        if scaled[key] != tuple(scale * weight for weight in parents["veteran"]):
            raise ValueError(f"Scale {key} differs from the evaluated Veteran coefficients")
        name = f"scale_{round(scale * 100)}"
        models[name] = scaled[key]
        row = report["demo"]["pooled"][key]
        opponents.append({"id": name, "label": f"Veteran ×{key}", "weight_parent": "Veteran",
                          "weight_scale": scale, "source_pack_sha256": PACK_SHA256,
                          "wins": row["losses"], "draws": row["draws"], "losses": row["wins"],
                          "games": row["games"]})
    return models, {**catalog, "opponents": opponents, "study": {
        "arena_family": "Fixed demo arena", "held_out_seeds": report["demo"]["matched_seeds"],
        "counts_perspective": "reference"}}
