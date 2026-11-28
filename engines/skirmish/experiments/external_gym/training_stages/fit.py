"""Capture the Gym learner at update 24 and verify both endpoints and all 48 update summaries."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

HERE = Path(__file__).resolve().parent
ARCHIVE = "2f7f4d84b128ae3470dc28a9de52e903a068cbe3673739ed9fd129328bb6ed56"
PROTOCOL = "45ec174c7706b10808ad73e6d9b0ea0a415197dccf3ad278d8ff8c17b24889bf"
RELEASED_PACK = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
SEED = 516101
UPDATE = 24


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def fit(app, work, out):
    sys.path.insert(0, str(app))
    from experiments.external_gym import parameter_digest
    from experiments.external_gym import run as trainer
    from spectator_policies import local_checkpoint, model_provenance

    originals = app / "experiments/external_gym/results"
    fit_source = originals / "fit.json"
    pack_source = originals / "actors.json"
    published = read(pack_source)
    if sha(pack_source) != RELEASED_PACK or sha(fit_source) != published["fit_sha256"]:
        raise ValueError("The published training outputs differ")
    published_fit = read(fit_source)
    assert published_fit["replica_seeds"][0] == SEED and trainer.REPLICAS[0] == SEED
    assert (trainer.BATCH, trainer.UPDATES) == (64, 48)

    original_update = trainer.Learner.update
    captures = []

    def capture_after_update(learner, iteration, gradients, rollouts):
        original_update(learner, iteration, gradients, rollouts)
        if iteration == UPDATE:
            captures.append(learner.actor.export())

    # fit assigns the only learner to training slot zero. A null pool keeps the
    # canonical eight-episode chunk order and executes with a single CPU worker.
    with patch.object(trainer.Learner, "update", new=capture_after_update):
        trainer.fit(work, None, replicas=(SEED,))
    replica = str(SEED)
    endpoints = read(work / "actors.json")["actors"][replica]
    trace = read(work / "fit.json")["trace"][replica]
    if (endpoints != published["actors"][replica] or trace != published_fit["trace"][replica]
            or [row["update"] for row in trace] != list(range(1, 49)) or len(captures) != 1):
        raise ValueError("Training failed to reproduce the registered replica endpoints and all 48 trace rows")
    model_hashes = {name: parameter_digest(params) for name, params in (
        ("initial", endpoints["initial"]), ("midpoint", captures[0]), ("final", endpoints["trained"])
    )}
    counts = read(work / "fit.json")["training_counts"]
    if counts["complete_games"] != 3072 or len(set(model_hashes.values())) != 3:
        raise ValueError("Unexpected rollout budget or coincident checkpoint identities")
    pack = {k: published[k] for k in ("format", "rules_version", "registered_environment", "input_features", "hidden_units")}
    pack.update(source_update=UPDATE, games_at_capture=UPDATE * trainer.BATCH,
                actors={replica: {"trained": captures[0]}})
    path = out / "midpoint.json"
    trainer.save(path, pack)
    installed, _ = local_checkpoint(path, f"{SEED}:trained", 5)
    if model_provenance(installed)["model_sha256"] != model_hashes["midpoint"]:
        raise ValueError("The serialized midpoint differs from the captured tensor")
    manifest = dict(source_commit="8898b2a", protocol_sha256=PROTOCOL, archive_sha256=ARCHIVE,
                    published_pack_sha256=RELEASED_PACK, published_fit_sha256=sha(fit_source),
                    replica_seed=SEED, training_slot=0, source_update=UPDATE, games_at_capture=UPDATE * trainer.BATCH,
                    full_run_games=counts["complete_games"], training_counts=counts, endpoints_match=True,
                    verified_trace_rows=len(trace), trace_sha256=parameter_digest(trace),
                    model_sha256=model_hashes, midpoint_key=f"{SEED}:trained", midpoint_pack_sha256=sha(path))
    trainer.save(out / "fit.json", manifest)
    print(json.dumps(manifest, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True, help="Published Gym archive from commit 8898b2a")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if sha(args.archive) != ARCHIVE or sha(HERE / "protocol.rst") != PROTOCOL:
        p.error("Supply the registered source archive and study protocol")
    with TemporaryDirectory() as directory:
        root = Path(directory)
        with ZipFile(args.archive) as archive:
            archive.extractall(root)
        fit(root / "stand-off-demo", root / "reproduced", args.output)


if __name__ == "__main__":
    main()
