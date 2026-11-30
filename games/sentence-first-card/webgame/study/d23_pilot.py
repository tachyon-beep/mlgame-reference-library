"""Play registered D23 comparisons through SQL using two blinded, live model seats."""

import argparse
from contextlib import closing
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import random
import re
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from webgame import engine, export, history, referees, replay, store
from webgame.catalog import CONTROL, D23_RUNG1, EDITION, STOCK, ROOT
from webgame.study.pilot_players import CodexSeats, INSTRUCTIONS, SOL, TERRA

PROMPT_ID = hashlib.sha256(INSTRUCTIONS.encode()).hexdigest()
HERE = Path(__file__).parent
# Public commitment to a seed stream; derive once without consulting deals/exposure.
SEEDS = [
    int.from_bytes(
        hashlib.sha256(f"Sentence First D23 pilot v1 block {i}".encode()).digest()[:7],
        "big",
    )
    for i in range(1, 5)
]


def schedule():
    rows = []
    for block, seed in enumerate(SEEDS, 1):
        group = [
            dict(block=block, seed=seed, edition=edition, alice=a, wonderland=w)
            for edition in (CONTROL, D23_RUNG1)
            for a, w in ((SOL, TERRA), (TERRA, SOL))
        ]
        random.Random(f"D23 v1 order {block}").shuffle(group)
        rows.extend(group)
    return rows


def table(db, seed):
    uids = {}
    for seat in engine.SEATS:
        token = store.authenticate(db, seat, "disposable-local-study", register=True)
        uids[seat] = store.user(db, token)["id"]
    with (
        patch.object(store.secrets, "randbits", return_value=seed),
        patch.object(referees, "DEFAULT", engine),
    ):
        room = store.create(db, uids["alice"], "alice", True)
    store.join(db, uids["wonderland"], room["invite"], True)
    return uids, room["id"]


def reference():
    html = (ROOT / "alice/aids/Large-Type-Table-Reference.html").read_text()
    body = html.split("<body>", 1)[1].split("</body>", 1)[0]
    from html import unescape

    plain = unescape(re.sub("<[^>]*>", " ", body))
    return re.sub(r"0001\.\d{8}T\d{4}Z", "", " ".join(plain.split()))


def packet(view, last_seq, first):
    state = view["state"]
    live = [door for door in state["board"] if door in STOCK["doors"]]
    refs = {"doors": {d: STOCK["doors"][d] for d in live}, "aspects": STOCK["aspects"]}
    ids = set(state.get("hand", [])) | {
        p["card"] for p in state["pieces"].values() if p.get("card")
    }
    refs["cards"] = {c: STOCK["cards"][c] for c in ids if c in STOCK["cards"]}
    refs["profiles"] = {
        p["name"]: STOCK["profiles"][p["name"]]
        for p in state["pieces"].values()
        if p["name"] in STOCK["profiles"]
    }
    if first:
        # All published card identities are public. The ordering of physical decks is private.
        refs.update(
            table_rules=reference(),
            card_library=STOCK["cards"],
            profile_library=STOCK["profiles"],
            door_library=STOCK["doors"],
        )
    return dict(
        seat=view["seat"],
        revision=view["revision"],
        state=state,
        events=[
            {k: e[k] for k in ("seq", "chapter", "kind", "text", "data")}
            for e in view["events"]
            if e["seq"] > last_seq
        ],
        choices=view["choices"],
        reference=refs,
    )


def append(path, data):
    with path.open("a") as f:
        f.write(json.dumps(data, ensure_ascii=False) + "\n")
        f.flush()


def pilot_game(index, output):
    condition = schedule()[index - 1]
    if EDITION != condition["edition"]:
        raise ValueError(
            f"Start this game with SENTENCE_FIRST_EDITION={condition['edition']}"
        )
    output.mkdir(parents=True, exist_ok=False)
    receipt = dict(
        **condition,
        game=index,
        prompt_sha256=PROMPT_ID,
        effort="low",
        referee=engine.BUILD,
        status="started",
    )
    status = output / "status.json"
    status.write_text(json.dumps(receipt, indent=2))
    database = output / "game.sqlite3"
    store.initialize(database)
    with closing(store.connect(database)) as db, TemporaryDirectory() as empty_dir:
        users, mid = table(db, condition["seed"])
        seats = None
        try:
            seats = CodexSeats(empty_dir)
            threads = {role: seats.seat(condition[role]) for role in engine.SEATS}
            sent = dict.fromkeys(engine.SEATS, 0)
            first = set(engine.SEATS)
            while True:
                views = [store.view(db, users[r], mid) for r in engine.SEATS]
                if views[0]["status"] == "finished":
                    break
                # The game permits either seat to resign at any time; only ask seats
                # with a game decision now. For simultaneous choices, take Alice first.
                view = next(
                    v for v in views if any(c["id"] != "wake_up" for c in v["choices"])
                )
                role, rev = view["seat"], view["revision"]
                if rev > 500:
                    raise RuntimeError(
                        "Reached the registered 500-decision game budget"
                    )
                position = packet(view, sent[role], role in first)
                first.discard(role)
                valid = {c["id"] for c in view["choices"]}
                sent[role] = max((e["seq"] for e in view["events"]), default=0)
                for attempt in range(2):
                    answer, metrics = seats.choose(threads[role], position)
                    try:
                        choice = json.loads(answer)["action"]
                    except (TypeError, ValueError, KeyError):
                        choice = None
                    append(
                        output / "decisions.jsonl",
                        dict(
                            seat=role,
                            model=condition[role],
                            revision=rev,
                            retry=attempt,
                            position=position,
                            returned=answer,
                            **metrics,
                        ),
                    )
                    if isinstance(choice, str) and choice in valid:
                        break
                    position = {
                        "retry": "Return one of the offered legal action IDs.",
                        "choices": view["choices"],
                    }
                else:
                    raise ValueError("Two malformed choices on one revision")
                got = store.submit(
                    db, users[role], mid, f"pilot-{rev:06d}", rev, choice, role
                )
                if got != rev + 1:
                    raise ValueError("Wrong SQL acknowledgement")
                append(
                    output / "receipts.jsonl",
                    dict(seat=role, revision=got, choice=choice),
                )
            z = output / "analysis.zip"
            z.write_bytes(export.archive(db, users["alice"], mid, "analysis"))
            receipt.update(
                verified=replay.verify(z), metrics=measure(z), status="complete"
            )
        except Exception as e:
            receipt.update(status="incomplete", reason=str(e))
            raise
        finally:
            status.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
            if seats is not None:
                seats.close()


