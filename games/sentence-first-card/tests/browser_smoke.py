"""Play one match in isolated Chromium seats against a running test instance.

Example: python tests/browser_smoke.py --origin http://127.0.0.1:8765 --chromium chromium
Requires Python and a Chromium executable on a POSIX host. The test creates two
random accounts on the specified server. Use a disposable test database.
"""

import argparse
import contextlib
import csv
import io
import json
import os
from pathlib import Path
import secrets
import select
import shutil
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile, is_zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from webgame import referees, replay  # noqa: E402


class Browser:
    """Use Chromium's local debugging pipes. Cookies are isolated by context."""

    def __init__(self, process, commands, replies):
        self.process = process
        self.commands = commands
        self.replies = replies
        self.buffer = bytearray()
        self.sequence = 0
        self.errors = []

    def call(self, method, params=None, session=None):
        self.sequence += 1
        command = {"id": self.sequence, "method": method, "params": params or {}}
        if session:
            command["sessionId"] = session
        self.commands.write(json.dumps(command).encode() + b"\0")
        self.commands.flush()
        deadline = time.monotonic() + 20
        while True:
            while b"\0" not in self.buffer:
                timeout = max(0, deadline - time.monotonic())
                if not timeout or not select.select([self.replies], [], [], timeout)[0]:
                    raise TimeoutError(f"Chromium did not answer {method}")
                data = os.read(self.replies, 65536)
                if not data:
                    raise RuntimeError(f"Chromium exited during {method}")
                self.buffer.extend(data)
            message, _, self.buffer = self.buffer.partition(b"\0")
            reply = json.loads(message)
            if reply.get("method") == "Runtime.exceptionThrown":
                self.errors.append(reply["params"]["exceptionDetails"].get("text"))
            if reply.get("id") == command["id"]:
                if "error" in reply:
                    raise RuntimeError(f"{method}: {reply['error']}")
                return reply["result"]

    def page(self, origin, downloads, context=None, interrupt_startup=False):
        if context is None:
            context = self.call(
                "Target.createBrowserContext", {"disposeOnDetach": True}
            )["browserContextId"]
        self.call(
            "Browser.setDownloadBehavior",
            {
                "behavior": "allow",
                "browserContextId": context,
                "downloadPath": str(downloads),
            },
        )
        target = self.call(
            "Target.createTarget", {"browserContextId": context, "url": "about:blank"}
        )
        session = self.call(
            "Target.attachToTarget", {"targetId": target["targetId"], "flatten": True}
        )["sessionId"]
        tab = Tab(self, session, downloads)
        tab.context = context
        tab.target = target["targetId"]
        tab.call("Runtime.enable")
        tab.call("Page.enable")
        if interrupt_startup:
            init = tab.call(
                "Page.addScriptToEvaluateOnNewDocument",
                {
                    "source": """
                const originalFetch=window.fetch;
                window.fetch=async (url,...options)=>{
                  if (url==='/api/catalog') {
                    window.fetch=originalFetch;
                    throw new TypeError('Test interrupted the first catalog request');
                  }
                  return originalFetch(url,...options);
                };
            """
                },
            )
        tab.call("Page.navigate", {"url": origin})
        if interrupt_startup:
            tab.wait("document.querySelector('#message button')")
            tab.call(
                "Page.removeScriptToEvaluateOnNewDocument",
                {"identifier": init["identifier"]},
            )
            tab.js("byId('message').querySelector('button').click()")
        tab.wait(
            "document.readyState==='complete' && typeof table!=='undefined' && table.ready && byId('cover-art').naturalWidth>0"
        )
        return tab


@contextlib.contextmanager
def launch(executable, profile, no_sandbox):
    to_child, commands = os.pipe()
    replies, from_child = os.pipe()

    def prepare_pipes():
        os.dup2(to_child, 3)
        os.dup2(from_child, 4)
        os.set_inheritable(3, True)
        os.set_inheritable(4, True)

    args = [
        executable,
        "--headless",
        "--disable-gpu",
        "--remote-debugging-pipe",
        "--disable-background-timer-throttling",
        "--disable-renderer-backgrounding",
        "--user-data-dir=" + str(profile),
    ]
    if no_sandbox:
        args.append("--no-sandbox")
    with contextlib.ExitStack() as stack:
        output = stack.enter_context(os.fdopen(commands, "wb"))
        stack.callback(os.close, replies)
        try:
            process = subprocess.Popen(
                args,
                preexec_fn=prepare_pipes,
                close_fds=False,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
            )
        finally:
            os.close(to_child)
            os.close(from_child)
        try:
            yield Browser(process, output, replies)
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


