"""Time the existing v5 fit and evaluation in a fresh directory and verify released bytes."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

from policy import ARTIFACTS


def rebuild(workers, regular=False):
    if regular:
        module = "experiments.middle_v5.run"
        shipped = Path(__file__).resolve().parent / "middle_v5" / "results"
        names = ("calibration.json", "policies.json", "evaluation.json")
    else:
        module = "experiments.ammo_v5"
        shipped = ARTIFACTS / "v5"
        names = ("training.json", "policies.json", "evaluation.json", "demo-audit.json")
    stages = {}
    hashes = {}
    with tempfile.TemporaryDirectory() as scratch:
        dest = Path(scratch)
        for stage in ("fit", "evaluate"):
            before = os.times()
            t = perf_counter()
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    module,
                    stage,
                    "--workers",
                    str(workers),
                    "--output",
                    dest,
                ],
                check=True,
            )
            wall = perf_counter() - t
            after = os.times()
            stages[stage] = {
                "wall_seconds": wall,
                "process_tree_cpu_seconds": (
                    after.children_user
                    - before.children_user
                    + after.children_system
                    - before.children_system
                ),
            }
        for name in names:
            data = (dest / name).read_bytes()
            if data != (shipped / name).read_bytes():
                raise RuntimeError(f"Rebuild differs for {name}")
            hashes[name] = sha256(data).hexdigest()
        evaluation = json.loads((dest / "evaluation.json").read_bytes())
        if regular:
            cal = json.loads((dest / "calibration.json").read_bytes())
            stages["fit"]["training_games_reconstructed"] = cal[
                "training_games_reconstructed"
            ]
            stages["fit"]["calibration_games"] = sum(
                r["games"] for r in cal["opponents"].values()
            )
            for phase, family in [
                ("held_out_games", "workshop"),
                ("demo_games", "demo"),
            ]:
                stages["evaluate"][phase] = sum(
                    r["games"] for r in evaluation[family]["opponents"].values()
                )
        else:
            training = json.loads((dest / "training.json").read_bytes())
            stages["fit"]["training_games"] = training["training_games"]
            stages["fit"]["calibration_games"] = sum(
                r["games"] for r in training["calibration"].values()
            )
            demo = json.loads((dest / "demo-audit.json").read_bytes())
            for phase, data in [("held_out_games", evaluation), ("demo_games", demo)]:
                stages["evaluate"][phase] = sum(
                    r["games"] for r in data["opponents"].values()
                )
    return {
        "workers": workers,
        "python": sys.version.split()[0],
        "stages": stages,
        "identical_files_sha256": hashes,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", choices=(1, 2, 3), type=int, default=2)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--regular",
        action="store_true",
        help="time the current third-tier release study",
    )
    args = parser.parse_args()
    args.output.write_text(
        json.dumps(rebuild(args.workers, args.regular), indent=2) + "\n"
    )
