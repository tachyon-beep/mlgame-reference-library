"""Rebuild the registered Gym output-scale score and matched-cluster bounds."""
import argparse
import hashlib
import json
from pathlib import Path

from experiments.policy_scale_v5 import analysis as linear


HERE = Path(__file__).resolve().parent
PROTOCOL_SHA256 = "482eb0baf360758668e2810c2e176e7d727b8e339ea4b7647ae6c962e7162818"
BOOTSTRAP = {"demo": 914372000, "workshop": 914372001}


def schedule(family):
    return linear.schedule(family, demo_first=914370000, workshop_first=914371000)


def analyze(ledger_path):
    if hashlib.sha256((HERE / "protocol.rst").read_bytes()).hexdigest() != PROTOCOL_SHA256:
        raise ValueError("The registered Gym scale protocol has changed")
    ledger = linear.load_ledger(ledger_path, registered_schedule=schedule)
    return {
        "protocol_sha256": PROTOCOL_SHA256,
        "ledger_sha256": hashlib.sha256(ledger_path.read_bytes()).hexdigest(),
        "perspective": "scaled Gym opponent",
        "scales": list(linear.SCALES),
        "bootstrap_replicates": 10000,
        "lower_quantile": 0.0125,
        **{family: linear.family_analysis(ledger, family, registered_schedule=schedule, bootstrap_seed=seed)
           for family, seed in BOOTSTRAP.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=HERE / "results/matches.csv")
    parser.add_argument("--output", type=Path, default=HERE / "results/summary.json")
    parser.add_argument("--check", action="store_true", help="verify the saved summary without writing")
    args = parser.parse_args()
    encoded = json.dumps(analyze(args.ledger), indent=2, allow_nan=False) + "\n"
    if args.check:
        if args.output.read_text() != encoded:
            parser.exit(1, "Saved Gym scale summary differs from the registered analysis\n")
        print("Gym scale summary matches the registered analysis.")
    else:
        args.output.write_text(encoded)
        print(args.output)


if __name__ == "__main__":
    main()
