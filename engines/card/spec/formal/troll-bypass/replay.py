import argparse
import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path


def verify_hash(path, expected):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"{path}: expected {expected}, received {actual}")


def replace_once(source, original, changed):
    if source.count(original) != 1:
        raise ValueError(f"Expected one occurrence: {original}")
    return source.replace(original, changed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("recovery", type=Path)
    parser.add_argument("jar", type=Path)
    args = parser.parse_args()
    packet = Path(__file__).resolve().parent
    formal = packet.parent
    manifest = {
        name.removeprefix("./"): digest
        for digest, name in (
            line.split(maxsplit=1)
            for line in (formal / "recovery-audit/source.sha256").read_text().splitlines()
        )
    }
    stage = Path(tempfile.mkdtemp(prefix="troll-bypass-replay."))
    print(stage, flush=True)
    modules = ["Section1Setup", "Section1Static", *(f"Section{i}" for i in range(2, 11)),
               "Section10LinkFacts", "Section10DividendFacts"]
    for module in modules:
        dependency = f"{module}.tla"
        verify_hash(args.recovery / dependency, manifest[dependency])
        shutil.copyfile(args.recovery / dependency, stage / dependency)
    verify_hash(args.jar, "fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713")
    shutil.copyfile(args.jar, stage / "tla2tools.jar")

    module_path = stage / "TrollBypassMC.tla"
    config_path = stage / "TrollBypassMC.cfg"
    source = (packet / module_path.name).read_text()
    config = (packet / config_path.name).read_text()
    command = ["java", "-XX:+UseParallelGC", "-Xmx768m", "-Xss8m", "-cp", "tla2tools.jar",
               "tlc2.TLC", "-noGenerateSpecTE", "-workers", "1", "-seed", "1", "-fp", "0",
               "-config", config_path.name, "TrollBypassMC"]

    def run(name, expected, check, module_text=source, config_text=config):
        module_path.write_text(module_text)
        config_path.write_text(config_text)
        with (stage / f"{name}.log").open("w") as log:
            status = subprocess.run(command, cwd=stage, stdout=log, stderr=subprocess.STDOUT).returncode
        content = (stage / f"{name}.log").read_text()
        if status != expected or check not in content:
            raise RuntimeError(f"{name} returned {status}. See {stage}/{name}.log")
        summary = [line for line in content.splitlines()
                   if "states left on queue." in line or "depth of the complete" in line]
        print(name, status, check, *summary[-2:], sep=" | ", flush=True)

    run("baseline", 0, "No error has been found")
    for end in ("Early", "Late", "Keep"):
        witness = f"No{end}Witness"
        run(f"witness-{end.lower()}", 12, f"Invariant {witness} is violated",
            config_text=config + f"INVARIANT {witness}\n")

    early_fully_broken = replace_once(
        source, 'events == AppendEvents(Append(t.events,event),endEvents)',
        'events == AppendEvents(Append(t.events,event),endEvents)\n'
        '                     \\o (IF late THEN <<>> ELSE <<[tag |-> "FullyBreak", encounterId |-> e.id,\n'
        '                         ice |-> e.ice, runId |-> e.runId, objects |-> {}]>>)',
    )
    wrong_break_source = replace_once(
        source, '!.events=AppendEvents(@,events), !.checkpoints=Append(@,"Beginning")',
        '!.events=AppendEvents(@,{[f EXCEPT !.objects={Lustig}] : f \\in events}), '
        '!.checkpoints=Append(@,"Beginning")',
    )
    trace_after_bypass = replace_once(
        source, 'events == AppendEvents(Append(t.events,event),endEvents)',
        'events == AppendEvents(Append(t.events,event),endEvents)\n'
        '                     \\o (IF late THEN <<>> ELSE <<EventT("TraceBegin",e.ice)>>)',
    )
    waived_trash = replace_once(
        source, '!.branch="Late", !.window = <<busy>>, !.objects=after',
        '!.branch="Late", !.window = <<busy>>, !.objects=t.objects',
    )
    identical_print = replace_once(
        source, 't.bound.target=ice',
        't.objects[t.bound.target].print=t.objects[ice].print',
    )
    for name, assertion, mutant in [
        ("early-full-break", "PrintedBranch", early_fully_broken),
        ("break-attributed-to-lustig", "TimingAndAccounting", wrong_break_source),
        ("trace-after-bypass", "PrintedBranch", trace_after_bypass),
        ("waived-trash", "PrintedBranch", waived_trash),
        ("same-print-target", "EncounterIdentity", identical_print),
    ]:
        run(name, 12, f"Invariant {assertion} is violated", module_text=mutant)


if __name__ == "__main__":
    main()
