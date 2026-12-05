"""Table and chapter procedures for the pinned, two-seat Alice game."""

from itertools import combinations
import random

from . import modifiers
from .catalog import ASPECTS, CARDS, DOORS, FIGURES
from .common import choice, emit, other, spawn_piece


SEATS = ("alice", "wonderland")
ROWS = (None, "I", "II", "III", "IV")
OPENERS = ("O1", "O2", "O3")
TRIALS = ("T1", "T2", "T3")
HOME = {
    "Hall": ("Bank of the Pool", "Dripping Creature"),
    "Wood": ("Duchess’s Kitchen", "Footman"),
    "Tea-Table": ("Tea-Table", "Guest"),
    "Croquet": ("Rose-Garden", "Card Soldier"),
    "Shore": ("Rocks", "Lobster"),
    "Court": ("Jury-Box", "Juror"),
}
PLACES = {place for place, _ in HOME.values()}
COMPANIONS = {companion for _, companion in HOME.values()}
HEAD_STARTS = {"O1": "A Bottle Marked “DRINK ME”", "O2": "A Cake Marked “EAT ME”"}
ENDING = {
    "alice": "Alice wakes with her head in her sister’s lap. Which of the six had the last word?",
    "wonderland": "The sentence is read, everybody moves one place on, and there is a clean cup. Which Alice sits down?",
    "draw": "The jurors are still writing on their slates.",
}
OUTCOME_KEY = {
    "clean": "Kept Her Head",
    "muddled": "Muddled Through",
    "sentence": "Sentenced",
}


def _step(s, phase, actor):
    s["phase"], s["actor"] = phase, actor


def _title(door):
    return DOORS[door]["name"]


def _new_aspects():
    return {
        name: {"composure": 0, "flustered": False, "shushed": False} for name in ASPECTS
    }


LIVE_DOORS = (3, 4, 5)


def _live(s):
    """The number of live Doors (Docket OB-10, VA-02). Four in the ordinary game, three
    easier, five harder. A game recorded before the choice existed played five, and its
    state carries no "live" key, so its replays and snapshots stay as recorded."""
    return s.get("live", 5)


RULES = (None, "0002")


def _docket_0002(s):
    """Docket 0002.20261205T0204Z: income is uncapped and an invented rule adds nothing to
    a clean award (FLOW-BACK F1, F3). A game recorded before these rules carries no
    "rules" key, so its replays and snapshots stay as recorded."""
    return s.get("rules") == "0002"


def new_game(seed: int, open_placement=False, live=5, rules=None):
    """Start with the prologue. The main deal does not exist until the prologue ends."""
    if live not in LIVE_DOORS:
        raise ValueError("The number of live Doors is 3, 4 or 5")
    if rules not in RULES:
        raise ValueError("Unknown rules option")
    s = {
        "seed": seed,
        "open_placement": open_placement,
        "phase": "opener_placement",
        "actor": "wonderland",
        "chapter": 0,
        "prologue_round": 1,
        "opener_extra": 2,
        "bonus": None,
        "trial": None,
        "trial_entered": False,
        "result": None,
        "board": [],
        "doors": {},
        "hall": [],
        "set_aside": [],
        "aspects": _new_aspects(),
        "pieces": {},
        "next_piece": 1,
        "known_hand": [],
        "scores": dict.fromkeys(SEATS, 0),
        "comfits": {"alice": 0, "wonderland": 3},
        "turns": dict.fromkeys(SEATS, 0),
        "hands": {seat: [] for seat in SEATS},
        "decks": {seat: [] for seat in SEATS},
        "discards": {seat: [] for seat in SEATS},
        "passes": 0,
        "clock_used": False,
        "visit": None,
        "drafts": {},
        "recovery_due": False,
        "resolved": [],
        "_events": [],
    }
    if live != 5:
        s["live"] = live
    if rules:
        s["rules"] = rules
    for door in OPENERS:
        enter_door(s, door)
    emit(
        s,
        "prologue",
        "Down the Rabbit-Hole. Wonderland places two more Dripping Creatures.",
    )
    emit(
        s,
        "opening_line",
        "When the ceiling is that high and the door is that low, which size ought a person to be?",
        speaker="wonderland",
    )
    return s


def _local(s, where, kind=None):
    return [
        uid
        for uid, p in s["pieces"].items()
        if p["loc"] == where and (not kind or p["kind"] == kind)
    ]


