"""Rebuild the December 2 playtest catalogue from the Beat stock and revised sheets."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "webgame" / "data"
VERSION = "0001.20261202T1153Z"


def main():
    baseline = STOCK / "stock-0001.20261130T2250Z.json"
    stock = json.loads(baseline.read_text())
    stock["alice"] = VERSION
    manuscript = (
        ROOT / "alice/manual" / f"Sentence-First-Manual-{VERSION}.md"
    ).read_text()
    sheets = manuscript.split("## Page 68\n", 1)[1]

    for uid in ("c03-6", "c07-1", "c07-2", "c08-7"):
        card = stock["cards"][uid]
        copies = re.findall(
            r"^##### " + re.escape(card["name"]) + r"\n\n([^\n]+)", sheets, re.MULTILINE
        )
        (text,) = set(copies)
        card["text"] = text

    doors = stock["doors"]
    for uid in ("D26", "D27"):
        section = re.search(
            r"^" + uid + r" · [^\n]+ · ♥ from (III)\n\n##### .+?^Sentence ([^\n]+)",
            sheets,
            re.DOTALL | re.MULTILINE,
        )
        doors[uid]["heart_from"], doors[uid]["outcomes"]["Sentenced"] = section.groups()
    doors["D25"]["name"] = "’Tis the Voice of the Lobster"
    doors["D07"]["entry"] = doors["D07"]["entry"].replace("”Who", "“Who")
    doors["D12"]["outcomes"]["Kept Her Head"] = doors["D12"]["outcomes"][
        "Kept Her Head"
    ].replace("”Where", "“Where")
    for uid in ("D02", "D16"):
        doors[uid]["panel"] = doors[uid]["panel"].replace("II-IV", "II–IV")
    (STOCK / f"stock-{VERSION}.json").write_text(
        json.dumps(stock, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
