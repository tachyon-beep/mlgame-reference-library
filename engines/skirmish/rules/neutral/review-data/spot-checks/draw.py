"""Reproduce an independent reviewer's page and paragraph draws for this PDF revision."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import secrets


SOURCE_SHA256 = "2a2a744a87c8b13fec9d359664574fb602bcbfc8c818016d5d916b8692f94d78"
ROOT = Path(__file__).resolve().parents[2]


def draw(seed, unit_counts):
    rng = random.Random(seed)
    pages = rng.sample(range(1, 491), 18)
    paragraph_pages = pages[6:]
    if not set(unit_counts) <= set(paragraph_pages):
        raise ValueError("Supply paragraph counts only for the drawn paragraph pages")
    paragraphs = []
    for page in paragraph_pages:
        item = {"page": page}
        if page in unit_counts:
            count = unit_counts[page]
            if count < 0:
                raise ValueError("A count cannot be negative")
            local = random.Random(f"{seed}:paragraph:{page}")
            item.update(unit_count=count, selected_unit=local.randrange(1, count + 1) if count else None)
        paragraphs.append(item)
    return {"seed": seed, "source_sha256": SOURCE_SHA256, "full_pages": pages[:6], "paragraphs": paragraphs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, help="Use the recorded decimal seed to reproduce a draw")
    parser.add_argument("--units", action="append", default=[], metavar="PAGE=COUNT")
    options = parser.parse_args()
    if hashlib.sha256((ROOT.parent / "necromunda_Official-Rules.pdf").read_bytes()).hexdigest() != SOURCE_SHA256:
        parser.exit(1, "The PDF revision differs from the review source.\n")
    counts = {}
    for argument in options.units:
        page, count = map(int, argument.split("="))
        if page in counts:
            parser.error("Each page needs a single unit count")
        counts[page] = count
    seed = secrets.randbits(128) if options.seed is None else options.seed
    print(json.dumps(draw(seed, counts), indent=2))


if __name__ == "__main__":
    main()
