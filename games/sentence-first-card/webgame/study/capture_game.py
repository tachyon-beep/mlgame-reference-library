"""Photograph selected revisions of a verified analysis export in the real two-seat client."""

import argparse
import base64
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from zipfile import ZipFile

from tests.browser_smoke import launch
from webgame import referees, replay, store
from webgame.server import TableServer


def capture(archive, dest, frames, chromium, no_sandbox):
    replay.verify(archive)
    with ZipFile(archive) as zipfile:
        trace = json.loads(zipfile.read("replay.json"))
        manifest = json.loads(zipfile.read("manifest.json"))
    if not frames:
        # The first main-game Door choice and the final score cover games with no D23 offer.
        first = next(
            (
                c
                for c in trace["commands"]
                if c["phase"] == "commit"
                and c["chapter"]
                and (c["action"].startswith("door/") or c["action"] == "decline")
            ),
            None,
        )
        frames = [(manifest["revision"], "alice", "decision")]
        if first:
            frames.insert(0, (first["expected_revision"], first["role"], "decision"))
    for rev, seat, panel in frames:
        if not (
            1 <= rev <= manifest["revision"]
            and seat in ("alice", "wonderland")
            and panel in ("decision", "record", "board", "hand")
        ):
            raise ValueError(f"Invalid frame: {(rev, seat, panel)}")
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as scratch:
        tmp = Path(scratch)
        database = tmp / "replay.db"
        with (
            TableServer(("127.0.0.1", 0), database) as server,
            closing(store.connect(database)) as db,
        ):
            origin = f"http://127.0.0.1:{server.server_port}"
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                with launch(chromium, tmp / "browser", no_sandbox) as browser:
                    seats, tabs = {}, {}
                    for seat in ("alice", "wonderland"):
                        password = secrets.token_urlsafe(24)
                        token = store.authenticate(
                            db, "replay-" + seat, password, register=True
                        )
                        seats[seat] = store.user(db, token)["id"]
                        tabs[seat] = browser.page(origin, tmp)
                        tabs[seat].call(
                            "Emulation.setDeviceMetricsOverride",
                            dict(
                                width=1440,
                                height=1000,
                                deviceScaleFactor=1,
                                mobile=False,
                            ),
                        )
                        tabs[seat].credentials("replay-" + seat, password, False)
                    opened = manifest.get("open_placement", False)
                    with (
                        patch.object(
                            store.secrets, "randbits", return_value=trace["seed"]
                        ),
                        patch.object(
                            referees, "DEFAULT", referees.for_build(manifest["engine"])
                        ),
                    ):
                        match = store.create(db, seats["alice"], "alice", True, opened)
                    mid = match["id"]
                    store.join(db, seats["wonderland"], match["invite"], True, opened)
                    for tab in tabs.values():
                        tab.js("loadMe()")
                        tab.saved_table(mid)
                    records = []
                    for rev in range(1, max(r for r, _, _ in frames) + 1):
                        if rev > 1:
                            cmd = trace["commands"][rev - 2]
                            store.submit(
                                db,
                                seats[cmd["role"]],
                                mid,
                                f"capture-{rev}",
                                rev - 1,
                                cmd["action"],
                                cmd["role"],
                            )
                            state = json.loads(
                                store.member(db, seats["alice"], mid)["snapshot"]
                            )
                            if (
                                referees.for_build(manifest["engine"]).digest(state)
                                != cmd["state_hash"]
                            ):
                                raise ValueError(
                                    f"Recreated state differs at revision {rev}"
                                )
                        for r, seat, panel in frames:
                            if r != rev:
                                continue
                            tab = tabs[seat]
                            tab.js("refresh(true)")
                            tab.wait(
                                f"table.game?.revision==={rev} && table.game.seat==='{seat}'"
                            )
                            if panel in ("record", "hand"):
                                tab.js(
                                    f"switchTab('{panel}'); byId('notebook-page').scrollIntoView({{block:'start'}})"
                                )
                            else:
                                tab.js(
                                    f"byId('{panel}').scrollIntoView({{block:'start'}})"
                                )
                            tab.js(
                                "document.fonts.ready.then(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))"
                            )
                            info = tab.js(
                                "({phase:table.game.state.phase, chapter:table.game.state.chapter, scores:table.game.state.scores})"
                            )
                            name = f"r{rev:03d}-{seat}-{panel}.png"
                            pixels = base64.b64decode(
                                tab.call(
                                    "Page.captureScreenshot",
                                    {"format": "png", "fromSurface": True},
                                )["data"]
                            )
                            (dest / name).write_bytes(pixels)
                            records.append(
                                dict(
                                    file=name,
                                    revision=rev,
                                    seat=seat,
                                    panel=panel,
                                    sha256=sha256(pixels).hexdigest(),
                                    **info,
                                )
                            )
            finally:
                server.shutdown()
                thread.join()
    receipt = {
        k: manifest[k]
        for k in (
            "match",
            "alice",
            "docket",
            "engine",
            "stock_sha256",
            "winner",
            "scores",
        )
    }
    receipt.update(
        seed=trace["seed"],
        archive_sha256=sha256(archive.read_bytes()).hexdigest(),
        source="Reconstructed from the verified analysis export in two isolated browser seats.",
        frames=records,
    )
    (dest / "screenshots.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{archive.name}: {len(records)} verified browser frames")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--frame", action="append", default=[], metavar="REV:SEAT:PANEL"
    )
    parser.add_argument("--chromium", required=True)
    parser.add_argument("--no-sandbox", action="store_true")
    args = parser.parse_args()
    frames = [
        (int(rev), seat, panel)
        for rev, seat, panel in (f.split(":") for f in args.frame)
    ]
    capture(args.archive, args.output, frames, args.chromium, args.no_sandbox)
