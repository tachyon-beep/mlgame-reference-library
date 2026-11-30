"""An isolated, one-decision D23 payment probe for the two model readers."""

import argparse
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from webgame import engine
from webgame.catalog import CONTROL, D23_RUNG1, EDITION
from .d23_pilot import PROMPT_ID, packet
from .d23_positions import declare, move, setup
from .pilot_players import CodexSeats, SOL, TERRA


def position():
    s = setup("absent")
    declare(s)
    effects = move(s, "pass_retort")
    # This is a composed decision point; prior Chapters were never played.
    # All rules, stock and public situation are supplied by the standard seat packet.
    choices = engine.options(s, "alice")
    public = [
        dict(seq=n, chapter=s["chapter"], kind=e["kind"], text=e["text"], data=e["data"])
        for n, e in enumerate(effects, 1) if e["visibility"] in ("alice", "public")
    ]
    view = dict(seat="alice", revision=1, state=engine.project(s, "alice"), choices=choices, events=public)
    return s, packet(view, 0, True)


def score(action):
    s, request = position()
    if action not in {c["id"] for c in request["choices"]}:
        raise ValueError("Unissued action")
    before = {n: a["composure"] for n, a in s["aspects"].items()}
    events = move(s, action)
    spent = {n: before[n] - s["aspects"][n]["composure"] for n in before}
    return dict(spent={n: v for n, v in spent.items() if v}, events=events)


def verify(path):
    record = json.loads(gzip.decompress(path.read_bytes()))
    s, expected = position()
    if record["edition"] != EDITION or record["prompt_sha256"] != PROMPT_ID or record["position"] != expected:
        raise ValueError("Wrong stock, prompt or seat projection")
    action = json.loads(record["returned"])["action"]
    after = score(action)
    if record["result"] != after:
        raise ValueError("Issued payment did not reproduce")
    checked = next((e["data"]["gaps"] for e in after["events"] if e["kind"] == "checked"), None)
    return dict(model=record["model"], edition=EDITION, action=action, spent=after["spent"], gaps=checked)


def run(model, output):
    if EDITION not in (CONTROL, D23_RUNG1):
        raise ValueError("Select the registered control or D23 candidate")
    if output.exists():
        raise FileExistsError(output)
    _, request = position()
    with TemporaryDirectory() as cwd:
        seats = CodexSeats(cwd)
        try:
            thread = seats.seat(model)
            answer, metrics = seats.choose(thread, request)
        finally:
            seats.close()
    action = json.loads(answer)["action"]
    record = dict(model=model, edition=EDITION, prompt_sha256=PROMPT_ID, effort="low",
                  position=request, returned=answer, result=score(action), **metrics)
    with output.open("xb") as f:
        f.write(gzip.compress(json.dumps(record, ensure_ascii=False).encode(), mtime=0))
    return verify(output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--model", choices=[SOL, TERRA], help="Use one fresh context to play the position")
    args = p.parse_args()
    print(json.dumps(run(args.model, args.file) if args.model else verify(args.file), ensure_ascii=False))