class Tab:
    def __init__(self, browser, session, downloads):
        self.browser = browser
        self.session = session
        self.downloads = downloads

    def call(self, method, params=None):
        return self.browser.call(method, params, self.session)

    def js(self, expression):
        result = self.call(
            "Runtime.evaluate",
            {"expression": expression, "returnByValue": True, "awaitPromise": True},
        )
        if "exceptionDetails" in result:
            raise AssertionError(result["exceptionDetails"]["text"])
        return result["result"].get("value")

    def wait(self, condition):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if self.js(f"Boolean({condition})"):
                return
            time.sleep(0.06)
        raise TimeoutError(
            f"UI did not reach {condition}. "
            + str(self.js("byId('message')?.textContent"))
        )

    def credentials(self, username, password, register):
        self.js(
            "byId("
            + json.dumps("show-register" if register else "show-login")
            + ").click();"
            + "byId('username').value="
            + json.dumps(username)
            + ";"
            + "byId('password').value="
            + json.dumps(password)
            + ";byId('auth-submit').click()"
        )
        self.wait("!byId('room-forms').hidden")

    def saved_table(self, match_id):
        selector = (
            "Array.from(byId('saved-seats').querySelectorAll('button')).find("
            + "b=>b.textContent.includes("
            + json.dumps(match_id)
            + "))"
        )
        self.wait("!byId('lobby').hidden && " + selector)
        self.js(selector + ".click()")

    def reload_at(self, revision):
        self.call("Page.reload")
        self.wait(f"typeof table!=='undefined' && table.game?.revision==={revision}")

    def click_choice(self, option):
        find = (
            "Array.from(byId('decision').querySelectorAll('button[data-focus]')).find("
            + "b=>b.dataset.focus==="
            + json.dumps("choice-" + option)
            + ")"
        )
        if self.js(f"Boolean({find})"):
            self.js(find + ".click()")
        elif self.js("Boolean(byId('pay-part-0'))") and option.startswith("pay:"):
            self.js("""
                for (let i=0; i<4; i++) {
                  const field=byId('pay-part-'+i);
                  if (field && !field.value) {
                    field.value=field.options[1].value;
                    field.dispatchEvent(new Event('change'));
                  }
                }
                byId('decision').querySelector('button[type=submit]').click()
            """)
        else:
            raise AssertionError(f"Legal decision {option} has no visible control")

    def choose(self, option, revision):
        self.click_choice(option)
        self.wait(
            f"table.game.revision>{revision} || (!table.busy && byId('message').textContent)"
        )
        if self.js("table.game.revision") <= revision:
            raise AssertionError(self.js("byId('message').textContent"))

    def lose_next_receipt(self, endpoint):
        self.js(
            """(() => {
              const original=window.fetch;
              window.fetch=async (url,options) => {
                const response=await original(url,options);
                if (url.endsWith(%s) && options.method==='POST' && response.ok) {
                  window.fetch=original;
                  throw new TypeError('Test dropped the response after server acceptance');
                }
                return response;
              };
            })()"""
            % json.dumps("/" + endpoint)
        )

    def concurrent_move(self, option, revision):
        """A second signed-in tab wins the race while this tab's POST is still in flight."""
        other = self.browser.page(
            self.js("location.href"), self.downloads, self.context
        )
        try:
            other.wait(f"table.game?.revision==={revision}")
            self.js("""(() => {
                const original=window.fetch;
                window.fetch=async (url,options) => {
                  if (url.endsWith('/commands')) {
                    window.fetch=original;
                    await new Promise(resolve=>{window.releaseMove=resolve;});
                  }
                  return original(url,options);
                };
            })()""")
            self.click_choice(option)
            self.wait("typeof window.releaseMove==='function'")
            other.choose(option, revision)
            self.js("window.releaseMove()")
            self.wait(
                f"!table.busy && !table.pending && table.game.revision==={revision + 1} && byId('message').textContent.includes('moved on')"
            )
        finally:
            self.browser.call("Target.closeTarget", {"targetId": other.target})

    def download(self, scope):
        self.js(
            "byId('notebook-page').querySelector("
            + json.dumps(f'a[download][href$="scope={scope}"]')
            + ").click()"
        )
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            for path in self.downloads.glob(f"*-{scope}.zip"):
                if is_zipfile(path):
                    return path
            time.sleep(0.08)
        raise TimeoutError(f"No completed {scope} archive")


