"""Package the proofed PDFs and offline team-construction files together."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from build import HERE
from library_guide import GUIDE, render_guide
from print_book import pdf_digest, verify_proof


def bundle(target):
    contents = {}
    records = {}
    for name in ("skirmish", "timing-and-commitment", "sample-factions"):
        directory = HERE / name
        proof = directory / "proof.json"
        record = json.loads(proof.read_text())
        pdf = directory / record["pdf"]
        records[name] = verify_proof(pdf)
        for path in (pdf, proof):
            contents[path.relative_to(HERE).as_posix()] = path
        if name == "sample-factions":
            catalogue = directory / record["team_catalogue"]["file"]
            if pdf_digest(catalogue) != record["team_catalogue"]["sha256"]:
                raise ValueError("Team catalogue differs from the published proof")
            for path in (catalogue, directory / "team_builder.py"):
                contents[path.relative_to(HERE).as_posix()] = path
    core = records["skirmish"]
    for citation, edition_field in ((records["sample-factions"]["cited_skirmish"], "text_edition"),
                                    (records["timing-and-commitment"]["cited_volume"], "cited_edition")):
        if (citation[edition_field], citation["pdf_sha256"]) != (core["text_edition"], core["pdf_sha256"]):
            raise ValueError("Companion citations require the same Skirmish edition and PDF as the bundle")

    with TemporaryDirectory(dir=target.parent) as temp:
        guide = render_guide(Path(temp), records)
        contents[GUIDE] = guide
        archive = Path(temp) / target.name
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as output:
            for name, path in contents.items():
                output.write(path, name)
        with ZipFile(archive) as output:
            for name, path in contents.items():
                with output.open(name) as member:
                    if hashlib.file_digest(member, "sha256").hexdigest() != pdf_digest(path):
                        raise ValueError(f"Archive member differs: {path.name}")
        archive.replace(target)
        guide.replace(HERE / GUIDE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    bundle(parser.parse_args().zip)
