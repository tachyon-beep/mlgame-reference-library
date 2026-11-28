"""Check the recursive source and the TLAPS one-step projection, byte for byte."""

import argparse
import hashlib
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section9", type=Path)
    parser.add_argument(
        "--proof", type=Path, default=Path(__file__).with_name("QuantityEmissionProof.tla")
    )
    args = parser.parse_args()
    source = args.section9.read_bytes()
    if hashlib.sha256(source).hexdigest() != "b9b147778060c8341c2c5e90e6e3c66653ef00253d648b81c9b82b7b56fa8463":
        parser.error("Section9 digest mismatch")
    declaration, signature, *lines = source.splitlines(keepends=True)[5499:5506]
    if declaration != b"RECURSIVE QuantityEmitParts912(_,_,_,_)\n" or signature != b"QuantityEmitParts912(g,parts,index,aggregated) ==\n":
        parser.error("unexpected recursive declaration or parameters")
    body = b"".join(lines)
    call = b"QuantityEmitParts912(g,Tail(parts),index,aggregated)"
    if body.count(b"QuantityEmitParts912") != 1 or body.count(call) != 1:
        parser.error("expected exactly one recursive call with unchanged parameters and Tail(parts)")
    projection = b"SourceUnfold(result,parts) ==\n" + body.replace(call, b"result")
    if args.proof.read_bytes().count(projection) != 1:
        parser.error("one-step source projection mismatch")
    print("Section9 lines 5500–5506 match the one-step projection.")


if __name__ == "__main__":
    main()