def has_room(s, door, kind):
    if door not in s["board"]:
        return False
    loc = [s["pieces"][uid]["kind"] for uid in _local(s, door)]
    if kind in ("figure", "companion"):
        return loc.count("figure") + loc.count("companion") < 4
    return kind not in ("personage", "place") or kind not in loc


def remove_piece(s, uid):
    """Leave play once. Attached cards follow their host; tokens have no discard."""
    p = s["pieces"].get(uid)
    if p is None:
        return
    if p["kind"] == "personage" and not p["known"]:
        from .attempts import reveal

        reveal(s, uid, by_alice=False)
    for attached in _local(s, uid, "trimming"):
        remove_piece(s, attached)
    del s["pieces"][uid]
    card = p.get("card")
    if card and card in CARDS:
        s["discards"][p["owner"]].append(card)
        if card in s["known_hand"]:
            s["known_hand"].remove(card)
    emit(
        s,
        "removed",
        f"{p['name']} leaves play.",
        piece=uid,
        name=p["name"],
        location=p["loc"],
    )


def draw(s, seat, count=1):
    cards = s["decks"][seat][:count]
    del s["decks"][seat][: len(cards)]
    s["hands"][seat].extend(cards)
    if cards:
        emit(
            s,
            "draw",
            f"{seat.title()} draws {len(cards)}.",
            seat=seat,
            count=len(cards),
        )
    return cards


def _put_door(s, door, row):
    d = DOORS[door]
    s["board"].append(door)
    s["doors"][door] = {
        "row": row,
        "tokens": d["sentence"],
        "notice": bool(d["notice_row"]),
        "hints": 0,
        "seals": {},
    }
    emit(
        s, "door_entered", f"{_title(door)} enters at {ROWS[row]}.", door=door, row=row
    )


def enter_door(s, door_id, row=1):
    _put_door(s, door_id, row)
    for crossed in range(1, row + 1):
        arrivals(s, door_id, crossed)


def arrivals(s, door_id, row, summoned=None):
    """Resolve one forward crossing. Morning shares summoned across its batch."""
    for line in DOORS[door_id]["arrivals"]:
        if line["row"] != ROWS[row]:
            continue
        name = line["piece"]
        if name in FIGURES:
            kind = "figure"
        elif name in PLACES:
            kind = "place"
        elif name in COMPANIONS:
            kind = "companion"
        else:
            kind = "personage"
        if kind == "personage" and summoned is not None:
            if name in summoned:
                continue
            summoned.add(name)
        if not has_room(s, door_id, kind):
            emit(
                s,
                "arrival_skipped",
                f"No {kind} space for {name}.",
                door=door_id,
                name=name,
            )
            continue
        existing = next(
            (
                uid
                for uid, p in s["pieces"].items()
                if kind == "personage" and p["kind"] == kind and p["name"] == name
            ),
            None,
        )
        if existing:
            from .attempts import reveal

            reveal(s, existing, by_alice=False)
            s["pieces"][existing]["loc"] = door_id
            uid = existing
        else:
            uid = spawn_piece(
                s, name, kind, "wonderland", door_id, temporary=kind == "place"
            )
        emit(
            s,
            "arrival",
            f"{name} arrives at {_title(door_id)}.",
            door=door_id,
            piece=uid,
            name=name,
        )


def _refresh_aspects(s):
    for a in s["aspects"].values():
        if not a["flustered"]:
            a["composure"] = max(3, a["composure"])
        a.update(flustered=False, shushed=False)


def _begin_commit(s):
    s["drafts"] = {}
    _step(s, "commit", "alice")


def _commit_options(s):
    from . import attempts

    draft = s["drafts"].get("alice", {})
    available = [
        a for a, v in s["aspects"].items() if v["composure"] > 0 and not v["shushed"]
    ]
    if not draft.get("door"):
        opts = [choice("decline", "Decline this visit")]
        min_size = 1 if s["chapter"] else 2
        if len(available) >= min_size:
            opts.extend(
                choice("door/" + d, _title(d), DOORS[d].get("entry", ""))
                for d in s["board"]
            )
        if s["chapter"]:
            for d in s["board"]:
                if s["doors"][d]["hints"]:
                    for uid in attempts.hint_targets(s, d):
                        opts.append(
                            choice(
                                f"hint/{d}/{uid}",
                                f"Spend a Hint at {_title(d)} on {uid}",
                            )
                        )
        return opts
    visitors = draft["visitors"]
    kit = draft["kit"]
    limit = 3 if s["chapter"] else 2
    opts = [choice("back", "Reconsider the Door")]
    opts.extend(
        choice("aspect/" + a, ("Remove " if a in visitors else "Bring ") + a)
        for a in available
        if a in visitors or len(visitors) < limit
    )
    if s["chapter"]:
        for uid, p in s["pieces"].items():
            if (
                p["loc"] == "riverbank"
                and p["owner"] == "alice"
                and p["kind"] in ("item", "companion")
                and (uid in kit or len(kit) < 2)
            ):
                opts.append(
                    choice(
                        "kit/" + uid,
                        ("Remove " if uid in kit else "Carry ") + p["name"],
                        uid,
                    )
                )
    if len(visitors) >= (1 if s["chapter"] else 2):
        opts.append(
            choice("commit", f"Visit {_title(draft['door'])}", ", ".join(visitors))
        )
    return opts


