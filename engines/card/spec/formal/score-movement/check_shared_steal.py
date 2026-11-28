#!/usr/bin/env python3
"""Replay the joined steal, its historical projection, and scratch controls."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
FORMAL = HERE.parent
LOCAL_EXTRA = (
    "score-movement/JoinedStealMC.tla",
    "score-movement/JoinedStealMC.cfg",
    "score-movement/Reference.cfg",
    "central-steal/CentralStealMC.tla",
    "central-steal/CentralStealMC.cfg",
    "central-steal/CentralStealCoverageMC.tla",
    "central-steal/CentralStealCoverageMC.cfg",
    "centrals/CentralRunsMC.tla",
    "protected/EliRunMC.tla",
    "protected/EliRunMC.cfg",
)
ENDPOINT_PREFIX = '"CENTRAL-STEAL '
STATE_SUMMARY = re.compile(
    r"(?m)^([\d,]+) states generated, ([\d,]+) distinct states found, "
    r"([\d,]+) states left on queue\.$"
)
GRAPH_DEPTH = re.compile(r"The depth of the complete state graph search is (\d+)")
FAILED_STATE = re.compile(r"(?m)^State (\d+): <")
AUDIT_DEFINITIONS = r"""
FirstRemoteDecision ==
    LET ev == remote.stealEvents[1]
    IN [turn |-> ev.turnId, run |-> ev.accessId-6, breach |-> ev.accessId-1,
        access |-> ev.accessId, incarnation |-> ev.formerObject, zone |-> "Play",
        price |-> 0, tx |-> 0]
ConsumedBellonaDecision(a) ==
    DecisionToken(a,cursor.turn.id,finale.payment.price,finale.payment.id)
"""
AUDIT_ASSERTIONS = r"""
AuditStale ==
    IF CentralCommitDue THEN
       LET a == remote.access
           fresh == 200+LiveCentralObjects[a.object].card
       IN /\ FirstRemoteDecision.access#grant.access
          /\ ~AllowsCommit(a,CurrentStealCost(a),FirstRemoteDecision,fresh)
    ELSE TRUE
AuditConsumed ==
    IF central.stage="VictoryCheckpoint" /\ finale.answer="Paid" THEN
       LET a == remote.access
           consumed == ConsumedBellonaDecision(a)
       IN /\ consumed.tx=finale.payment.id
          /\ grant="None"
          /\ ~AllowsCommit(a,BellonaPrice,consumed,finale.movement.object+1000)
    ELSE TRUE
AuditRetired ==
    IF CentralCommitDue THEN
       LET old == remote.stealEvents[1].formerObject
       IN /\ old=1101 /\ old \notin DOMAIN LiveCentralObjects \cup DOMAIN CardFaces
          /\ ~AllowsCommit(remote.access,CurrentStealCost(remote.access),grant,old)
    ELSE TRUE
AuditRoutes ==
    IF remote.stage="StealVictory" \/ central.stage="VictoryCheckpoint" THEN
       LET a == remote.access
           last == remote.stealEvents[Len(remote.stealEvents)]
       IN /\ Len(remote.stealEvents)=Len(remote.stolen)
          /\ a.complete /\ ~a.active /\ a.completionReason="Moved"
          /\ last.accessId=a.id /\ last.formerObject=a.object
          /\ last.object \in DOMAIN remote.objects /\ a.object \notin DOMAIN LiveCentralObjects
          /\ remote.objects[last.object].zone="RunnerScore" /\ remote.objects[last.object].face="Up"
          /\ PhysicalCount(last.card,board,remote.objects)=1
          /\ IF central.stage="VictoryCheckpoint" THEN
                /\ Len(remote.stealEvents)=4 /\ SubSeq(remote.stolen,1,3)= <<1,2,3>>
                /\ a.sourceZone=(IF CentralTarget="HQ" THEN "CorpHand" ELSE "CorpDeck")
             ELSE a.sourceZone="Play" /\ Len(remote.stealEvents)=remote.cycle
    ELSE TRUE
AuditRetained ==
    IF central.stage="VictoryCheckpoint" /\ CentralTarget="R&D" THEN
       /\ board.deck[Corp]=Tail(finale.source[1].deck[Corp])
       /\ finale.movement.card=10
       /\ PhysicalCount(10,board,remote.objects)=1
    ELSE TRUE
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, expected):
    data = path.read_bytes()
    actual = digest(data)
    if actual != expected:
        raise ValueError(f"{path} SHA-256 mismatch: expected {expected}, got {actual}")
    return data