def measure(archive):
    with ZipFile(archive) as z:
        trace = json.loads(z.read("replay.json"))
        cooper = list(csv.DictReader(io.StringIO(z.read("cooperation.csv").decode())))
        visits = list(
            csv.DictReader(io.StringIO(z.read("visit-baselines.csv").decode()))
        )
    # Derive offers independently of the choice log; a player may reconsider a Door.
    offers = {}
    deal_hash = None
    mornings = {}
    for rev, state, events in history.positions(trace["seed"], trace["commands"], engine):
        if any(e["kind"] == "morning" for e in events):
            mornings[state["chapter"]] = {
                name: {"composure": a["composure"], "flustered": a["flustered"], "shushed": a["shushed"]}
                for name, a in state["aspects"].items()
            }
        if state["phase"] == "setup_figures" and deal_hash is None:
            deal_hash = engine.digest(
                {k: state[k] for k in ("board", "hall", "set_aside", "decks")}
            )
        if (
            state["chapter"]
            and state["phase"] == "commit"
            and state["doors"].get("D23", {}).get("row") == 1
        ):
            allowed = [
                c["id"][5:]
                for c in engine.options(state, "alice")
                if c["id"].startswith("door/")
            ]
            if "D23" in allowed:
                offers.setdefault(
                    state["chapter"], dict(revision=rev, alternatives=allowed)
                )
    for chapter, observation in offers.items():
        visit = next((v for v in visits if int(v["chapter"]) == chapter), None)
        selected = bool(visit and visit["door"] == "D23")
        stages = [r for r in cooper if int(r["chapter"]) == chapter and r["door"] == "D23"]
        following = next((v for v in visits if int(v["chapter"]) == chapter + 1), None)
        observation.update(
            stages=stages if selected else [],
            next_morning_aspects=mornings.get(chapter + 1),
            next_night_door=following["door"] if following else None,
            chosen=selected,
            resolved=visit is not None,
            commit=visit,
            indispensable=selected
            and any(
                r["both_indispensable_fixed_allocation"] == "1" for r in stages
            ),
        )
    return dict(
        main_deal_sha256=deal_hash,
        offers=offers,
        selected=sum(e["chosen"] for e in offers.values()),
        bypassed=sum(e["resolved"] and not e["chosen"] for e in offers.values()),
        unresolved=sum(not e["resolved"] for e in offers.values()),
        indispensable=sum(e["indispensable"] for e in offers.values()),
    )


def verify_packets(archive, transcript):
    """Check the exact content actually delivered against a replay of both seats."""
    with ZipFile(archive) as z:
        trace = json.loads(z.read("replay.json"))
        events = [json.loads(line) for line in z.read("events.jsonl").splitlines()]
    with gzip.open(transcript, "rt") as f:
        records = [json.loads(line) for line in f]
    by_revision = {}
    for record in records:
        by_revision.setdefault(record["revision"], []).append(record)
    seen = set()
    sequence = dict.fromkeys(engine.SEATS, 0)
    for revision, state, _ in history.positions(trace["seed"], trace["commands"], engine):
        entries = by_revision.pop(revision, [])
        if not entries:
            if revision <= len(trace["commands"]):
                raise ValueError(f"Missing model packet at revision {revision}")
            continue
        seat = trace["commands"][revision - 1]["role"]
        choices = engine.options(state, seat)
        visible = [e for e in events if e["revision"] <= revision and e["visibility"] in ("public", seat)]
        view = dict(seat=seat, revision=revision, choices=choices, state=engine.project(state, seat), events=visible)
        first = packet(view, sequence[seat], seat not in seen)
        retry = {"retry": "Return one of the offered legal action IDs.", "choices": choices}
        if len(entries) > 2:
            raise ValueError("More than one model re-prompt")
        for i, (entry, expected) in enumerate(zip(entries, [first, retry])):
            if entry["seat"] != seat or entry["retry"] != i or entry["position"] != expected:
                raise ValueError(f"Seat packet does not reproduce at revision {revision}, attempt {i}")
        seen.add(seat)
        sequence[seat] = max((e["seq"] for e in visible), default=0)
    if by_revision:
        raise ValueError("Transcript contains decisions past the replay")
    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--game", type=int, choices=range(1, 17))
    modes.add_argument(
        "--measure", type=Path, help="Verify and measure a completed analysis archive"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--transcript", type=Path, help="Audit the exact delivered seat packets")
    args = parser.parse_args()
    if args.game:
        if not args.output:
            parser.error("Supply a new output directory")
        pilot_game(args.game, args.output)
    elif args.measure:
        print(
            json.dumps(
                {
                    "verified": replay.verify(args.measure),
                    "metrics": measure(args.measure),
                    **({"verified_seat_packets": verify_packets(args.measure, args.transcript)}
                       if args.transcript else {}),
                }
            )
        )
    else:
        print(json.dumps(schedule(), indent=2))


if __name__ == "__main__":
    main()