def _toggle(items, value):
    if value in items:
        items.remove(value)
    else:
        items.append(value)


def reveal_hint(s, door, uid):
    from . import attempts

    attempts.spend_hint(s, door, uid)


def _select_visit(s, action):
    from . import attempts

    if action.startswith("hint/"):
        _, door, uid = action.split("/")
        reveal_hint(s, door, uid)
    elif action == "decline":
        s["drafts"] = {}
        emit(s, "decline", "Alice declines the visit.")
        end_visit(s, "decline")
    elif action.startswith("door/"):
        s["drafts"]["alice"] = {"door": action[5:], "visitors": [], "kit": []}
    elif action == "back":
        s["drafts"] = {}
    else:
        draft = s["drafts"]["alice"]
        if action.startswith("aspect/"):
            _toggle(draft["visitors"], action[7:])
        elif action.startswith("kit/"):
            _toggle(draft["kit"], action[4:])
        else:
            door = draft["door"]
            s["visit"] = {
                **draft,
                "stage": 0,
                "minute": 0,
                "objections": 3,
                "hand_notion": False,
                "muddled": False,
                "conceded": [],
            }
            s["drafts"] = {}
            _step(s, "visit_action", "alice")
            emit(
                s,
                "commit",
                f"Alice visits {_title(door)}.",
                door=door,
                visitors=draft["visitors"][:],
                kit=draft["kit"][:],
            )
            if s["chapter"]:
                attempts.peeve(s, door, "visit")
            emit(s, "entry", DOORS[door]["entry"], door=door)


def _opener_end(s, reason):
    visit = s["visit"]
    finished = reason in ("clean", "muddled")
    if not finished and s["prologue_round"] == 1:
        s["visit"] = None
        s["prologue_round"] = 2
        for d in OPENERS:
            s["doors"][d]["row"] = 2
        _refresh_aspects(s)
        for p in s["pieces"].values():
            p["used"] = False
        emit(
            s,
            "opener_round",
            "The openers move to row II. Unspent Comfits carry over.",
            round=2,
        )
        _begin_commit(s)
        return
    door = visit["door"] if finished else None
    s["bonus"] = door if reason == "clean" else "residue"
    for d in OPENERS:
        ending = OUTCOME_KEY[reason] if d == door else "Left behind"
        emit(s, "opener_ending", DOORS[d]["outcomes"][ending], door=d, outcome=ending)
    s.update(
        board=[], doors={}, pieces={}, visit=None, drafts={}, aspects=_new_aspects()
    )
    s["comfits"] = dict.fromkeys(SEATS, 0)
    _main_setup(s)


def _main_setup(s):
    _step(s, "main_setup", None)
    rng = random.Random(s["seed"])
    ordinary = [d for d in sorted(DOORS) if DOORS[d]["pool"] == "ordinary"]
    little = [d for d in ordinary if DOORS[d]["size"] == "Little"]
    rng.shuffle(little)
    opening = little[: _live(s)]
    rest = [d for d in ordinary if d not in opening]
    rng.shuffle(rest)
    s["hall"], s["set_aside"] = rest[:13], rest[13:]
    for door, row in zip(opening, [1, 2, 3, 1, 2]):  # cut to the live count
        _put_door(s, door, row)
    spawn_piece(s, "The Queen of Hearts", "personage", "wonderland", opening[1])
    for door in opening:
        for row in range(1, s["doors"][door]["row"] + 1):
            arrivals(s, door, row)
    spawn_piece(s, "Thoughts of Dinah", "place", "alice", "riverbank")
    for seat in SEATS:
        deck = sorted(uid for uid, c in CARDS.items() if c["side"].lower() == seat)
        rng.shuffle(deck)
        s["decks"][seat] = deck
    s["setup_left"] = 3
    _step(s, "setup_figures", "wonderland")


