"""Verify the combined experimental stock using two directed, scored SQL games.

Run from the repository root with the experimental edition selected:

    SENTENCE_FIRST_EDITION=0001.20261130T0820Z python3 -m webgame.study.combined_replay

Pass --archives DIRECTORY to retain the generated study ZIPs. With no option the
database and ZIPs are temporary. The receipt compares deterministic fields only.
"""

import argparse
import contextlib
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from webgame import engine, export, referees, replay, store
from webgame.catalog import CANDIDATE, CONTROL, EDITION, EDITIONS, ROOT
from webgame.common import RIBBON


HERE = Path(__file__).parent
FIXTURES = HERE / "combined-replay-fixtures.json"


def control_rejects(archive):
    check = subprocess.run(
        [sys.executable, "-m", "webgame.replay", str(archive)],
        cwd=ROOT,
        env={**os.environ, "SENTENCE_FIRST_EDITION": CONTROL},
        capture_output=True,
        text=True,
        check=False,
    )
    if not check.returncode or not check.stderr.rstrip().endswith(
        "ValueError: Use the checkout pinned by this match."
    ):
        raise RuntimeError(
            "The control referee did not reject the candidate edition pin."
        )


def observations(events):
    records = []
    pending = None
    for event in events:
        kind, data = event["kind"], event["data"]
        record = {"chapter": event["chapter"], "revision": event["revision"]}
        if kind == "declared":
            pending = None
        elif kind == "objection" and data["name"] == "Overruled!":
            pending = dict(
                record,
                kind="negate_announced",
                origin=data["origin"],
                voice_price=data["price"],
            )
            records.append(pending)
        elif kind == "overruled":
            if pending is None:
                raise AssertionError("Negate resolved without an announcement.")
            records.append(dict(record, kind="negate_resolved", lead=data["lead"]))
        elif kind == "retort":
            if pending is not None and data["effect"] == "cancel":
                records.append(
                    dict(record, kind="negate_cancelled", retort=data["name"])
                )
            if data.get("favour_source") == RIBBON:
                # The same payment can also carry Costly. The paid price and the
                # saving compared with that payment without the Ribbon are distinct.
                if data["favour"] != 1:
                    raise AssertionError(
                        "Ribbon did not reduce the actual Retort price by one."
                    )
                records.append(
                    dict(
                        record,
                        kind="discounted_retort",
                        name=data["name"],
                        wearer=data["wearer"],
                        paid=data["price"],
                    )
                )
        elif kind == "sentence_place_reward":
            records.append(
                dict(
                    record,
                    kind=kind,
                    door=data["door"],
                    name=data["name"],
                    destination=data["destination"],
                )
            )
    return records


def play(sample, database, archive):
    seed = sample["seed"]
    store.initialize(database)
    with contextlib.closing(store.connect(database)) as db:
        users = {}
        for seat in ("alice", "wonderland"):
            token = store.authenticate(
                db, "study-" + seat, "local-study-match", register=True
            )
            users[seat] = store.user(db, token)["id"]
        # Only the new match's deal seed is supplied. Both registrations, the
        # invitation, the prologue and every game choice use the entry points of the table.
        with patch.object(store.secrets, "randbits", return_value=seed):
            game = store.create(db, users["alice"], "alice", True)
        mid = game["id"]
        store.join(db, users["wonderland"], game["invite"], True)
    for rev, (seat, action) in enumerate(sample["commands"], 2):
        with contextlib.closing(store.connect(database)) as db:
            view = store.view(db, users[seat], mid)
            if view["revision"] != rev - 1 or action not in {
                o["id"] for o in view["choices"]
            }:
                raise AssertionError(
                    f"Seed {seed}, revision {rev}: {seat} was not offered {action!r}."
                )
            if action == "wake_up":
                raise AssertionError("The study requires a scored ending.")
            ack = store.submit(
                db, users[seat], mid, f"study-{rev:04d}", rev - 1, action, seat
            )
            if ack != rev:
                raise AssertionError(f"Unexpected receipt at revision {rev}.")
    with contextlib.closing(store.connect(database)) as db:
        archive.write_bytes(export.archive(db, users["alice"], mid, "analysis"))
    verified = replay.verify(archive)
    control_rejects(archive)
    with ZipFile(archive) as z:
        events = [json.loads(line) for line in z.read("events.jsonl").splitlines()]
        trace = json.loads(z.read("replay.json"))
        manifest = json.loads(z.read("manifest.json"))
    endings = [e["data"] for e in events if e["kind"] == "ending"]
    if len(endings) != 1 or endings[0].get("scores") != verified["scores"]:
        raise AssertionError("The history did not reach a scored ending.")
    measures = observations(events)
    return dict(
        seed=seed,
        commands=len(sample["commands"]),
        **verified,
        stock_sha256=manifest["stock_sha256"],
        final_state_sha256=trace["final_hash"],
        control_replay="rejected at edition check",
        witnesses=measures,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--legacy", action="store_true", help="Recreate the original 0820Z receipt."
    )
    parser.add_argument(
        "--archives", type=Path, help="Retain the two analysis ZIPs in this directory."
    )
    parser.add_argument(
        "--write-receipt", action="store_true", help="Update the checked receipt."
    )
    args = parser.parse_args()
    if EDITION != CANDIDATE:
        parser.error(
            f"Set SENTENCE_FIRST_EDITION={CANDIDATE} to load the candidate catalogue."
        )
    referee = referees.legacy if args.legacy else engine
    receipt_file = HERE / (
        "combined-replay-receipt.json"
        if args.legacy
        else "combined-replay-1007Z-receipt.json"
    )
    fixtures = json.loads(FIXTURES.read_text())
    with (
        tempfile.TemporaryDirectory() as temp,
        patch.object(referees, "DEFAULT", referee),
    ):
        scratch = Path(temp)
        exports = args.archives or scratch
        exports.mkdir(parents=True, exist_ok=True)
        games = [
            play(
                sample,
                scratch / f"{sample['seed']}.sqlite3",
                exports / f"combined-{sample['seed']}.zip",
            )
            for sample in fixtures["games"]
        ]
    kinds = [mark["kind"] for game in games for mark in game["witnesses"]]
    expected = {
        "negate_announced",
        "negate_resolved",
        "negate_cancelled",
        "discounted_retort",
        "sentence_place_reward",
    }
    if set(kinds) != expected:
        raise AssertionError("The combined games did not cover all three effects.")
    receipt = dict(
        purpose=fixtures["purpose"],
        editions=EDITIONS,
        engine=referee.BUILD,
        fixtures_sha256=hashlib.sha256(FIXTURES.read_bytes()).hexdigest(),
        counts={kind: kinds.count(kind) for kind in sorted(expected)},
        games=games,
    )
    if args.write_receipt:
        receipt_file.write_text(
            json.dumps(receipt, ensure_ascii=False, indent=2) + "\n"
        )
    elif receipt != json.loads(receipt_file.read_text()):
        raise AssertionError(
            "The result differs from the checked combined replay receipt."
        )
    print(json.dumps(receipt["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
