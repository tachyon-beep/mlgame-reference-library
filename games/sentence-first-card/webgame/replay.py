"""Verify a finished analysis ZIP against the current rules, including every ordered effect."""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from . import engine, lifecycle
from .catalog import CONTENT_HASH, EDITIONS
from .export import SCHEMA


def verify(path, observation=None):
    with ZipFile(path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        if manifest["scope"] != "analysis" or manifest["schema"] != SCHEMA:
            raise ValueError("A complete analysis export is required.")
        if (
            any(manifest[k] != v for k, v in EDITIONS.items())
            or manifest["engine"] != engine.BUILD
            or manifest["stock_sha256"] != CONTENT_HASH
        ):
            raise ValueError("Use the checkout pinned by this match.")
        trace = json.loads(archive.read("replay.json"))
        recorded = [
            json.loads(line) for line in archive.read("events.jsonl").splitlines()
        ]
    s = lifecycle.new_game(trace["seed"])
    pos = 0

    def compare(rev, effects):
        nonlocal pos
        for e in effects:
            if (
                pos >= len(recorded)
                or recorded[pos]["revision"] != rev
                or any(recorded[pos][k] != v for k, v in e.items())
            ):
                raise ValueError(f"Effect mismatch at revision {rev}, event {pos + 1}")
            pos += 1
        if observation:
            observation(rev, s)

    compare(1, s.pop("_events", []))
    last = 1
    for c in trace["commands"]:
        if c["expected_revision"] != last or c["revision"] != last + 1:
            raise ValueError(f"Missing decision after revision {last}")
        effects = engine.advance(s, c["role"], c["action"])
        last = c["revision"]
        if engine.digest(s) != c["state_hash"]:
            raise ValueError(f"State mismatch at revision {last}")
        compare(last, effects)
    if (
        pos != len(recorded)
        or trace["final_hash"] != engine.digest(s)
        or last != manifest["revision"]
        or manifest["scores"] != s["scores"]
        or manifest["winner"] != s["result"]
    ):
        raise ValueError("Final position or event history differs")
    return {
        "revisions": last,
        "events": pos,
        "scores": s["scores"],
        "winner": s["result"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument(
        "--view",
        choices=["public", "alice", "wonderland"],
        help="Print the selected observation at every revision as JSONL.",
    )
    args = parser.parse_args()

    def show(rev, s):
        print(
            json.dumps(
                {
                    "revision": rev,
                    "state": engine.project(
                        s, None if args.view == "public" else args.view
                    ),
                },
                ensure_ascii=False,
            )
        )

    result = verify(args.archive, show if args.view else None)
    if not args.view:
        print(json.dumps(result))