def _after_figures(s):
    _step(s, "main_setup", None)
    s["setup_left"] = 0
    s["comfits"] = dict.fromkeys(SEATS, 5)
    for seat in SEATS:
        draw(s, seat, 5)
    if s["bonus"] == "residue":
        _step(s, "setup_residue", "wonderland")
    else:
        if s["bonus"] in HEAD_STARTS:
            spawn_piece(
                s, HEAD_STARTS[s["bonus"]], "item", "alice", "riverbank", setup=True
            )
        _first_morning(s)


def _first_morning(s):
    s["chapter"] = 1
    _refresh(s)


def _refresh(s):
    _step(s, "morning", None)
    s["clock_used"] = False
    s["passes"] = 0
    _refresh_aspects(s)
    for p in s["pieces"].values():
        p.update(used=False, shushed=False)
        if p["kind"] == "personage":
            p["peeve"] = False
    for seat in SEATS:
        s["comfits"][seat] = min(12, s["comfits"][seat] + 3)
        draw(s, seat)
        s["turns"][seat] = 4
    if s["chapter"] == 1 and s["bonus"] == "O3":
        s["turns"]["alice"] += 1
    s["drafts"] = {}
    emit(
        s, "morning", f"Morning {s['chapter']}. Wandering begins.", chapter=s["chapter"]
    )
    _step(s, "wandering", "wonderland" if s["chapter"] % 2 else "alice")


def _next_morning(s):
    _step(s, "morning", None)
    s["chapter"] += 1
    s["crossings"] = {}
    for door in s["board"]:
        local = s["doors"][door]
        if local["row"] < len(DOORS[door]["rows"]):
            local["row"] += 1
            s["crossings"][door] = local["row"]
            emit(
                s,
                "advance",
                f"{_title(door)} advances to {ROWS[local['row']]}.",
                door=door,
                row=local["row"],
            )
    if not s["trial_entered"] and s["chapter"] >= 5 and not s["trial"]:
        _step(s, "morning_book", "wonderland")
    else:
        _admit_and_refill(s)


def _admit_and_refill(s):
    if (
        s["trial"]
        and not s["trial_entered"]
        and s["chapter"] >= 3
        and (len(s["board"]) < _live(s) or s["chapter"] >= 5)
    ):
        _put_door(s, s["trial"], 1)
        s["crossings"][s["trial"]] = 1
        s["trial_entered"] = True
    _refill(s)


def _refill(s):
    if len(s["board"]) < _live(s) and s["hall"]:
        _step(s, "morning_refill", "wonderland")
        return
    summoned = set()
    crossings = s.pop("crossings")
    for door in s["board"]:
        if door in crossings:
            arrivals(s, door, crossings[door], summoned)
    if s["recovery_due"]:
        _begin_recovery(s)
    else:
        _refresh(s)


def _begin_recovery(s):
    s["drafts"] = {}
    if _local(s, "offstage"):
        _step(s, "recovery_pieces", "wonderland")
    else:
        _begin_loose(s)


def _room_after_assignments(s, door, kind, assigned):
    occupants = [s["pieces"][uid]["kind"] for uid in _local(s, door)]
    occupants.extend(
        s["pieces"][uid]["kind"]
        for uid, destination in assigned.items()
        if destination == door
    )
    if kind in ("figure", "companion"):
        return sum(k in ("figure", "companion") for k in occupants) < 4
    return kind not in occupants


def _begin_loose(s):
    s["drafts"] = {seat: {} for seat in SEATS}
    if _local(s, "loose", "sleeve") and s["board"]:
        _step(s, "recovery_notions", "both")
    else:
        _complete_recovery(s)


def _complete_recovery(s):
    for seat in SEATS:
        for uid, dest in s["drafts"].get(seat, {}).items():
            if dest:
                s["pieces"][uid]["loc"] = dest
            emit(
                s,
                "notion_recovery",
                f"{uid} returns to {_title(dest)}."
                if dest
                else f"{uid} remains loose.",
                piece=uid,
                destination=dest or "loose",
            )
    s["recovery_due"] = False
    _refresh(s)


def _unassigned(s, seat):
    assigned = s["drafts"].get(seat, {})
    where = "offstage" if s["phase"] == "recovery_pieces" else "loose"
    return next(
        (
            uid
            for uid in _local(s, where)
            if s["pieces"][uid]["owner"] == seat and uid not in assigned
        ),
        None,
    )