def inputs(recovered, jar):
    staged = {}
    for line in (FORMAL / "remote/game-inputs.sha256").read_text().splitlines():
        expected, name = line.split()
        kind, relative = name.split("/", 1)
        if kind == "formal":
            data = (FORMAL / relative).read_bytes()
        elif kind == "recovery":
            data = pinned(recovered / relative, expected)
        elif kind == "tool" and relative == "tla2tools.jar":
            data = pinned(jar, expected)
        else:
            raise ValueError(f"unexpected manifest entry {name}")
        path = Path(relative).name
        if path in staged:
            raise ValueError(f"duplicate staged filename {path}")
        staged[path] = data
    recovery_manifest = dict(
        (name, sha)
        for sha, name in (
            line.split() for line in (FORMAL / "recovery-audit/source.sha256").read_text().splitlines()
        )
    )
    staged["Section9Cards.tla"] = pinned(recovered / "Section9Cards.tla", recovery_manifest["Section9Cards.tla"])
    for relative in LOCAL_EXTRA:
        path = Path(relative).name
        if path in staged:
            raise ValueError(f"duplicate staged filename {path}")
        staged[path] = (FORMAL / relative).read_bytes()
    return staged


def edit(text, needle, replacement):
    if text.count(needle) != 1:
        raise ValueError(f"scratch edit expected one copy of {needle!r}")
    return text.replace(needle, replacement, 1)


def instrument(source):
    source = edit(source, "AllowsCommit(a,price,decision,successor) ==", AUDIT_DEFINITIONS + "\nAllowsCommit(a,price,decision,successor) ==")
    return edit(source, "AgreesForward ==", AUDIT_ASSERTIONS + "\nAgreesForward ==")


def control(name, source, remote):
    source = instrument(source)
    if name == "stale":
        source = edit(source, "decision=CurrentDecision(a,price) /\\ HasStealPayment(a,price)",
                      "(decision=CurrentDecision(a,price) \\/ (CentralCommitDue /\\ decision=FirstRemoteDecision))"
                      " /\\ HasStealPayment(a,price)")
        return source, remote, "AuditStale"
    if name == "consumed":
        source = edit(source, "    IF ~a.active \\/ ~a.stealResolving \\/ a.step#\"7.2.3\" THEN FALSE",
                      "    IF central.stage=\"VictoryCheckpoint\" /\\ finale.answer=\"Paid\" /\\ price=BellonaPrice\n"
                      "    THEN decision=ConsumedBellonaDecision(a)\n"
                      "    ELSE IF ~a.active \\/ ~a.stealResolving \\/ a.step#\"7.2.3\" THEN FALSE")
        return source, remote, "AuditConsumed"
    if name == "retired":
        source = edit(source, "Allocated == DOMAIN LiveCentralObjects \\cup EarlierObjectIds(remote.stealEvents)",
                      "Allocated == DOMAIN LiveCentralObjects \\cup "
                      "(IF CentralCommitDue THEN {} ELSE EarlierObjectIds(remote.stealEvents))")
        return source, remote, "AuditRetired"
    if name == "retained":
        source = edit(source, "[] o.zone=\"CorpDeck\" -> [board EXCEPT !.deck[Corp]=RetainHand(@,{o.card})]",
                      "[] o.zone=\"CorpDeck\" -> board")
        source = edit(source, "/\\ CardBatchTransfer8(objects,after,{a.object},[id \\in {a.object} |-> successor],\n"
                      "                Allocated,\n"
                      "                \"RunnerScore\",\"Up\",[id \\in {a.object} |-> \"RunnerScore\"])",
                      "/\\ (o.zone#\"CorpDeck\" => CardBatchTransfer8(objects,after,{a.object},"
                      "[id \\in {a.object} |-> successor], Allocated,"
                      "\"RunnerScore\",\"Up\",[id \\in {a.object} |-> \"RunnerScore\"]))")
        source = edit(source, "AccessMovementOutcome7(a,ended,after,moved,{AccessEndEvent7(a)})",
                      "(o.zone#\"CorpDeck\" => AccessMovementOutcome7(a,ended,after,moved,{AccessEndEvent7(a)}))")
        return source, remote, "AuditRetained"
    raise ValueError(f"unknown control {name}")


def plan(staged):
    source = staged["JoinedStealMC.tla"].decode()
    remote = staged["RemoteVictoryMC.tla"].decode()
    constants = staged["JoinedStealMC.cfg"].decode().split("SPECIFICATION", 1)[0]
    historical = staged["Reference.cfg"].decode()
    historical = edit(historical, "PROPERTIES ", "INVARIANT ReportCentralFinales\nPROPERTIES ")
    relabeled = edit(remote, "InPlayId == 100+FixtureCard", "InPlayId == IF FixtureCard=1 THEN 1101 ELSE 100+FixtureCard")
    audit_cfg = constants + "INIT JoinedInit\nNEXT JoinedNext\n"
    checks = [
        ("forward", "JoinedStealMC", "JoinedStealMC.cfg", {}, None, True),
        ("backward", "JoinedStealMC", "Reference.cfg", {"Reference.cfg": historical}, None, True),
        ("original_central", "CentralStealMC", "CentralStealMC.cfg", {}, None, False),
        ("original_coverage", "CentralStealCoverageMC", "CentralStealCoverageMC.cfg", {}, None, True),
        ("remote", "RemoteVictoryMC", "RemoteVictoryMC.cfg", {}, None, False),
        ("protected_eli", "EliRunMC", "EliRunMC.cfg", {}, None, False),
        ("audit_original", "JoinedStealMC", "Audit.cfg", {
            "JoinedStealMC.tla": instrument(source),
            "Audit.cfg": audit_cfg + "INVARIANTS AuditRoutes AuditStale AuditConsumed AuditRetained\n",
        }, None, False),
        ("audit_relabeled", "JoinedStealMC", "Audit.cfg", {
            "JoinedStealMC.tla": instrument(source),
            "RemoteVictoryMC.tla": relabeled,
            "Audit.cfg": audit_cfg + "INVARIANTS AuditRoutes AuditRetired AuditStale AuditConsumed AuditRetained\n",
        }, None, False),
    ]
    for name in ("stale", "consumed", "retired", "retained"):
        mutated, remote_input, invariant = control(name, source, relabeled if name == "retired" else remote)
        checks.append((name, "JoinedStealMC", "Audit.cfg", {
            "JoinedStealMC.tla": mutated,
            "RemoteVictoryMC.tla": remote_input,
            "Audit.cfg": audit_cfg + f"INVARIANT {invariant}\n",
        }, invariant, False))
    return checks


