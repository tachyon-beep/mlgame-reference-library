"""Walk the committed referee history, checking each transition before yielding it."""

from . import engine


def positions(seed, commands, referee=engine, open_placement=False, live_doors=5, docket_rules="0001"):
    if type(seed) is not int:
        raise ValueError("Invalid match seed")
    if type(open_placement) is not bool:
        raise ValueError("Invalid open placement option")
    if live_doors not in (3, 4, 5):
        raise ValueError("Invalid live Door count")
    if docket_rules not in ("0001", "0002"):
        raise ValueError("Invalid Docket rules option")
    extra = {} if live_doors == 5 else {"live": live_doors}
    if docket_rules == "0002":
        extra["rules"] = "0002"
    state = referee.lifecycle.new_game(seed, open_placement, **extra)
    yield 1, state, state.pop("_events", [])
    for revision, command in enumerate(commands, 2):
        if (
            type(command["expected_revision"]) is not int
            or type(command["revision"]) is not int
            or command["expected_revision"] != revision - 1
            or command["revision"] != revision
        ):
            raise ValueError(f"Missing decision before revision {revision}")
        if (
            type(command["chapter"]) is not int
            or command["chapter"] != state["chapter"]
            or command["phase"] != state["phase"]
        ):
            raise ValueError(f"Decision context differs at revision {revision}")
        effects = referee.advance(state, command["role"], command["action"])
        if engine.digest(state) != command["state_hash"]:
            raise ValueError(f"State mismatch at revision {revision}")
        yield revision, state, effects