def _recover_options(s, seat):
    uid = _unassigned(s, seat)
    if not uid:
        return []
    p = s["pieces"][uid]
    is_sleeve = p["kind"] == "sleeve"
    label = (p["name"] if not is_sleeve else "Sleeve") + " • " + uid
    opts = [choice("leave", "Leave " + label + " in place")]
    for door in s["board"]:
        if is_sleeve or _room_after_assignments(
            s, door, p["kind"], s["drafts"].get(seat, {})
        ):
            opts.append(choice("assign/" + door, f"Assign {label} to {_title(door)}"))
    return opts


def _recover(s, seat, action):
    uid = _unassigned(s, seat)
    s["drafts"].setdefault(seat, {})[uid] = (
        action[7:] if action.startswith("assign/") else None
    )
    if s["phase"] == "recovery_pieces" and not _unassigned(s, seat):
        for assigned, dest in s["drafts"][seat].items():
            if dest:
                s["pieces"][assigned]["loc"] = dest
                emit(
                    s,
                    "piece_recovery",
                    f"{s['pieces'][assigned]['name']} returns to {_title(dest)}.",
                    piece=assigned,
                    door=dest,
                )
        _begin_loose(s)
    elif s["phase"] == "recovery_notions" and all(
        not _unassigned(s, role) for role in SEATS
    ):
        _complete_recovery(s)


def after_turn(s, seat, passed=False):
    if s["phase"] != "wandering" or seat != s["actor"]:
        raise ValueError("A Wandering turn must belong to the acting seat.")
    if passed:
        s["passes"] += 1
        emit(s, "pass", f"{seat.title()} passes.", seat=seat)
    else:
        if s["turns"][seat] <= 0:
            raise ValueError("No Wandering Turns remain.")
        s["turns"][seat] -= 1
        s["passes"] = 0
    if s["passes"] < 2:
        s["actor"] = other(seat)
        return
    s["turns"] = dict.fromkeys(SEATS, 0)
    s["drafts"] = {}
    for role in SEATS:
        if len(s["hands"][role]) > 7:
            s["drafts"][role] = {"discard": [], "confirmed": False}
    if s["drafts"]:
        _step(s, "hand_trim", "both")
    else:
        _begin_commit(s)


def _trim_options(s, seat):
    draft = s["drafts"].get(seat)
    if not draft or draft["confirmed"]:
        return []
    chosen = draft["discard"]
    excess = len(s["hands"][seat]) - 7
    opts = []
    for cid in s["hands"][seat]:
        if cid in chosen or len(chosen) < excess:
            opts.append(
                choice(
                    "card/" + cid,
                    ("Keep " if cid in chosen else "Discard ") + CARDS[cid]["name"],
                    cid,
                )
            )
    if len(chosen) == excess:
        opts.append(
            choice("submit", "Confirm discards", "Both seats disclose together.")
        )
    return opts


def _trim(s, seat, action):
    draft = s["drafts"][seat]
    if action.startswith("card/"):
        _toggle(draft["discard"], action[5:])
        return
    draft["confirmed"] = True
    if not all(x["confirmed"] for x in s["drafts"].values()):
        return
    for role, decided in s["drafts"].items():
        for cid in decided["discard"]:
            s["hands"][role].remove(cid)
            s["discards"][role].append(cid)
            if cid in s["known_hand"]:
                s["known_hand"].remove(cid)
        emit(
            s,
            "discard",
            f"{role.title()} discards {len(decided['discard'])}.",
            seat=role,
            cards=decided["discard"][:],
        )
    _begin_commit(s)


def _departure(s, door, why):
    # Remove trimmings before their hosts move or disappear.
    for uid in _local(s, door, "trimming"):
        remove_piece(s, uid)
    for uid in _local(s, door):
        p = s["pieces"][uid]
        kind = p["kind"]
        if why == "clean" and kind in ("personage", "figure", "companion"):
            for attached in _local(s, uid, "trimming"):
                remove_piece(s, attached)
        if kind == "companion" or (
            kind == "place" and (p.get("temporary") or why == "clean")
        ):
            remove_piece(s, uid)
        elif kind == "sleeve":
            if p.get("rerun"):
                remove_piece(s, uid)
            else:
                p["loc"] = "loose"
        elif kind in ("place", "personage", "figure"):
            if kind == "personage" and not p["known"]:
                from .attempts import reveal

                reveal(s, uid, by_alice=False)
            p.update(loc="offstage", known=True)
    s["board"].remove(door)
    del s["doors"][door]
    s["resolved"].append({"door": door, "reason": why})
    s["recovery_due"] = True
    emit(s, "departure", f"{_title(door)} leaves ({why}).", door=door, reason=why)
    if why in OUTCOME_KEY:
        emit(
            s,
            "door_ending",
            DOORS[door]["outcomes"][OUTCOME_KEY[why]],
            door=door,
            outcome=why,
        )


