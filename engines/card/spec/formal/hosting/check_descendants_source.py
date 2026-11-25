"""Bind the proof projection and distinguish both parser versions on the frontier step."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


def check_digest(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"unexpected digest for {path}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section1", type=Path)
    parser.add_argument("--source-only", action="store_true", help="verify the source projection without invoking either parser")
    parser.add_argument("tlc174", type=Path, nargs="?")
    parser.add_argument("tlc180", type=Path, nargs="?")
    args = parser.parse_args()
    if not args.source_only and (args.tlc174 is None or args.tlc180 is None):
        parser.error("full parser replay requires both TLC jar paths")
    source = check_digest(args.section1, "795aaf0d2faca69068e26a1a3d7b5c00a2b58d327fbd2ab55cd8db6e26890d12")
    proof = Path(__file__).with_name("DescendantsProof.tla").read_bytes()
    lines = source.splitlines(keepends=True)
    body = b"".join(lines[50:53])
    union = br"UNION {Children(t, i) : i \in frontier}"
    call = br"Descendants(t, next, visited \cup frontier)"
    if body.count(union) != 1 or body.count(call) != 1:
        raise ValueError("unexpected recursive source")
    folded = body.replace(union, b"(" + union + b")").replace(call, br"recur(next, visited \cup frontier)")
    for fragment in (lines[46], b"SourceBody(recur(_,_),frontier,visited) ==\n" + folded):
        if proof.count(fragment) != 1:
            raise ValueError("proof projection mismatch")
    if lines[53].strip() != b"Desc(t, id) == Descendants(t, Children(t, id), {})":
        raise ValueError("unexpected initial arguments")
    if b"Seed == Children(t,id)\n" not in proof or b"PROVE recur(Seed,{})=Reach\n" not in proof:
        raise ValueError("proof entry mismatch")
    if args.source_only:
        print("Verified Section1 lines 47–54 against the proof projection.")
        return
    check_digest(args.tlc174, "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88")
    check_digest(args.tlc180, "fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713")
    expr = lines[51].decode().split("next == ", 1)[1].strip()
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "Probe.tla").write_text(
            "---- MODULE Probe ----\nEXTENDS Naturals, TLC\nChildren(t,i) == {2,3}\n"
            f"ProbeStep(t,frontier,visited) == {expr}\n"
            "ASSUME PrintT(ProbeStep(0,{1},{2}))\nVARIABLE x\nInit == x=0\nNext == x'=x\n====\n"
        )
        (work / "Probe.cfg").write_text("INIT Init\nNEXT Next\n")
        for jar, old in ((args.tlc174, True), (args.tlc180, False)):
            run = subprocess.run(
                ["java", "-cp", str(jar.resolve()), "tlc2.TLC", "-simulate", "num=1",
                 "-depth", "1", "Probe"], cwd=work, text=True, capture_output=True,
            )
            output = run.stdout + run.stderr
            if old:
                if run.returncode or "{3}" not in output.splitlines():
                    raise ValueError("v1.7.4 did not evaluate the original to {3}")
            elif not run.returncode or "Precedence conflict between ops UNION" not in output:
                raise ValueError("v1.8.0 did not reject the original precedence")
    print("Verified source lines 47–54, v1.7.4 value {3}, and v1.8.0 precedence conflict.")


if __name__ == "__main__":
    main()