def action_for(game, options):
    """Play both seats without Wake Up Early, and guarantee a joint hand trim in Chapter 1."""
    phase, chapter = game["phase"], game["chapter"]
    ids = [opt["id"] for opt in options]
    if phase == "setup_figures":
        return "done"
    if phase == "commit":
        if chapter > 1:
            return "decline"
        if "commit" in ids:
            return "commit"
        door = next((i for i in ids if i.startswith("door/")), None)
        return door or next(
            opt["id"] for opt in options if opt["label"].startswith("Bring")
        )
    if phase == "wandering":
        by_label = {option["label"]: option["id"] for option in options}
        if chapter == 1 and game["my_hand_size"] < 8 and "Draw one card" in by_label:
            return by_label["Draw one card"]
        return by_label["Pass"]
    if phase == "visit_action":
        return next((i for i in ids if i.startswith("try:")), ids[0])
    if phase == "visit_gaps":
        return "concede"
    if phase == "hand_trim":
        return (
            "submit"
            if "submit" in ids
            else next(
                opt["id"] for opt in options if opt["label"].startswith("Discard ")
            )
        )
    if phase in ("visit_objection", "visit_retort"):
        return next((i for i in ids if "pass" in i), ids[0])
    return ids[0]


def check_recording_consent(tab, form):
    selector = "#" + form + " .consent input"
    root = tab.call("DOM.getDocument")["root"]["nodeId"]
    node = tab.call("DOM.querySelector", {"nodeId": root, "selector": selector})
    [checkbox] = tab.call(
        "Accessibility.getPartialAXTree",
        {"nodeId": node["nodeId"], "fetchRelatives": False},
    )["nodes"]
    assert checkbox["role"]["value"] == "checkbox"
    assert checkbox["name"]["value"] == "I agree to record this game."
    assert (
        "hidden cards, decisions and optional notes" in checkbox["description"]["value"]
    )
    assert tab.js(
        "(() => { const box=document.querySelector(" + json.dumps(selector) + ");"
        "return box.validity.valueMissing && !!(byId('study-note').compareDocumentPosition(box)"
        " & Node.DOCUMENT_POSITION_FOLLOWING); })()"
    )


def check_door_inspection(tab, revision):
    # The fifth option was outside the narrow viewport in the original study.
    tab.call("Page.bringToFront")
    tab.call(
        "Emulation.setDeviceMetricsOverride",
        {
            "width": 320,
            "height": 730,
            "deviceScaleFactor": 1,
            "mobile": False,
        },
    )
    inspect = "byId('decision').querySelectorAll('.inspect-door')[4]"
    target = tab.js(inspect + ".dataset.focus")
    tab.js(inspect + ".focus()")

    def key(name, code):
        for kind in ("keyDown", "keyUp"):
            event = {
                "type": kind,
                "key": name,
                "code": name,
                "windowsVirtualKeyCode": code,
            }
            if name == "Enter" and kind == "keyDown":
                event["text"] = "\r"
            tab.call("Input.dispatchKeyEvent", event)

    for escape in (True, False):
        key("Enter", 13)
        tab.wait("byId('door-inspector')?.open")
        assert tab.js("document.activeElement.id==='inspected-door-title'")
        assert tab.js(
            "byId('door-inspector').querySelector('h4').textContent.startsWith('Current row ')"
        )
        assert tab.js(
            inspect
            + ".getAttribute('aria-label')==='Inspect '+byId('inspected-door-title').textContent"
        )
        assert tab.js(
            "byId('door-inspector').scrollWidth <= byId('door-inspector').clientWidth"
        )
        ax = tab.call("Accessibility.getFullAXTree")["nodes"]
        roles = {n.get("role", {}).get("value") for n in ax if not n["ignored"]}
        assert {"dialog", "table", "columnheader", "rowheader", "cell"} <= roles
        if escape:
            key("Escape", 27)
        else:
            tab.js("byId('door-inspector').querySelector('button').focus()")
            key("Enter", 13)
        tab.wait("!byId('door-inspector')")
        assert tab.js("document.activeElement.dataset.focus") == target
    assert tab.js("table.game.revision") == revision
    assert tab.js("request(gamePath(table.game.id)).then(g => g.revision)") == revision
    tab.call("Emulation.clearDeviceMetricsOverride")