def end_visit(s, reason):
    """Close a visit once. Attempt-level concessions are already paid by the caller."""
    if reason not in ("clean", "muddled", "late", "slip", "decline"):
        raise ValueError("Unknown visit outcome.")
    v = s["visit"]
    if reason != "decline" and v is None:
        raise ValueError("This outcome requires an active visit.")
    if reason == "late":
        for name in v["visitors"]:
            s["aspects"][name]["flustered"] = True
        if s["chapter"]:
            s["scores"]["wonderland"] += 1
            for uid in v["kit"][:]:
                if uid in s["pieces"] and s["pieces"][uid]["kind"] == "companion":
                    remove_piece(s, uid)
    emit(
        s,
        "visit_end",
        f"The visit ends ({reason}).",
        reason=reason,
        door=v["door"] if v else None,
    )
    if not s["chapter"]:
        _opener_end(s, reason)
        return
    _step(s, "prize_giving", None)
    unused = v["objections"] if v else 3
    emit(
        s,
        "objections_expired",
        "Unused Objections expire at Prize-Giving.",
        unused=unused,
    )
    target = v["door"] if reason in ("clean", "muddled") else None
    s["visit"] = None
    _settlement(s, target, reason, v.get("conceded", []) if v else [])


def _settlement(s, target, reason, conceded):
    # Capture all awards/ages before removing anything. An unfinished target
    # at its final row concludes like any other due Door.
    settlement = {
        "sentences": [],
        "finished": target,
        "reason": reason,
        "conceded": list(conceded),
        "reward": None,
        "book": False,
        "age_rank": {d: age for age, d in enumerate(s["board"], start=1)},
    }
    s["settlement"] = settlement
    if target:
        entry = DOORS[target]
        if reason == "clean":
            award = entry["clean"] + (0 if _docket_0002(s) else len(s["doors"][target]["seals"]))
            s["scores"]["alice"] += award
            emit(
                s,
                "clean_award",
                f"Alice earns {award} for {_title(target)}.",
                seat="alice",
                door=target,
                points=award,
            )
            reward = entry.get("clean_place")
            if reward:
                settlement["reward"] = reward[0].upper() + reward[1:]
        settlement["book"] = bool(
            target not in TRIALS
            and entry.get("heart_from")
            and not s["trial"]
            and not s["trial_entered"]
        )
    due = [
        d
        for d in s["board"]
        if d != target and s["doors"][d]["row"] == len(DOORS[d]["rows"])
    ]
    settlement["sentences"] = [[d, s["doors"][d]["tokens"]] for d in due]
    rewards = {
        d: DOORS[d]["sentence_place_reward"]
        for d in due
        if DOORS[d].get("sentence_place_reward")
    }
    if rewards:
        settlement["sentence_rewards"] = rewards
    if reason == "muddled":
        if not conceded:
            raise ValueError(
                "A muddled finish requires at least one conceded capability."
            )
        _step(s, "prize_muddle", "alice")
        emit(
            s,
            "muddle_prompt",
            "Alice, name a requirement you let pass before Wonderland reads the ending.",
            door=target,
            conceded=list(conceded),
        )
        return
    if settlement["reward"]:
        if len(_local(s, "riverbank", "place")) >= 4:
            _step(s, "prize_place", "alice")
            return
        gain_place(s, settlement["reward"])
    _after_reward(s)


def gain_place(s, name, discard_uid=None):
    """Award one Alice Place. At capacity she may forgo it or replace one."""
    current = _local(s, "riverbank", "place")
    if discard_uid is not None:
        if len(current) < 4 or discard_uid not in current:
            raise ValueError(
                "Choose an existing Riverbank Place only when all four spaces are occupied."
            )
        remove_piece(s, discard_uid)
    elif len(current) >= 4:
        return None
    uid = spawn_piece(s, name, "place", "alice", "riverbank")
    emit(s, "place_reward", f"Alice gains {name}.", name=name, piece=uid)
    return uid


def _after_reward(s):
    _step(s, "prize_giving", None)
    # A full Riverbank choice precedes any hidden Personage being shown on departure.
    capture = s["settlement"]
    if capture["finished"]:
        _departure(s, capture["finished"], capture["reason"])
    for door, _tokens in capture["sentences"]:
        _departure(s, door, "sentence")
    _settle_sentence_rewards(s)


