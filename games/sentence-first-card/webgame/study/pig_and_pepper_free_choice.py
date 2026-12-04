"""Replay a fixed series of early-Hall deals with free Door choice on both D10 endings."""

import copy
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import count, islice
from unittest.mock import patch

from webgame import catalog, engine, lifecycle
from webgame.study import synthetic_alice, synthetic_wonderland

DOOR = "D10"
SEATS = {"alice": synthetic_alice, "wonderland": synthetic_wonderland}


def early_hall_seeds():
    for seed in count(25):
        preview = lifecycle.new_game(seed)
        lifecycle._main_setup(preview)
        if DOOR in preview["hall"][:2]:
            yield seed


def choose(state):
    for seat, policy in SEATS.items():
        options = [o for o in engine.options(state, seat) if o["id"] != "wake_up"]
        if options:
            return seat, policy.choose(engine.project(state, seat), options), options
    raise ValueError(f"No player can act in {state['phase']}")


def play(state, pattern, *, one_night=False, stop_at_late=False):
    """Play to game end, to visit end from a checkpoint, or to the first tight offer."""
    offers = []
    visits = []
    first_late = None
    with patch.dict(catalog.DOORS[DOOR], tight_pattern=list(pattern)):
        for _ in range(1600):
            seat, action, options = choose(state)
            if state["phase"] == "setup_figures" and not stop_at_late:
                assert DOOR in state["hall"][:2]
            if state["phase"] == "commit" and (action.startswith("door/") or action == "decline"):
                if any(o["id"] == "door/" + DOOR for o in options):
                    row = state["doors"][DOOR]["row"]
                    offers.append(dict(chapter=state["chapter"], row=row, choice=action))
                    if row >= 3 and first_late is None and not one_night:
                        if stop_at_late:
                            return None, state
                        first_late = copy.deepcopy(state)
            if action == "commit" and state["drafts"]["alice"]["door"] == DOOR:
                draft = state["drafts"]["alice"]
                current = dict(
                    chapter=state["chapter"],
                    row=state["doors"][DOOR]["row"],
                    party=draft["visitors"][:],
                    kit=[state["pieces"][uid]["name"] for uid in draft["kit"]],
                    attempts=[],
                )
                visits.append(current)
            visiting = (state.get("visit") or {}).get("door") == DOOR
            if visiting and state["phase"] == "visit_action" and action.startswith("try:"):
                reserve = {m: state["aspects"][m].copy() for m in state["visit"]["visitors"]}
            events = engine.advance(state, seat, action)
            for event in events:
                kind, data = event["kind"], event["data"]
                if visiting:
                    if kind == "declared":
                        assert not data["soft"]  # These seats choose stage Tries.
                        attempt = dict(
                            stage=data["stage"] + 1, beat=data["minute"], row=data["row"],
                            route=data["route"], lead=data["lead"], before=reserve,
                        )
                        current["attempts"].append(attempt)
                    elif kind == "payment":
                        fields = ("lead", "second", "foot_down", "paid", "satisfied")
                        attempt["payment"] = {k: data[k] for k in fields}
                    elif kind == "retort":
                        attempt["retort"] = data["name"]
                    elif kind == "checked":
                        fields = ("requirements", "supplied", "gaps", "ignored")
                        attempt["check"] = {k: data[k] for k in fields}
                    elif kind == "objection":
                        attempt["objection"] = data["name"]
                    elif kind == "visit_end":
                        current["outcome"] = data["reason"]
                if kind == "visit_end" and one_night:
                    return {"offers": offers, "visits": visits}, None
            if state["result"]:
                return dict(offers=offers, visits=visits, end_sha256=engine.digest(state)), first_late
    raise ValueError("Game exceeded the replay limit")


def matched_night(checkpoint):
    late = {"start_sha256": engine.digest(checkpoint)}
    for label, pattern in (("printed", "AAA"), ("changed", "AAB")):
        late[label], _ = play(copy.deepcopy(checkpoint), pattern, one_night=True)
    return late


def paired_deal(seed):
    printed, checkpoint = play(lifecycle.new_game(seed), "AAA")
    changed, _ = play(lifecycle.new_game(seed), "AAB")
    result = dict(seed=seed, printed=printed, changed=changed)
    if checkpoint is not None:
        late = matched_night(checkpoint)
        assert late["printed"]["offers"][0] in printed["offers"]
        for visit in late["printed"]["visits"]:
            assert visit in printed["visits"]
        result["same_position"] = late
    return result


def late_offer(seed):
    preview = lifecycle.new_game(seed)
    lifecycle._main_setup(preview)
    if DOOR not in preview["hall"]:
        return None
    _, state = play(lifecycle.new_game(seed), "AAA", stop_at_late=True)
    if state is not None:
        return {"seed": seed, **matched_night(state)}
    return None


if __name__ == "__main__":
    if catalog.EDITION != catalog.HEARTS:
        raise SystemExit(f"Set SENTENCE_FIRST_EDITION={catalog.HEARTS}")
    assert catalog.DOORS[DOOR]["tight_pattern"] == list("AAA")
    with ProcessPoolExecutor(max_workers=4) as workers:
        seeds = list(islice(early_hall_seeds(), 32))
        results = list(workers.map(paired_deal, seeds))
        extra = []
        first = seeds[-1] + 1
        while len(extra) < 8:
            batch = workers.map(late_offer, range(first, first + 16))
            extra.extend(deal for deal in batch if deal is not None)
            first += 16
    record = dict(edition=catalog.EDITION, stock_sha256=catalog.CONTENT_HASH,
                  deals=results, late_offers=extra[:8])
    print(json.dumps(record, indent=2, ensure_ascii=False))
