"""Execute the two independent reader policies on four unfiltered 1200Z deals."""

import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from webgame import export, replay, store
from webgame.catalog import EDITION, EDITORIAL
from . import synthetic_alice, synthetic_wonderland
from .combined_replay import observations


def game(n, path, archive):
    # A fixed label and consecutive index determine the deal before inspecting any cards.
    seed = int.from_bytes(
        hashlib.sha256(f"1249Z independent-reader ordinary deal {n}".encode()).digest()[
            :7
        ],
        "big",
    )
    store.initialize(path)
    policies = {
        "alice": synthetic_alice.choose,
        "wonderland": synthetic_wonderland.choose,
    }
    ribbon_draw = overruled_draw = None
    ribbon_choices, letter_choices, overruled_choices = [], [], []
    with closing(store.connect(path)) as db:
        users = {}
        for role in policies:
            token = store.authenticate(
                db, role, "synthetic-study-password", register=True
            )
            users[role] = store.user(db, token)["id"]
        with patch.object(store.secrets, "randbits", return_value=seed):
            match = store.create(db, users["alice"], "alice", True)
        mid = match["id"]
        store.join(db, users["wonderland"], match["invite"], True)
        for step in range(1600):
            for role, policy in policies.items():
                v = store.view(db, users[role], mid)
                s, options = v["state"], v["choices"]
                row = {"revision": v["revision"], "chapter": s["chapter"]}
                if role == "alice" and ribbon_draw is None and "c03-6" in s["hand"]:
                    ribbon_draw = row
                if (
                    role == "wonderland"
                    and overruled_draw is None
                    and "c08-7" in s["hand"]
                ):
                    overruled_draw = row
                if v["status"] == "finished":
                    break
                usable = [o for o in options if o["id"] != "wake_up"]
                if not usable:
                    continue
                choice = policy(s, options)
                labels = {o["id"]: o["label"] for o in usable}
                if (
                    role == "alice"
                    and s["phase"] == "wandering"
                    and any(
                        "c03-6" in o["id"] and '"trimming"' in o["id"] for o in usable
                    )
                ):
                    ribbon_choices.append(
                        row
                        | {"comfits": s["comfits"]["alice"], "selected": labels[choice]}
                    )
                if (
                    role == "alice"
                    and "door/D09" in labels
                    and (choice.startswith("door/") or choice == "decline")
                ):
                    letter_choices.append(
                        row
                        | {"row": s["doors"]["D09"]["row"], "selected": labels[choice]}
                    )
                if s["phase"] == "visit_objection" and any(
                    o["label"].startswith("Overruled!") for o in usable
                ):
                    overruled_choices.append(row | {"selected": labels[choice]})
                store.submit(
                    db,
                    users[role],
                    mid,
                    f"reader-{step:05}",
                    v["revision"],
                    choice,
                    role,
                )
                break
            else:
                raise ValueError("Neither seat had a legal move")
            if v["status"] == "finished":
                break
        else:
            raise ValueError("Decision limit reached")
        archive.write_bytes(export.archive(db, users["alice"], mid, "analysis"))
    verified = replay.verify(archive)
    with ZipFile(archive) as z:
        events = [json.loads(x) for x in z.read("events.jsonl").splitlines()]
    outcomes = [
        e["data"]
        for e in events
        if e["kind"] == "departure" and e["data"].get("door") == "D09"
    ]
    return dict(
        deal=n,
        seed=seed,
        archive=archive.name,
        **verified,
        ribbon_first_seen=ribbon_draw,
        ribbon_set_out_choices=ribbon_choices,
        d09_offers=letter_choices,
        d09_departures=outcomes,
        overruled_first_seen=overruled_draw,
        overruled_legal=overruled_choices,
        effects=observations(events),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if EDITION != EDITORIAL:
        parser.error(f"Set SENTENCE_FIRST_EDITION={EDITORIAL}")
    args.output.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as tmp:
        games = [
            game(n, Path(tmp) / f"deal-{n}.db", args.output / f"ordinary-{n}.zip")
            for n in range(1, 5)
        ]
    (args.output / "observations.json").write_text(
        json.dumps(games, indent=2, ensure_ascii=False) + "\n"
    )
    print([(g["deal"], g["revisions"], g["scores"]) for g in games])


if __name__ == "__main__":
    main()
