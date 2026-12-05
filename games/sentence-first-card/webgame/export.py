"""Portable, scoped research records. Only completed tables can release the replay seed."""

import csv
import io
import json
from zipfile import ZIP_DEFLATED, ZipFile

from . import cooperation, engine, history, referees, store, visit_baselines

from .catalog import VARIANT

SCHEMA = "sentence-first.study.2"
DECISION_FIELDS = ("revision", "role", "action", "chapter", "phase", "received")


def csv_file(fields, rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                k: (store.dumps(v) if isinstance(v, (list, dict)) else v)
                for k, v in row.items()
            }
        )
    return output.getvalue()


def lines(rows):
    return "".join(store.dumps(r) + "\n" for r in rows)


def event_tables(events):
    files = {}
    chapters, income, visits = {}, [], []
    attempted_stages = set()
    for event in events:
        ch = event["chapter"]
        c = chapters.setdefault(
            ch,
            dict(
                chapter=ch,
                events=0,
                attempts=0,
                retries=0,
                stage_kept_open=0,
                concessions=0,
                late=0,
                sentence_paid=0,
                notice_paid=0,
                first_event=event["recorded"],
                last_event=event["recorded"],
            ),
        )
        c["events"] += 1
        c["last_event"] = event["recorded"]
        typ, data = event["kind"], event["data"]
        if typ == "commit":
            attempted_stages.clear()
        if typ == "declared":
            c["attempts"] += 1
            if not data.get("soft"):
                stage = (data["door"], data["stage"])
                if stage in attempted_stages:
                    c["retries"] += 1
                attempted_stages.add(stage)
        if typ == "retry":
            c["stage_kept_open"] += 1
        if typ == "let_it_pass":
            c["concessions"] += 1
        if typ == "visit_end" and data.get("reason") == "late":
            c["late"] += 1
        if typ == "prize_income":
            for entry in data["ledger"]:
                income.append(dict(chapter=ch, **entry))
                c[entry["type"] + "_paid"] += entry["paid"]
        if typ in (
            "commit",
            "declared",
            "payment",
            "checked",
            "retry",
            "let_it_pass",
            "visit_end",
            "decline",
            "turned_away",
            "soft_spot",
            "concession_named",
        ):
            visits.append(
                dict(
                    chapter=ch,
                    revision=event["revision"],
                    seq=event["seq"],
                    kind=typ,
                    detail=data,
                )
            )
    files["chapters.csv"] = csv_file(
        [
            "chapter",
            "events",
            "attempts",
            "retries",
            "stage_kept_open",
            "concessions",
            "late",
            "sentence_paid",
            "notice_paid",
            "first_event",
            "last_event",
        ],
        chapters.values(),
    )
    files["income.csv"] = csv_file(
        ["chapter", "door", "age_rank", "type", "offered", "paid", "lost", "deferred"],
        income,
    )
    files["attempts.csv"] = csv_file(
        ["chapter", "revision", "seq", "kind", "detail"], visits
    )
    return files


