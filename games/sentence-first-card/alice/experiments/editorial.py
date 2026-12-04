"""Build the illustrated editorial playtest release from the issued three-card experiment."""

import argparse
import hashlib
import io
import json
from datetime import datetime
from html import escape
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pymupdf

from alice.build import AIDS, BOOK, SHEETS
from webgame.build_stock import cards, read_door

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERSION = "0001.20261130T1200Z"
SOURCE = "0001.20261130T0820Z"
SPEC = json.loads((HERE / "stock-edits.json").read_text())
SOURCE_DIGEST = "55eadbb01ab49c8ef98e436d12d4f1024f1d2b1b190b9bbc2b02b304e2efdb22"
SOURCE_STOCK = "7ed2599ce8ef2b908a10837a74c9455c64174ff7c5111dbc0478f12276ea9b6e"
RELEASES = ROOT / "releases"
SOURCE_PACK = RELEASES / f"Sentence-First-Playtest-Pack-{SOURCE}.zip"
PACK = RELEASES / f"Sentence-First-Playtest-Pack-{VERSION}.zip"
MANUAL = RELEASES / f"Sentence-First-Manual-{VERSION}.pdf"
DATA = ROOT / "webgame/data"
OFFICERS = "The Officers of the Court"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(path, expected):
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"Unexpected input digest for {path}")
    return data


def source_files():
    with ZipFile(io.BytesIO(checked(SOURCE_PACK, SOURCE_DIGEST))) as z:
        return {k: z.read(k) for k in (BOOK, SHEETS, *AIDS)}


def reference_book():
    from .editorial_pages import revise

    return revise(source_files()[BOOK], book=True)


def read_stock(reference):
    """Read the new print, allowing exactly two changes of rules text."""
    prior = json.loads(checked(DATA / f"stock-{SOURCE}.json", SOURCE_STOCK))
    with pymupdf.open(stream=reference) as doc:
        deck, aspects, profiles = cards(doc)
        doors = {d["id"]: d for d in (read_door(doc, i) for i in range(33))}
    revised = dict(
        alice=VERSION,
        docket=prior["docket"],
        cards=deck,
        aspects=aspects,
        profiles=profiles,
        doors=doors,
    )
    prior["alice"] = VERSION
    for before, after, key in (
        (prior["cards"]["c08-7"], deck["c08-7"], "text"),
        (
            prior["profiles"][OFFICERS]["fields"],
            profiles[OFFICERS]["fields"],
            "Objection",
        ),
    ):
        if before[key] == after[key]:
            raise ValueError(f"Missing revised {key} on printed component")
        before[key] = after[key]
    if revised != prior:
        raise ValueError("Printed stock differs beyond the two approved wording edits")
    return revised


def updated_aid(name, data, stock):
    text = data.decode().replace(SOURCE, VERSION)
    if name == "Large-Type-Table-Reference.html":
        substitutions = [
            (
                escape(SPEC["cards"]["c08-7"]["text"]),
                escape(stock["cards"]["c08-7"]["text"]),
            ),
            (
                "If Overruled still applies, end the attempt with all costs paid. Overruled! can cause this ending on a last-stage Try at an active heart Door (p. 33).",
                "If Overruled! survived the Retort, check the Door’s heart after payment Pet Peeves. If the heart is still active, end this Try before Speaking Up from contributions, the check or Let It Pass. The Minute and costs stand. If the heart is dormant, continue the Try (p. 33).",
            ),
            (
                "A second visitor may pay 1 Composure for one positive match.",
                "One other visiting Alice may spend 1 of her own Composure for one positive match.",
            ),
        ]
        for old, new in substitutions:
            if text.count(old) != 1:
                raise ValueError(f"Cannot locate reference wording: {old}")
            text = text.replace(old, new)
    elif name == "attempt-strip.html":
        old = "If Overruled still applies, keep costs paid and go to closing."
        if text.count(old) != 1:
            raise ValueError("Cannot locate Overruled! on the attempt strip")
        text = text.replace(
            old,
            "If Overruled! survived the Retort and the heart is still active after payment Pet Peeves, keep the Minute and costs and go to closing. Otherwise continue the Try.",
        )
    return text.encode()


def build(browser, no_sandbox):
    from .editorial_pages import revise

    source = source_files()
    reference = revise(source[BOOK], book=True)
    stock = read_stock(reference)
    digital = (json.dumps(stock, ensure_ascii=False, indent=2) + "\n").encode()
    with TemporaryDirectory(dir=RELEASES) as scratch:
        tmp = Path(scratch)
        raw = tmp / "reference.pdf"
        raw.write_bytes(reference)
        manual = tmp / MANUAL.name
        command = [
            sys.executable,
            "-m",
            "alice.manual.build",
            "--reference",
            str(raw),
            "--output",
            str(manual),
        ]
        if browser:
            command.extend(["--chromium", browser])
        if no_sandbox:
            command.append("--no-sandbox")
        subprocess.run(command, cwd=ROOT, check=True)
        subprocess.run(
            [
                sys.executable,
                "-m",
                "alice.manual.verify",
                str(manual),
                "--reference",
                str(raw),
            ],
            cwd=ROOT,
            check=True,
        )
        files = {BOOK: manual.read_bytes(), SHEETS: revise(source[SHEETS], book=False)}
        files.update({name: updated_aid(name, source[name], stock) for name in AIDS})
        files["READ-ME.md"] = (HERE / "editorial-readme.md").read_bytes()
        files["PLAYTEST-NOTES.md"] = (HERE / "playtest-notes.md").read_bytes()
        manifest = dict(
            alice=VERSION,
            manual=VERSION,
            docket=SPEC["docket"],
            control_alice=SPEC["control"],
            source_alice=SOURCE,
            source_pack_sha256=SOURCE_DIGEST,
            docket_sha256=SPEC["docket_sha256"],
            stock_sha256=digest(digital),
            variant="emmy-stock-experiments",
            sha256={k: digest(v) for k, v in files.items()},
        )
        files["MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
        stamp = datetime.strptime(VERSION[5:], "%Y%m%dT%H%MZ").timetuple()[:6]
        with ZipFile(tmp / PACK.name, "w") as output:
            for name, data in files.items():
                member = ZipInfo(name, stamp)
                member.external_attr = 0o100644 << 16
                output.writestr(member, data, compress_type=ZIP_DEFLATED)
        stock_path = DATA / f"stock-{VERSION}.json"
        (tmp / stock_path.name).write_bytes(digital)
        for target in (stock_path, MANUAL, PACK):
            (tmp / target.name).replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference", type=Path, help="Write just the revised 94-page reference"
    )
    parser.add_argument("--chromium")
    parser.add_argument("--no-sandbox", action="store_true")
    args = parser.parse_args()
    if args.reference:
        args.reference.write_bytes(reference_book())
    else:
        build(args.chromium, args.no_sandbox)


if __name__ == "__main__":
    main()