def run_check(staged, output, check, timeout):
    name, module, config, replacements, failure, report = check
    scratch = output / name
    scratch.mkdir()
    run_inputs = staged | {path: text.encode() for path, text in replacements.items()}
    for filename, data in run_inputs.items():
        (scratch / filename).write_bytes(data)
    command = [
        "java", "-XX:+UseParallelGC", "-Xmx1g", "-Xss8m", "-cp", "tla2tools.jar", "tlc2.TLC",
        "-noGenerateSpecTE", "-workers", "1", "-seed", "1", "-fp", "0", "-config", config, module,
    ]
    log = scratch / "run.log"
    with log.open("wb") as stream:
        proc = subprocess.run(command, cwd=scratch, stdout=stream, stderr=subprocess.STDOUT, timeout=timeout)
    raw = log.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    expected_exit = 12 if failure else 0
    message = f"Invariant {failure} is violated." if failure else "Model checking completed. No error has been found."
    if proc.returncode != expected_exit or message not in text:
        raise ValueError(f"{name}: expected exit {expected_exit} and {message!r}; see {log}")
    counts = STATE_SUMMARY.findall(text)
    depth = GRAPH_DEPTH.search(text)
    if not counts or not depth:
        raise ValueError(f"{name}: missing state counts or graph depth in {log}")
    endpoints = sorted(set(line for line in text.splitlines() if line.startswith(ENDPOINT_PREFIX)))
    if report:
        expected = (FORMAL / "central-steal/expected-endpoints.txt").read_text().splitlines()
        (scratch / "observed-endpoints.txt").write_text("\n".join(endpoints) + "\n")
        diff = "".join(difflib.unified_diff(expected, endpoints, "expected", name, lineterm="\n"))
        if endpoints != expected:
            raise ValueError(f"{name}: endpoint difference\n{diff}")
    states = FAILED_STATE.findall(text)
    return {
        "name": name, "exit": proc.returncode,
        "generated_distinct_queued": [int(value.replace(",", "")) for value in counts[-1]],
        "depth": int(depth[1]), "failure": failure,
        "failing_state": int(states[-1]) if failure and states else None,
        "command": command, "log": str(log.relative_to(output)), "log_sha256": digest(raw),
        "endpoints": endpoints if report else None,
        "scratch_edits": {filename: digest(run_inputs[filename]) for filename in replacements},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovered", type=Path, help="directory containing the recovered Section*.tla files")
    parser.add_argument("jar", type=Path, help="pinned TLC 1.8.0 JAR")
    parser.add_argument("--output", type=Path, help="new directory for scratch files and replay.json")
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=2)
    parser.add_argument("--timeout", type=int, default=120, help="seconds per TLC run")
    args = parser.parse_args()
    staged = inputs(args.recovered, args.jar)
    checks = plan(staged)
    if args.output is None:
        output = Path(tempfile.mkdtemp(prefix="shared-steal-"))
    else:
        output = args.output.resolve()
        output.mkdir(parents=True)
    print(f"Replay output: {output}", flush=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as workers:
        runs = list(workers.map(lambda check: run_check(staged, output, check, args.timeout), checks))
    endpoints = [run["endpoints"] for run in runs if run["endpoints"] is not None]
    if len(endpoints) != 3 or any(report != endpoints[0] for report in endpoints):
        raise ValueError("forward, backward, and original coverage endpoints differ")
    receipt = {
        "staged_sha256": {name: digest(data) for name, data in sorted(staged.items())},
        "endpoint_oracle_sha256": digest((FORMAL / "central-steal/expected-endpoints.txt").read_bytes()),
        "runs": runs,
    }
    (output / "replay.json").write_text(json.dumps(receipt, indent=2) + "\n")
    for run in runs:
        print(f'{run["name"]}: exit {run["exit"]}; {run["generated_distinct_queued"]}; depth {run["depth"]}')


if __name__ == "__main__":
    main()