def check_route_cues(tab):
    for door, pattern in (("D06", "AAA"), ("D13", "ABB"), ("D23", "BAA")):
        rows = tab.js(
            """((id) => {
            const d=table.catalog.doors[id], row=romans.indexOf(d.tight_from)+1;
            const grid=routeGrid(d,{row, seals:{0:d.tight_pattern[0]}});
            return [...grid.querySelectorAll('table')].map(t => ({
              tight:t.classList.contains('tight-row'),
              pattern:[...t.querySelectorAll('td.printed-route')].map(c=>t.rows[0].cells[c.cellIndex].textContent.at(-1)).join(''),
              active:t.getAttribute('aria-label').includes('Current row'),
              seals:[...t.querySelectorAll('.live-seal')].map(e=>[e.parentElement.classList.contains('printed-route'),e.textContent])
            }));
        })("""
            + json.dumps(door)
            + ")"
        )
        assert rows and all(row["pattern"] == pattern for row in rows)
        [active] = [row for row in rows if row["active"]]
        assert active["tight"] and sorted(active["seals"]) == [
            [False, "Open under live seal"],
            [True, "Closed by live seal"],
        ]
        assert any(not row["tight"] for row in rows)
        assert all(not row["seals"] for row in rows if not row["active"])


def check_peeves_and_receipt(tab):
    from tests.test_attempts import NERVE, fixture
    from webgame import attempts, engine
    from webgame.common import spawn_piece

    state = fixture("D04", stage=2)
    uid = spawn_piece(state, "The Mouse", "personage", "wonderland", "D04", known=False, temper=2)
    route = attempts._id("try", "A", NERVE)
    payment = attempts._id("pay", "Nerve", "", "", "", "", "")

    def warnings(seat, option):
        view = engine.project(state, seat)
        return tab.js(f"peeveWarnings({json.dumps(view)}, {{id:{json.dumps(option)}}})")

    for seat in ("wonderland", "alice"):
        assert warnings(seat, route) == []
        assert warnings(seat, payment) == []
        state["pieces"][uid]["known"] = True
        assert "if Alice speaks up" in warnings(seat, route)[0]
        assert "tantrum" in warnings(seat, payment)[0]
        assert warnings(seat, attempts._id("pay", "", "", "", "retort", "Nerve", "")) == []
        state["pieces"][uid]["peeve"] = True
        assert warnings(seat, payment) == []
        state["pieces"][uid].update(known=False, peeve=False)
    state["pieces"][uid]["known"] = True
    events = []
    for revision, action in enumerate((route, "pass_objection", "pass_retort", payment), 1):
        for ev in engine.advance(state, state["actor"], action):
            events.append(dict(ev, seq=len(events)+1, revision=revision))
    game = dict(revision=revision, events=events, state=engine.project(state, "alice"))
    receipt = tab.js(f"tryReceipt({json.dumps(game)},true).textContent")
    assert tab.js(f"tryReceipt({json.dumps(game)},true).querySelector('li ul li ul li').textContent").startswith("The Mouse throws a tantrum")
    assert "from row II to I" in receipt and "Nerve 2" in receipt
    assert receipt.index("locks in her contributions") < receipt.index("takes offence") < receipt.index("throws a tantrum")