def archive(db, uid, mid, scope):
    if scope not in ("public", "seat", "analysis"):
        raise store.Failure(400, "Select a valid export scope.")
    with store.transaction(db, write=False):
        game = store.member(db, uid, mid)
        if not game["snapshot"] or (
            scope == "analysis" and game["status"] != "finished"
        ):
            raise store.Failure(
                409, "Full play data becomes available after the match."
            )
        referee = store.check_version(game)
        seat = game["seat"]
        events = store.events(
            db, mid, scope if scope == "analysis" else seat if scope == "seat" else None
        )
        commands = [
            dict(r)
            for r in db.execute(
                """SELECT revision,role,action,expected_revision,chapter,phase,received,state_hash
                       FROM commands WHERE match_id=? ORDER BY revision""",
                (mid,),
            )
        ]
        participant_codes = {
            r["role"]: r["study_code"]
            for r in db.execute(
                "SELECT role,study_code FROM seats JOIN participants USING(account) WHERE match_id=?",
                (mid,),
            )
        }
        notes = [
            dict(r)
            for r in db.execute(
                "SELECT role,message,recorded,revision,question_id,context_revision FROM notes WHERE match_id=? AND (?='analysis' OR (?='seat' AND role=?)) ORDER BY id",
                (mid, scope, scope, seat),
            )
        ]
    state = json.loads(game["snapshot"])
    meta = dict(
        schema=SCHEMA,
        match=mid,
        scope=scope,
        seat=seat if scope == "seat" else None,
        status=game["status"],
        revision=game["revision"],
        alice=game["alice_version"],
        docket=game["docket_version"],
        engine=game["engine_build"],
        stock_sha256=game["content_hash"],
        variant=VARIANT,
        created=game["created"],
        updated=game["updated"],
        scores=state["scores"],
        winner=state["result"],
    )
    if scope == "analysis":
        meta["participants"] = participant_codes
        meta["playtest_answers"] = [
            {key: note[key] for key in ("role", "question_id", "context_revision", "message")}
            for note in notes if note["question_id"]
        ]
    if game["open_placement"]:
        meta["open_placement"] = True
    if game["live_doors"] != 5:
        meta["live_doors"] = game["live_doors"]
    if game["docket_rules"] != "0001":
        meta["docket_rules"] = game["docket_rules"]
    if referee is not referees.legacy:
        meta["event_vocabulary"] = {"docket": meta["docket"], "field": "data.docket_refs"}
    files = {"events.jsonl": lines(events), "manifest.json": json.dumps(meta, indent=2)}
    files.update(event_tables(events))
    files["position.json"] = json.dumps(
        referee.project(state, seat if scope == "seat" else None),
        ensure_ascii=False,
        indent=2,
    )
    if scope in ("analysis", "seat"):
        files["notes.jsonl"] = lines(notes)

    def verified_positions():
        try:
            for revision, state_at_revision, effects in history.positions(
                game["seed"], commands, referee, bool(game["open_placement"]), game["live_doors"], game["docket_rules"]
            ):
                yield revision, state_at_revision, effects
        except ValueError as exc:
            raise store.Failure(
                409, "The stored history differs from its pinned referee."
            ) from exc
        if revision != game["revision"] or engine.digest(
            state_at_revision
        ) != engine.digest(state):
            raise store.Failure(
                409, "The saved position differs from the committed history."
            )

    if scope in ("public", "seat"):
        # Rebuild the views using the same projection as the actual browser. Private draft
        # edits do not produce observation rows for a seat whose information did not change.
        audience = seat if scope == "seat" else None
        observations = []
        last_hash = None
        for revision, historical, _ in verified_positions():
            position = referee.project(historical, audience)
            current_hash = engine.digest(position)
            if current_hash != last_hash:
                observations.append(
                    store.dumps({"revision": revision, "state": position})
                )
                last_hash = current_hash
        files["observations.jsonl"] = "\n".join(observations) + "\n"
    if scope == "seat":
        files["my-decisions.csv"] = csv_file(
            DECISION_FIELDS,
            [c for c in commands if c["role"] == seat],
        )
    if scope == "analysis":
        files["visit-baselines.csv"] = csv_file(
            visit_baselines.FIELDS, visit_baselines.rows(verified_positions())
        )
        files["replay.json"] = json.dumps(
            {
                "seed": game["seed"],
                "commands": commands,
                "final_hash": engine.digest(state),
            },
            ensure_ascii=False,
        )
        files["cooperation.csv"] = csv_file(
            cooperation.FIELDS, cooperation.rows(events)
        )
        files["decisions.csv"] = csv_file(DECISION_FIELDS, commands)
    files["README.txt"] = (
        "Sentence First study record. Times are UTC server receipt times, including pauses and disconnects.\n"
        "Chapter 0 is the opening. Events are in committed order. A revision can contain several effects.\n"
        "In chapters.csv retries counts repeat stage declarations within one visit. stage_kept_open counts the decision to leave a gap. attempts.csv gives ordered details.\n"
        "income.csv covers the combined cap: Sentence is paid before Notice, oldest first in each group.\n"
        "Concession, Late and clean rewards are separate events. A missing row means no recorded income of that type.\n"
        "Position is the current public or seat view. Scoped observations give the same view over time. Analysis archives also include the original seed, actions and hashes.\n"
        "Rebuild the full state and both seats' observations using the pinned checkout and python -m webgame.replay ARCHIVE.zip.\n"
        "The final manifest uses opaque participant codes for seat-swap and repeat-play analysis. Notes are optional participant text. Handles, account IDs, invites and credentials are excluded.\n"
    )
    if scope == "analysis":
        files["README.txt"] += cooperation.GUIDE + visit_baselines.GUIDE
    if referee is not referees.legacy:
        files["README.txt"] += (
            "In events.jsonl, data.docket_refs lists applicable Docket Appendix A codes or shared plain terms. "
            "The manifest pins the Docket edition. Read kind and data to distinguish a declaration, payment, pass "
            "or result. Multiple events can refer to one action. Events without a mapped term omit the field.\n"
        )
    buf = io.BytesIO()
    with ZipFile(buf, "w", ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    return buf.getvalue()