def _award_sentence_place(s, source, destination):
    name = s["settlement"]["sentence_rewards"].pop(source)
    uid = spawn_piece(s, name, "place", "wonderland", destination, permanent=True)
    where = "Offstage" if destination == "offstage" else f"at {_title(destination)}"
    emit(
        s,
        "sentence_place_reward",
        f"Wonderland places {name} {where}.",
        seat="wonderland",
        door=source,
        destination=destination,
        name=name,
        piece=uid,
    )


def _settle_sentence_rewards(s):
    # ST-01.3 places rewards after every departure, before any capped payments.
    capture = s["settlement"]
    rewards = capture.get("sentence_rewards")
    if rewards:
        if len(rewards) > 1 or any(has_room(s, d, "place") for d in s["board"]):
            _step(s, "prize_sentence_place", "wonderland")
            return
        _award_sentence_place(s, next(iter(rewards)), "offstage")
    if capture["book"]:
        _step(s, "prize_book", "wonderland")
    else:
        _pay_income(s)


def _book_trial(s, door):
    s["trial"] = door
    emit(s, "trial_booked", f"Wonderland books {_title(door)}.", door=door)


def _pay_income(s):
    _step(s, "prize_giving", None)
    cap = None if _docket_0002(s) else 4
    remaining = float("inf") if cap is None else cap
    ledger = []
    captured = s.pop("settlement")
    for door, offered in captured["sentences"]:
        paid = min(remaining, offered)
        remaining -= paid
        ledger.append(
            {
                "door": door,
                "type": "sentence",
                "age_rank": captured["age_rank"][door],
                "offered": offered,
                "paid": paid,
                "lost": offered - paid,
            }
        )
    for door in s["board"]:
        local = s["doors"][door]
        mark = DOORS[door]["notice_row"]
        if mark and local["notice"] and local["row"] >= ROWS.index(mark):
            paid = min(remaining, 1)
            remaining -= paid
            ledger.append(
                {
                    "door": door,
                    "type": "notice",
                    "age_rank": captured["age_rank"][door],
                    "offered": 1,
                    "paid": paid,
                    "deferred": 1 - paid,
                }
            )
    modifiers.settlement_panels(s)
    for entry in ledger:
        if entry["type"] == "notice" and entry["paid"]:
            local = s["doors"][entry["door"]]
            local["notice"] = False
            local["tokens"] -= 1
    total = sum(entry["paid"] for entry in ledger)
    s["scores"]["wonderland"] += total
    emit(
        s,
        "prize_income",
        f"Wonderland earns {total} from Sentences and Notices.",
        points=total,
        ledger=ledger,
    )
    if len(s["board"]) > _live(s):
        _step(s, "prize_shut", "wonderland")
    else:
        _check_victory(s)


def _check_victory(s):
    a, w = (s["scores"][seat] for seat in SEATS)
    if max(a, w) >= 10 or s["chapter"] >= 10:
        result = "draw" if a == w else "alice" if a > w else "wonderland"
        s["result"] = result
        _step(s, "ended", None)
        emit(s, "ending", ENDING[result], winner=result, scores=s["scores"].copy())
        if s["trial"] in s["board"]:
            emit(
                s,
                "trial_ending",
                DOORS[s["trial"]]["outcomes"]["Still live"],
                door=s["trial"],
            )
    else:
        _next_morning(s)