def check_declared_targets(tab):
    from unittest.mock import patch
    from tests.test_attempts import SMALL, fixture
    from tests.test_rule_corrections import consider_position, voice_consider
    from webgame import attempts, engine
    from webgame.catalog import CARDS, DOORS
    from webgame.common import spawn_piece

    def decision(state, seat):
        game = {"state": engine.project(state, seat), "seat": seat, "status": "active"}
        return tab.js(
            """(g => {
                const saved=table.game, box=byId("decision"), original=[...box.childNodes];
                try { table.game=g; renderDecision(); return box.textContent; }
                finally { table.game=saved; box.replaceChildren(...original); }
            })("""
            + json.dumps(game)
            + ")"
        )

    s, target = consider_position(2)
    voice_consider(s)
    for seat, name in (
        ("alice", "Face-down Personage"),
        ("wonderland", "The White Rabbit"),
    ):
        text = decision(s, seat)
        assert (
            f"Named target · {name} ({target}) · Temper 2 at {DOORS['D05']['name']}"
            in text
        )
        if seat == "alice":
            assert "The White Rabbit" not in text
    for mode in ("hint", "reveal"):
        s = fixture("D13", row=1)
        target = spawn_piece(
            s, "The White Rabbit", "personage", "wonderland", "D13", known=False
        )
        scout = dict(
            name="Scout test",
            kind="retort",
            price=1,
            text="",
            scout_reply={"op": "gain_supplies", "amount": 2},
        )
        with patch.dict(CARDS, {"fixture-scout": scout}):
            engine.advance(
                s,
                "alice",
                attempts._id("peek", SMALL, "hint" if mode == "hint" else target),
            )
        text = decision(s, "alice")
        announced = (
            "gain a Hint"
            if mode == "hint"
            else f"reveal Face-down Personage ({target}) · Temper 0"
        )
        assert f"{SMALL} will Peek to {announced} at {DOORS['D13']['name']}" in text
        assert "The White Rabbit" not in text


def play(tabs, match_id):
    phases = set()
    rejoined = False
    trim_reloaded = False
    retort_reloaded = False
    lost_choice = False
    raced_choice = False
    inspected = False
    for decisions in range(451):
        for tab in tabs.values():
            tab.js("refresh()")
        if tabs["alice"].js("table.game.status") == "finished":
            break
        for tab in tabs.values():
            game = tab.js("""({
              phase: table.game.state.phase, chapter: table.game.state.chapter,
              my_hand_size: table.game.state.hand.length, options: table.game.choices,
              revision: table.game.revision, selection: table.game.state.your_selection
            })""")
            options = [c for c in game["options"] if c["id"] != "wake_up"]
            if not options:
                continue
            phase, revision = game["phase"], game["revision"]
            phases.add(phase)
            if (
                not inspected
                and phase == "commit"
                and sum(o["id"].startswith("door/") for o in options) >= 5
            ):
                check_door_inspection(tab, revision)
                count = tab.js("table.game.state.hall.length")
                assert tab.js("document.querySelectorAll('.hall-order > ol > li').length") == min(2,count)
                if count > 2:
                    assert tab.js("document.querySelector('.hall-order details ol').start") == 3
                    assert not tab.js("document.querySelector('.hall-order details').open")
                inspected = True
            if phase == "visit_retort" and not retort_reloaded:
                tab.reload_at(revision)
                retort_reloaded = True
            if (
                phase == "hand_trim"
                and not trim_reloaded
                and (game.get("selection") or {}).get("discard")
            ):
                tab.reload_at(revision)
                assert tab.js("table.game.state.your_selection") == game["selection"]
                trim_reloaded = True
            if phase == "wandering" and not rejoined:
                tab.js("byId('leave').click()")
                tab.saved_table(match_id)
                tab.wait(f"table.game?.revision==={revision}")
                rejoined = True
            option = action_for(game, options)
            if not lost_choice:
                tab.lose_next_receipt("commands")
                tab.click_choice(option)
                tab.wait(
                    "!table.busy && table.pending && byId('decision').textContent.includes('Retry same choice')"
                )
                first = tab.js("table.pending")
                tab.reload_at(revision + 1)
                assert tab.js("table.pending") == first
                tab.js("byId('decision').querySelector('button').click()")
                tab.wait("!table.busy && !table.pending")
                assert tab.js("table.game.revision") == revision + 1
                lost_choice = True
                check_note_recovery(tabs, revision, revision + 1)
            elif not raced_choice:
                tab.concurrent_move(option, revision)
                raced_choice = True
            else:
                tab.choose(option, revision)
            break
        else:
            raise AssertionError("An active table has no actor with a decision")
    else:
        raise AssertionError("Match exceeded the smoke test decision bound")
    assert (
        rejoined
        and trim_reloaded
        and retort_reloaded
        and lost_choice
        and raced_choice
        and inspected
    ), (
        rejoined,
        trim_reloaded,
        retort_reloaded,
    )
    return decisions, phases


