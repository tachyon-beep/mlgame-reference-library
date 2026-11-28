"""Exercise an isolated live server over loopback and record one JSON line per battle."""
import argparse
import json
import subprocess
import sys
import time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from demo import LINEUPS


def fetch(base, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def play(base, index, first_seed, recent, opponents):
    opponent = opponents[index % len(opponents)]
    side = (index // len(opponents)) % 2
    seed = first_seed + index
    start = fetch(base, "/api/matches", {"opponent": opponent, "reference_side": side, "seed": seed})
    path = "/api/matches/" + start["id"]
    recent.append(path)
    if len(recent) == 33:
        try:
            fetch(base, recent[0])
        except HTTPError as error:
            if error.code != 404:
                raise
        else:
            raise ValueError("The oldest of 33 matches was still cached")
    state = start["state"]
    cursor = 0
    while not state["done"]:
        frame = fetch(base, path + "/step", {"after": cursor})
        require(frame["sequence"] == cursor + 1, "Unexpected cursor")
        state = frame["state"]
        if cursor == 3:
            retried = fetch(base, path + "/step", {"after": cursor})
            require(frame == retried, "Retry changed the event")
            resumed = fetch(base, path)
            last = resumed["decisions"][-1]
            require(len(resumed["decisions"]) == cursor + 1 and last["event"] == frame["event"]
                    and {**resumed["initial"], **last["state"]} == state, "Restore changed the match")
        cursor += 1
    inspected = index % 8 == 0
    if inspected:
        saved = fetch(base, path + "/replay")
        opened = fetch(base, "/api/replays/inspect", saved)
        require(opened["complete"] and len(opened["decisions"]) == cursor and
                {**opened["initial"], **opened["decisions"][-1]["state"]} == state,
                "Reopened replay disagreed with live match")
    return dict(seed=seed, opponent=opponent, reference_side=side, decisions=cursor,
                reason=state["reason"], winner=state["winner"], inspected=inspected)


def resident_kib(pid):
    status = Path(f"/proc/{pid}/status")
    if status.exists():
        for line in status.read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--until", required=True, help="ISO 8601 end time including UTC offset")
    parser.add_argument("--interval", type=float, default=60, help="seconds between match starts")
    parser.add_argument("--rules-version", type=int, default=5)
    parser.add_argument("--lineup", choices=LINEUPS, default="tiers")
    parser.add_argument("--first-seed", type=int, default=271000000)
    args = parser.parse_args()
    end = datetime.fromisoformat(args.until)
    if end.utcoffset() is None or end.timestamp() <= time.time() or args.interval <= 0:
        parser.error("Choose a future end time with timezone and a positive interval")
    recent = deque(maxlen=33)
    with args.output.open("x", buffering=1) as log, subprocess.Popen(
            [sys.executable, "-u", str(ROOT / "demo.py"), "--port", "0",
             "--rules-version", str(args.rules_version), "--lineup", args.lineup],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as server:
        try:
            line = server.stdout.readline().strip()
            if not line.startswith("Open http://127.0.0.1:"):
                raise RuntimeError("Isolated server did not start")
            base = line.split()[1]
            opponents = [entry["id"] for entry in fetch(base, "/api/policies")["opponents"]]
            require(opponents, "The selected lineup has no opponents")
            index = 0
            while time.time() < end.timestamp():
                started = time.monotonic()
                battle = play(base, index, args.first_seed, recent, opponents)
                battle.update(utc=datetime.now(timezone.utc).isoformat(), server_rss_kib=resident_kib(server.pid),
                              seconds=round(time.monotonic()-started, 4), rules_version=args.rules_version)
                print(json.dumps(battle), file=log)
                index += 1
                remaining = min(end.timestamp()-time.time(), args.interval-(time.monotonic()-started))
                if remaining > 0:
                    time.sleep(remaining)
        finally:
            server.terminate()
    print(f"Completed {index} battles. Results in {args.output}")


if __name__ == "__main__":
    main()
