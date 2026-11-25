"""Match projected operators to the pinned recovery and check local TLAPS proofs."""

import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import sys

FORMAL = Path(__file__).resolve().parent
PROJECTIONS = (
    ("instructions/NextInstructionProof.tla", "Section9.tla", ((50, 53), (591, 593), (608, 613), (624, 628))),
    ("discount-proof/DiscountSplitProof.tla", "Section1Static.tla", ((29, 30), (108, 109), (125, 129))),
    ("action-phase-proof/ForceEndProof.tla", "Section5.tla", ((55, 56), (150, 178))),
    ("encounter-proof/FullBreakProof.tla", "Section6.tla", ((341, 360), (366, 369), (405, 408), (381, 391))),
    ("memory-proof/MemoryAssignmentProof.tla", "Section1Static.tla", ((190, 203),)),
    ("static/StaticProjectionProof.tla", "Section9.tla", ((722, 723), (728, 746), (770, 772))),
    ("instructions/InstructionRevisionProof.tla", "Section9.tla", ((684, 688), (692, 695), (705, 709))),
    ("hosting/ScoreTransferProof.tla", "Section1.tla", ((166, 177),)),
    ("admission/AgendaRangeProof.tla", "Section1Static.tla", ((62, 65),)),
    ("breach/DeckSelectionProof.tla", "Section7.tla", ((189, 191), (286, 290), (322, 336))),
    ("dependencies/EffectOrderProof.tla", "Section9.tla", ((5346, 5357),)),
    ("redirect-proof/RedirectProof.tla", "Section6.tla", ((7, 8), (15, 15), (27, 29), (33, 43), (52, 67), (426, 434))),
    ("lingering/LingeringProof.tla", "Section9.tla", ((3986, 3993), (4079, 4096), (4298, 4302), (4306, 4328))),
    ("mandatory/MandatoryChoiceProof.tla", "Section9.tla", ((5632, 5634), (5698, 5702), (5706, 5726), (5748, 5758))),
    ("persistence/PersistenceProof.tla", "Section9.tla", ((5890, 5901), (6008, 6032), (6054, 6056))),
    ("quantities/QuantityProof.tla", "Section9.tla", ((5450, 5453), (5457, 5457), (5475, 5499), (5511, 5513))),
    ("objects/ZoneMoveProof.tla", "Section4.tla", ((12, 15), (31, 34), (38, 45))),
)


def check_projection(proof, source, ranges, digest=None):
    raw = source.read_bytes()
    if digest is not None and hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected source revision: {source}")
    lines = raw.splitlines(keepends=True)
    body = proof.read_bytes()
    for first, last in ranges:
        section = b"".join(lines[first - 1:last])
        if body.count(section) != 1:
            raise ValueError(f"{proof.name} differs from {source.name} lines {first}–{last}")


