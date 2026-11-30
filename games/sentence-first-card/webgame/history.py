"""Walk the committed referee history, checking each transition before yielding it."""

from . import engine, lifecycle


def positions(seed, commands):
    if type(seed) is not int:
        raise ValueError("Invalid match seed")
    state = lifecycle.new_game(seed)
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
        effects = engine.advance(state, command["role"], command["action"])
        if engine.digest(state) != command["state_hash"]:
            raise ValueError(f"State mismatch at revision {revision}")
        yield revision, state, effects