def choices(s, seat):
    if seat not in SEATS or s["actor"] not in (seat, "both"):
        return []
    phase = s["phase"]
    if phase == "opener_placement":
        return [
            choice("place/" + d, f"Place a Dripping Creature at {_title(d)}")
            for d in OPENERS
        ]
    if phase == "setup_figures":
        opts = [choice("done", "Finish free Figure placement")]
        for d in s["board"]:
            if has_room(s, d, "figure"):
                opts.extend(
                    choice(f"figure/{d}/{name}", f"{name} at {_title(d)}")
                    for name in FIGURES
                )
        return opts
    if phase == "setup_residue":
        return [
            choice("place/" + d, f"Place {HOME[DOORS[d]['quarter']][1]} at {_title(d)}")
            for d in s["board"]
            if has_room(s, d, "companion")
        ]
    if phase == "commit":
        return _commit_options(s)
    if phase == "hand_trim":
        return _trim_options(s, seat)
    if phase == "morning_refill":
        return [choice("admit/" + d, f"Admit {_title(d)}") for d in s["hall"][:2]]
    if phase in ("morning_book", "prize_book"):
        return [choice("book/" + d, f"Book {_title(d)}") for d in TRIALS]
    if phase in ("recovery_pieces", "recovery_notions"):
        return _recover_options(s, seat)
    if phase == "prize_muddle":
        return [
            choice("name/" + cap, f"I let {cap} pass.")
            for cap in s["settlement"]["conceded"]
        ]
    if phase == "prize_place":
        opts = [choice("forgo", "Forgo " + s["settlement"]["reward"])]
        opts.extend(
            choice("replace/" + uid, "Replace " + s["pieces"][uid]["name"], uid)
            for uid in _local(s, "riverbank", "place")
        )
        return opts
    if phase == "prize_sentence_place":
        destinations = [d for d in s["board"] if has_room(s, d, "place")] or [
            "offstage"
        ]
        return [
            choice(
                f"award/{source}/{dest}",
                f"Place {name} at {_title(dest)}"
                if dest != "offstage"
                else f"Put {name} Offstage",
                f"Sentence reward from {_title(source)}.",
            )
            for source, name in s["settlement"]["sentence_rewards"].items()
            for dest in destinations
        ]
    if phase == "prize_shut":
        excess = len(s["board"]) - _live(s)
        groups = combinations([d for d in s["board"] if d not in TRIALS], excess)
        return [
            choice("shut/" + ",".join(ds), "Shut " + "; ".join(map(_title, ds)))
            for ds in groups
        ]
    return []


def apply(s, seat, action_id):
    """Accept only the current seat's enumerated, legal lifecycle choices."""
    if not any(o["id"] == action_id for o in choices(s, seat)):
        raise ValueError("That lifecycle action is unavailable.")
    phase = s["phase"]
    if phase == "opener_placement":
        door = action_id[6:]
        spawn_piece(s, "Dripping Creature", "companion", "wonderland", door)
        emit(
            s,
            "opener_placement",
            f"Wonderland adds a Creature at {_title(door)}.",
            door=door,
        )
        s["opener_extra"] -= 1
        if not s["opener_extra"]:
            _refresh_aspects(s)
            _begin_commit(s)
    elif phase == "setup_figures":
        if action_id != "done":
            _, d, name = action_id.split("/", 2)
            spawn_piece(s, name, "figure", "wonderland", d)
            emit(
                s,
                "figure_placement",
                f"{name} starts at {_title(d)}.",
                door=d,
                name=name,
            )
            s["setup_left"] -= 1
        if action_id == "done" or not s["setup_left"]:
            _after_figures(s)
    elif phase == "setup_residue":
        d = action_id[6:]
        name = HOME[DOORS[d]["quarter"]][1]
        spawn_piece(s, name, "companion", "wonderland", d)
        emit(
            s,
            "residue",
            f"{name} joins {_title(d)} as the opening bonus.",
            door=d,
            name=name,
        )
        _first_morning(s)
    elif phase == "commit":
        _select_visit(s, action_id)
    elif phase == "hand_trim":
        _trim(s, seat, action_id)
    elif phase == "morning_refill":
        d = action_id[6:]
        emit(
            s,
            "hall_choice",
            f"Wonderland admits {_title(d)} from the Hall.",
            offered=s["hall"][:2],
            chosen=d,
        )
        s["hall"].remove(d)
        _put_door(s, d, 1)
        s["crossings"][d] = 1
        _refill(s)
    elif phase in ("morning_book", "prize_book"):
        _book_trial(s, action_id[5:])
        if phase == "morning_book":
            _admit_and_refill(s)
        else:
            _pay_income(s)
    elif phase in ("recovery_pieces", "recovery_notions"):
        _recover(s, seat, action_id)
    elif phase == "prize_muddle":
        cap = action_id[5:]
        door = s["settlement"]["finished"]
        emit(
            s,
            "concession_named",
            f"Alice let {cap} pass at {_title(door)}.",
            door=door,
            capability=cap,
        )
        _after_reward(s)
    elif phase == "prize_place":
        if action_id != "forgo":
            gain_place(s, s["settlement"]["reward"], action_id[8:])
        _after_reward(s)
    elif phase == "prize_sentence_place":
        _, source, dest = action_id.split("/")
        _award_sentence_place(s, source, dest)
        _settle_sentence_rewards(s)
    elif phase == "prize_shut":
        for d in action_id[5:].split(","):
            _departure(s, d, "shut")
        _check_victory(s)
