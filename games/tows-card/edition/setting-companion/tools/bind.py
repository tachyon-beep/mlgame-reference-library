#!/usr/bin/env python3
"""Assemble the card game's companion volume: the Bellweather Basin setting bible
with the card-game chapter bound in as chapter 9. There is one setting manuscript;
this file only joins it to the chapter. Usage: bind.py OUT.md, then prep.py and md2book.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BIBLE = HERE.parents[3] / "settings/bellweather-basin/setting-bible.md"
CHAPTER = HERE / "card-game-chapter.md"

bible = BIBLE.read_text()
lines = []
for line in CHAPTER.read_text().split("\n"):
    if line.startswith("# "):
        line = "## 9. The card game"
    elif line.startswith("#"):
        line = "#" + line
    lines.append(line)
at = bible.index("### Credits")
Path(sys.argv[1]).write_text(bible[:at] + "\n".join(lines) + "\n\n" + bible[at:])