def check_note_recovery(tabs, before, after):
    alice = tabs["alice"]
    alice.js("refresh(true)")
    alice.js("document.querySelector('[data-tab=record]').click()")
    assert alice.js("byId('study-response').value") == "Smoke test prediction"
    assert alice.js("table.notes.study.revision") == before
    assert alice.js(
        "byId('study-response').form.querySelector('[type=submit]').disabled"
    )
    alice.js(
        "Array.from(byId('study-response').form.querySelectorAll('button')).find(b=>b.textContent==='Use the current position').click()"
    )
    assert alice.js("table.notes.study.revision") == after
    alice.lose_next_receipt("notes")
    alice.js("byId('study-response').form.requestSubmit()")
    alice.wait(
        "!table.savingNotes.size && byId('study-response').form.textContent.includes('Retry same note')"
    )
    saved = alice.js("table.notes.study")
    alice.reload_at(after)
    alice.js("document.querySelector('[data-tab=record]').click()")
    assert alice.js("table.notes.study") == saved
    alice.js("byId('study-response').form.requestSubmit()")
    alice.wait("!table.notes.study && table.game.my_notes?.length===1")
    recorded = alice.js("table.game.my_notes[0]")
    assert (recorded["message"], recorded["revision"]) == (
        "Smoke test prediction",
        after,
    )
    tabs["wonderland"].js("refresh(true)")
    assert tabs["wonderland"].js("table.game.my_notes") == []


def verify_archives(archives, prediction_revision, closing_answer):
    expected = {audience: [] for audience in ("public", "alice", "wonderland")}
    with ZipFile(archives["alice"]["analysis"]) as z:
        referee = referees.for_build(json.loads(z.read("manifest.json"))["engine"])

    def observe(revision, state):
        for audience, history in expected.items():
            position = referee.project(state, None if audience == "public" else audience)
            if not history or history[-1]["state"] != position:
                # The engine mutates a reused state across commands.
                history.append(
                    json.loads(json.dumps({"revision": revision, "state": position}))
                )

    result = replay.verify(archives["alice"]["analysis"], observation=observe)
    assert replay.verify(archives["wonderland"]["analysis"]) == result
    for seat, exports in archives.items():
        with ZipFile(exports["analysis"]) as archive:
            notes = [
                json.loads(line) for line in archive.read("notes.jsonl").splitlines()
            ]
            assert [(n["role"], n["revision"], n["message"]) for n in notes] == [
                ("alice", prediction_revision, "Smoke test prediction"),
                ("wonderland", result["revisions"], closing_answer),
                ("alice", result["revisions"], "I expected the first route to stay open."),
            ]
            [answer] = json.loads(archive.read("manifest.json"))["playtest_answers"]
            assert answer["question_id"] == notes[-1]["question_id"] and answer["context_revision"] == notes[-1]["context_revision"]
        for scope in ("public", "seat"):
            with ZipFile(exports[scope]) as archive:
                assert "replay.json" not in archive.namelist()
                audience = seat if scope == "seat" else "public"
                history = [
                    json.loads(line)
                    for line in archive.read("observations.jsonl").splitlines()
                ]
                assert history == expected[audience], (
                    f"{seat} / {scope} projection differs"
                )
                assert json.loads(archive.read("position.json")) == history[-1]["state"]
                events = [
                    json.loads(line)
                    for line in archive.read("events.jsonl").splitlines()
                ]
                allowed = {"public", seat} if scope == "seat" else {"public"}
                assert all(event["visibility"] in allowed for event in events)
                assert {"chapters.csv", "income.csv", "attempts.csv"} <= set(
                    archive.namelist()
                )
                if scope == "seat":
                    own_notes = [
                        json.loads(line)
                        for line in archive.read("notes.jsonl").splitlines()
                    ]
                    assert own_notes == [n for n in notes if n["role"] == seat]
                    mine = csv.DictReader(
                        io.StringIO(archive.read("my-decisions.csv").decode())
                    )
                    assert all(row["role"] == seat for row in mine)
                else:
                    assert "notes.jsonl" not in archive.namelist()
                    assert "my-decisions.csv" not in archive.namelist()
                    assert all(
                        "hand" not in row["state"]
                        and "your_selection" not in row["state"]
                        for row in history
                    )
    return result