def check_small_sum_projection(source, proof):
    # TLAPS 1.5 cannot parse the local recursive declaration. Unfold the
    # recovered sum once. Its recursive tail is empty for a one-element cost.
    code = "".join(source.read_text().splitlines(keepends=True)[21:28])
    decl = "    LET RECURSIVE Add(_)\n        Add(S)"
    tail = r"Add(S \ {x})"
    if code.count(decl) != 1 or code.count(tail) != 1 or "IF S = {} THEN 0" not in code:
        raise ValueError("Unexpected recovered SumMap equation")
    projected = code.replace(decl, "    LET Add(S)").replace(
        tail, r"(IF S \ {x} = {} THEN 0 ELSE TailSum(f,S \ {x}))"
    )
    if proof.read_text().count(projected) != 1:
        raise ValueError("Discount proof differs from the recovered empty/singleton sum")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovery", type=Path)
    parser.add_argument("tlapm", type=Path)
    args = parser.parse_args()
    prover = args.tlapm.resolve(strict=True)
    manifest = FORMAL / "recovery-audit" / "source.sha256"
    hashes = {}
    for row in manifest.read_text().splitlines():
        digest, name = row.split()
        hashes[name] = digest
    with tempfile.TemporaryDirectory() as directory:
        projections = [(relative, [(args.recovery / name, ranges, hashes[name])])
                       for relative, name, ranges in PROJECTIONS]
        projections.append(("target-proof/AnnouncementProof.tla", [
            (args.recovery / "Section1Static.tla", ((31, 31),), hashes["Section1Static.tla"]),
            (args.recovery / "Section1.tla", ((295, 297), (429, 439)), hashes["Section1.tla"]),
        ]))
        projections.append(("position-proof/PositionVacancyProof.tla", [
            (args.recovery / "Section10.tla", ((441, 451),), hashes["Section10.tla"]),
            (args.recovery / "Section6.tla", ((194, 200),), hashes["Section6.tla"]),
        ]))
        projections.append(("counter-proof/CounterProof.tla", [
            (args.recovery / "Section1.tla", ((34, 34), (43, 44), (105, 111), (121, 131), (366, 372), (514, 521)), hashes["Section1.tla"]),
            (args.recovery / "Section1Static.tla", ((30, 30),), hashes["Section1Static.tla"]),
            (args.recovery / "Section5.tla", ((282, 284),), hashes["Section5.tla"]),
        ]))
        projections.append(("access-proof/AccessViewProof.tla", [
            (args.recovery / "Section7.tla", ((13, 16), (24, 29), (254, 258)), hashes["Section7.tla"]),
            (args.recovery / "Section1.tla", ((497, 498),), hashes["Section1.tla"]),
            (args.recovery / "Section1Setup.tla", ((14, 14),), hashes["Section1Setup.tla"]),
        ]))
        projections.append(("checkpoint/RepairMenuProof.tla", [
            (args.recovery / "Section10.tla", ((375, 376),), hashes["Section10.tla"]),
            (FORMAL / "checkpoint/RepairMenu.tla", ((4, 6),), None),
        ]))
        projections.append(("occurrences/OccurrenceProof.tla", [
            (args.recovery / "Section6.tla", ((341, 341),), hashes["Section6.tla"]),
            (args.recovery / "Section9.tla", ((6477, 6488), (6527, 6537), (6551, 6553), (6563, 6577)), hashes["Section9.tla"]),
        ]))
        projections.append(("draw-frames/DrawFrameProof.tla", [
            (FORMAL / "draw-frames/DrawFrameStore.tla",
             ((7, 7), (51, 51), (105, 105), (107, 129), (5, 6), (26, 35), (131, 137)), None),
            (args.recovery / "Section8.tla", ((197, 199),), hashes["Section8.tla"]),
        ]))
        emission = "quantities/QuantityEmissionProof.tla"
        subprocess.run([sys.executable, FORMAL / "quantities/check_emission_equation.py",
                        args.recovery / "Section9.tla", "--proof", FORMAL / emission], check=True)
        projections.append((emission, []))
        subprocess.run([sys.executable, FORMAL / "hosting/check_descendants_source.py",
                        "--source-only", args.recovery / "Section1.tla"], check=True)
        projections.append(("hosting/DescendantsProof.tla", []))
        check_small_sum_projection(args.recovery / "Section1Static.tla",
                                   FORMAL / "discount-proof/DiscountSplitProof.tla")
        for relative, sources in projections:
            proof = FORMAL / relative
            for source, ranges, digest in sources:
                check_projection(proof, source, ranges, digest)
            shutil.copyfile(proof, Path(directory) / proof.name)
            result = subprocess.run(
                [prover, "--nofp", "--threads", "1", proof.name],
                cwd=directory, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            passing = re.search(
                r'File "(?:\./)?' + re.escape(proof.name)
                + r'",[^\n]+:\s*\[INFO\]: All ([1-9][0-9]*) obligations? proved\.',
                result.stdout,
            )
            if result.returncode or not passing:
                raise RuntimeError(result.stdout)
            print(f"{proof.name}: verified source projection, {passing[1]} obligations proved.")


if __name__ == "__main__":
    main()
