"""Verify a finished analysis ZIP against the current rules, including every ordered effect."""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from . import cooperation, engine, history, referees, visit_baselines
from .catalog import CONTENT_HASH, EDITIONS, VARIANT
from .export import DECISION_FIELDS, SCHEMA, csv_file, event_tables


def verify(path, observation=None, *, view=None):
    """Observers receive referee state, or the build's own projection for a named view."""
    if view not in (None, "public", "alice", "wonderland"):
        raise ValueError("Unknown observation view")
    with ZipFile(path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        if (
            manifest["scope"] != "analysis"
            or manifest["status"] != "finished"
            or manifest["schema"] not in ("sentence-first.study.1", SCHEMA)
        ):
            raise ValueError("A complete analysis export is required.")
        if (
            any(manifest[k] != v for k, v in EDITIONS.items())
            or manifest.get("variant") != VARIANT
            or manifest["stock_sha256"] != CONTENT_HASH
        ):
            raise ValueError("Use the checkout pinned by this match.")
        referee = referees.for_build(manifest["engine"])
        open_placement = manifest.get("open_placement", False)
        if type(open_placement) is not bool or (
            open_placement and referee is referees.legacy
        ):
            raise ValueError("Invalid placement option for this referee")
        live_doors = manifest.get("live_doors", 5)
        if live_doors not in (3, 4, 5) or (live_doors != 5 and referee is referees.legacy):
            raise ValueError("Invalid live Door count for this referee")
        docket_rules = manifest.get("docket_rules", "0001")
        if docket_rules not in ("0001", "0002") or (docket_rules != "0001" and referee is referees.legacy):
            raise ValueError("Invalid Docket rules for this referee")
        trace = json.loads(archive.read("replay.json"))
        recorded = [
            json.loads(line) for line in archive.read("events.jsonl").splitlines()
        ]
        position = json.loads(archive.read("position.json"))
        last, pos = 0, 0
        s = None

        def checked_positions():
            nonlocal last, pos, s
            for last, s, effects in history.positions(
                trace["seed"], trace["commands"], referee, open_placement, live_doors, docket_rules
            ):
                for effect in effects:
                    # Receipt times come from the server clock. Compare the deterministic fields.
                    if pos >= len(recorded):
                        raise ValueError(
                            f"Missing effect at revision {last}, event {pos + 1}"
                        )
                    logged = recorded[pos]
                    if (
                        last > 1
                        and logged["recorded"]
                        != trace["commands"][last - 2]["received"]
                    ):
                        raise ValueError(
                            f"Receipt time mismatch at revision {last}, event {pos + 1}"
                        )
                    expected = dict(effect, revision=last, seq=pos + 1)
                    if engine.digest(
                        {k: logged.get(k) for k in expected}
                    ) != engine.digest(expected):
                        raise ValueError(
                            f"Effect mismatch at revision {last}, event {pos + 1}"
                        )
                    pos += 1
                if observation:
                    observation(
                        last,
                        s
                        if view is None
                        else referee.project(s, None if view == "public" else view),
                    )
                yield last, s, effects

        if manifest["schema"] == SCHEMA:
            expected = csv_file(
                visit_baselines.FIELDS, visit_baselines.rows(checked_positions())
            )
            if archive.read("visit-baselines.csv").decode() != expected:
                raise ValueError("Visit baselines differ from the replay")
            measured = event_tables(recorded)
            measured["decisions.csv"] = csv_file(DECISION_FIELDS, trace["commands"])
            for name, content in measured.items():
                if archive.read(name).decode() != content:
                    raise ValueError(f"{name} differs from the replay")
        else:
            for _ in checked_positions():
                pass

        if (
            pos != len(recorded)
            or trace["final_hash"] != engine.digest(s)
            or type(manifest["revision"]) is not int
            or last != manifest["revision"]
            or engine.digest(manifest["scores"]) != engine.digest(s["scores"])
            or not s["result"]
            or manifest["winner"] != s["result"]
            or engine.digest(position) != engine.digest(referee.project(s))
        ):
            raise ValueError("Final position or event history differs")
        if manifest["schema"] == SCHEMA or "cooperation.csv" in archive.namelist():
            expected = csv_file(cooperation.FIELDS, cooperation.rows(recorded))
            if archive.read("cooperation.csv").decode() != expected:
                raise ValueError("Cooperation measurements differ from the replay")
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
                    "state": s,
                },
                ensure_ascii=False,
            )
        )

    result = verify(args.archive, show if args.view else None, view=args.view)
    if not args.view:
        print(json.dumps(result))