def smoke(browser, origin, directory, *, open_placement=False):
    tag = "smoke_" + secrets.token_hex(6)
    password = secrets.token_urlsafe(24)
    tabs = {}
    for role in ("alice", "wonderland"):
        downloads = directory / role
        downloads.mkdir()
        tabs[role] = browser.page(origin, downloads, interrupt_startup=role == "alice")
        tabs[role].credentials(f"{tag}_{role}", password, True)
    alice, wonderland = tabs["alice"], tabs["wonderland"]
    check_recording_consent(alice, "create-form")
    check_route_cues(alice)
    check_peeves_and_receipt(alice)
    check_declared_targets(alice)
    for card in ("c07-1", "c07-2"):
        rendered = alice.js("handCard(" + json.dumps(card) + ").textContent")
        assert (
            "Raise Manners by 1" in rendered and "Never repeat the advance" in rendered
        )
    consider_notes = alice.js(
        "(() => {const saved=table.game; try {return [false,true,undefined].map(legacy => {"
        "table.game={...saved,legacy}; return handCard('c07-3').querySelector('.status-note').textContent;});}"
        "finally {table.game=saved;}})()"
    )
    assert "choose how much Temper" in consider_notes[0]
    assert "automatically removes" in consider_notes[1]
    assert consider_notes[2] == consider_notes[1]
    assert alice.js(
        "Object.entries(table.catalog.cards).every(([id, card]) => "
        "handCard(id).querySelector('a').hash === '#page=' + (card.page + table.catalog.guide_pages))"
    )
    if open_placement:
        alice.js("document.querySelector('#create-form [name=open_placement]').click()")
    alice.js(
        "document.querySelector('#create-form .consent input').click();"
        "document.querySelector('#create-form button[type=submit]').click()"
    )
    alice.wait("!byId('invitation').hidden")
    wonderland.call("Page.navigate", {"url": alice.js("byId('invite-url').value")})
    wonderland.wait(
        "document.readyState==='complete' && !byId('join-form').hidden && byId('room-input').value"
    )
    check_recording_consent(wonderland, "join-form")
    if open_placement:
        assert "placement=open" in alice.js("byId('invite-url').value")
        assert not wonderland.js("document.querySelector('#join-form [name=open_placement]').checked")
        wonderland.js("document.querySelector('#join-form [name=open_placement]').click()")
    wonderland.js(
        "document.querySelector('#join-form .consent input').click();"
        "document.querySelector('#join-form button[type=submit]').click()"
    )
    for seat, tab in tabs.items():
        tab.wait("table.game?.status==='active'")
        assert tab.js("table.game.seat") == seat
        assert tab.js("table.game.open_placement") == open_placement
    match_id = alice.js("table.game.id")
    alice.call(
        "Emulation.setDeviceMetricsOverride",
        {"width": 320, "height": 730, "deviceScaleFactor": 1, "mobile": False},
    )
    assert alice.js("document.documentElement.scrollWidth<=innerWidth")
    assert alice.js(
        "document.documentElement.style.fontSize='200%';document.documentElement.scrollWidth<=innerWidth"
    )
    alice.js(
        "document.documentElement.style.fontSize='100%';document.querySelector('[data-jump=hand]').click()"
    )
    assert alice.js("document.activeElement.id==='notebook-page'")
    alice.call("Emulation.clearDeviceMetricsOverride")
    prediction_revision = alice.js("table.game.revision") + 1
    alice.js("document.querySelector('.skip').click()")
    assert alice.js(
        "document.activeElement.id==='main' && location.hash.startsWith('#game=')"
    )
    alice.js("""document.querySelector('[data-tab=record]').click();
        byId('study-response').value='Smoke test prediction';
        byId('study-response').dispatchEvent(new Event('input'));
        document.querySelector('[data-tab=hand]').click()""")
    decisions, phases = play(tabs, match_id)
    wonderland.js("refresh(true)")
    wonderland.wait("table.game.status==='finished'")
    closing_answer = wonderland.js("""(() => {
      const input=byId('closing-aspect');
      if (table.game.state.result==='draw') {
        if (input) throw Error('A draw offered a scored closing answer');
        document.querySelector('[data-tab=record]').click();
        const note=byId('study-response');
        note.value='Smoke test drawn ending';
        note.dispatchEvent(new Event('input'));
        note.form.requestSubmit();
        return note.value;
      }
      input.closest('details').open=true;
      input.value=input.options[1].value;
      input.dispatchEvent(new Event('input'));
      const answer=input.labels[0].textContent+' '+input.value;
      input.form.requestSubmit();
      return answer;
    })()""")
    wonderland.wait("!table.notes.closing && table.game.my_notes?.length===1")
    alice.js("refresh(true)")
    alice.wait("!!byId('feedback-answer')")
    alice.js("""const field=byId('feedback-answer');field.focus();
      field.value='I expected the first route to stay open.';field.dispatchEvent(new Event('input'));
      field.form.requestSubmit()""")
    alice.wait("!byId('feedback-answer') && table.game.my_notes.some(n=>n.question_id)")
    archives = {}
    for seat, tab in tabs.items():
        tab.js("refresh(true)")
        tab.wait("table.game.status==='finished'")
        assert tab.js(
            "byId('decision').querySelector('a[download]')?.href.endsWith('/export?scope=analysis')"
        )
        tab.js("document.querySelector('[data-tab=room]').click()")
        archives[seat] = {
            scope: tab.download(scope) for scope in ("public", "seat", "analysis")
        }
    result = verify_archives(archives, prediction_revision, closing_answer)
    shared = browser.page(alice.js("location.href"), alice.downloads, alice.context)
    shared.wait("table.game?.seat==='alice'")
    shared.js("byId('sign-out').click()")
    alice.wait("!byId('auth').hidden && !table.user && !table.game")
    assert alice.js(
        "!byId('board').childElementCount && !byId('decision').childElementCount && !byId('notebook-page').childElementCount && !byId('invite-url').value && !byId('room-input').value && !document.querySelector('.consent input:checked')"
    )
    shared.wait("!byId('auth').hidden && !table.user")
    shared.credentials(tag + "_wonderland", password, False)
    alice.wait("table.game?.seat==='wonderland' && table.game.my_notes?.length===1")
    assert alice.js("table.game.my_notes[0].message") == closing_answer
    alice.js("byId('sign-out').click()")
    alice.wait("!byId('auth').hidden && !table.user && !location.hash")
    shared.wait("!byId('auth').hidden && !table.user")
    alice.credentials(tag + "_alice", password, False)
    alice.saved_table(match_id)
    alice.wait("table.game?.status==='finished' && table.game.seat==='alice'")
    assert not browser.errors, browser.errors
    print(json.dumps({"decisions": decisions, "open_placement": open_placement, "phases": sorted(phases), **result}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open-placement", action="store_true", help="Agree to VA-01 with both seats.")
    parser.add_argument(
        "--origin", required=True, help="URL of a disposable Sentence First instance"
    )
    parser.add_argument(
        "--chromium",
        default=os.environ.get("CHROMIUM", "chromium"),
        help="Chromium or headless-shell executable",
    )
    parser.add_argument(
        "--no-sandbox",
        action="store_true",
        help="Pass Chromium's no-sandbox switch on a controlled test host",
    )
    args = parser.parse_args()
    executable = shutil.which(args.chromium)
    if not executable:
        parser.error("Chromium was not found. Set --chromium or CHROMIUM.")
    with tempfile.TemporaryDirectory(prefix="sentence-first-browser-") as temp:
        directory = Path(temp)
        with launch(executable, directory / "profile", args.no_sandbox) as browser:
            smoke(browser, args.origin.rstrip("/"), directory, open_placement=args.open_placement)


if __name__ == "__main__":
    main()
