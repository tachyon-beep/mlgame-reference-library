"""Audit and archive the D23 pilot by matched block, retaining incomplete games."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

from webgame.catalog import CONTROL, D23_RUNG1, ROOT
from .d23_pilot import PROMPT_ID, schedule
from .d23_summary import write_summary


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def transcripts(raw, output):
    entries = [json.loads(line) for line in raw.read_text().splitlines()]
    output.write_bytes(gzip.compress(raw.read_bytes(), mtime=0))
    return entries


def verify_archive(path, edition, transcript):
    other = D23_RUNG1 if edition == CONTROL else CONTROL
    result = None
    for pin in (edition, other):
        checked = subprocess.run(
            [sys.executable, "-m", "webgame.study.d23_pilot", "--measure", str(path),
             "--transcript", str(transcript)],
            cwd=ROOT,
            env={**os.environ, "SENTENCE_FIRST_EDITION": pin},
            capture_output=True,
            text=True,
        )
        if pin == edition:
            checked.check_returncode()
            result = json.loads(checked.stdout)
        elif not checked.returncode or not checked.stderr.rstrip().endswith(
            "ValueError: Use the checkout pinned by this match."
        ):
            raise ValueError("Wrong-pin replay did not reject the game")
    return result


def paired_diagnostics(rows):
    pairs = []
    for block in range(1, 5):
        for sol_as in ("alice", "wonderland"):
            assigned = [
                r for r in rows
                if r["block"] == block and r[sol_as] == "gpt-6.2-sol"
            ]
            if any(r["status"] != "complete" for r in assigned):
                continue
            by_stock = {r["edition"]: r for r in assigned}
            old, new = by_stock[CONTROL], by_stock[D23_RUNG1]
            old_offers, new_offers = old["metrics"]["offers"], new["metrics"]["offers"]
            common = sorted(old_offers.keys() & new_offers.keys(), key=int)
            pairs.append(dict(
                block=block, sol_as=sol_as, control_game=old["game"], candidate_game=new["game"],
                shared_offer_chapters=common,
                control_selected=sum(old_offers[c]["chosen"] for c in common),
                candidate_selected=sum(new_offers[c]["chosen"] for c in common),
                control_winner=old["verified"]["winner"],
                candidate_winner=new["verified"]["winner"],
            ))
    count = sum(len(p["shared_offer_chapters"]) for p in pairs)
    control_select = sum(p["control_selected"] for p in pairs)
    candidate_select = sum(p["candidate_selected"] for p in pairs)
    collapse = []
    if len(pairs) == 8:
        for seat in ("alice", "wonderland"):
            other = "alice" if seat == "wonderland" else "wonderland"
            if all(p["candidate_winner"] == other for p in pairs):
                predecessor_deals = [
                    block for block in range(1, 5)
                    if all(p["control_winner"] != other for p in pairs if p["block"] == block)
                ]
                if len(predecessor_deals) >= 2:
                    collapse.append(dict(seat=seat, predecessor_deals=predecessor_deals))
    return dict(pairs=pairs, shared_opportunities=count,
                control_selected=control_select, candidate_selected=candidate_select,
                avoidance_flag=(control_select - candidate_select) * 5 >= count if count else None,
                whole_game_screen_complete=len(pairs) == 8, collapse_flags=collapse)


def audit(input_dir, output):
    output.mkdir(parents=True, exist_ok=True)
    report = []
    contexts = set()
    for i, game in enumerate(schedule(), 1):
        dest = output / f"game-{i:02d}"
        folder = input_dir / dest.name
        status = folder / "status.json"
        row = dict(game=i, **game, status="unstarted")
        report.append(row)
        if not status.exists():
            continue
        received = json.loads(status.read_text())
        if (
            any(received.get(k) != v for k, v in game.items())
            or received["prompt_sha256"] != PROMPT_ID
        ):
            raise ValueError(f"Unregistered game {i}")
        row.update(received)
        dest.mkdir(exist_ok=True)
        if row["status"] == "started":
            continue
        entries = (
            transcripts(folder / "decisions.jsonl", dest / "decisions.jsonl.gz")
            if (folder / "decisions.jsonl").exists()
            else []
        )
        used = set(e["thread"] for e in entries)
        if len(used) > 2 or used & contexts:
            raise ValueError("Cross-game model context")
        contexts.update(used)
        row["measured"] = {
            "decisions": len(entries),
            "malformed": sum(e["retry"] for e in entries),
            "model_latency_seconds": round(
                sum(e["latency_seconds"] for e in entries), 2
            ),
            "tokens": dict(
                sum((Counter(e["tokens"] or {}) for e in entries), Counter())
            ),
        }
        if row["status"] != "complete":
            continue
        db_archive = folder / "analysis.zip"
        row.update(verify_archive(db_archive, row["edition"], dest / "decisions.jsonl.gz"))
        shutil.copyfile(db_archive, dest / "analysis.zip")
        row["archive_sha256"] = hashlib.sha256(db_archive.read_bytes()).hexdigest()
        with ZipFile(db_archive) as archive:
            commands = json.loads(archive.read("replay.json"))["commands"]
        accepted = {}
        seat_threads = {}
        for e in entries:
            if row[e["seat"]] != e["model"]:
                raise ValueError("Wrong model at seat")
            if seat_threads.setdefault(e["seat"], e["thread"]) != e["thread"]:
                raise ValueError("Seat thread changed")
            try:
                action = json.loads(e["returned"])["action"]
            except (TypeError, ValueError, KeyError):
                continue
            if action in {c["id"] for c in e["position"]["choices"]}:
                accepted[e["revision"]] = (e["seat"], action)
        expected = {c["expected_revision"]: (c["role"], c["action"]) for c in commands}
        if accepted != expected:
            raise ValueError(f"Model choices disagree with SQL history in game {i}")
    blocks = []
    for n in range(1, 5):
        group = [r for r in report if r["block"] == n]
        complete = [r for r in group if r["status"] == "complete"]
        deals = {r["metrics"]["main_deal_sha256"] for r in complete}
        known_deals = deals - {None}
        if len(known_deals) > 1:
            raise ValueError(f"Main deal mismatch in block {n}")
        blocks.append(
            dict(
                block=n,
                completed=len(complete),
                same_deal_confirmed=len(complete) == 4
                and len(deals) == 1
                and None not in deals,
            )
        )
    groups = []
    for edition in (CONTROL, D23_RUNG1):
        for sol_as in ("alice", "wonderland"):
            complete = [
                r
                for r in report
                if r["status"] == "complete"
                and r["edition"] == edition
                and r[sol_as] == "gpt-6.2-sol"
            ]
            eligible = sum(len(r["metrics"]["offers"]) for r in complete)
            selected = sum(r["metrics"]["selected"] for r in complete)
            necessary = sum(r["metrics"]["indispensable"] for r in complete)
            groups.append(
                dict(
                    edition=edition,
                    sol_as=sol_as,
                    completed=len(complete),
                    eligible=eligible,
                    selected=selected,
                    bypassed=sum(r["metrics"]["bypassed"] for r in complete),
                    unresolved=sum(r["metrics"]["unresolved"] for r in complete),
                    indispensable=necessary,
                    per_offer=necessary / eligible if eligible else None,
                    per_visit=necessary / selected if selected else None,
                    winners=dict(Counter(r["verified"]["winner"] for r in complete)),
                )
            )
    result = dict(
        blocks=blocks,
        groups=groups,
        games=report,
        paired_diagnostics=paired_diagnostics(report),
        counts=dict(Counter(r["status"] for r in report)),
    )
    dump(output / "study.json", result)
    write_summary(result, output)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_dir", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    print(json.dumps(audit(args.input_dir, args.output)["counts"]))
