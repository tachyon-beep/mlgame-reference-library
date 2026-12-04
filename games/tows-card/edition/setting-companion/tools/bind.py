#!/usr/bin/env python3
"""Bind the card guide with selected passages from its parent World Guide."""
import sys
from pathlib import Path

here = Path(__file__).resolve().parents[1]
world = (here.parents[3] / "settings/bellweather-basin/setting-bible.md").read_text()
game = (here / "card-game-chapter.md").read_text()

# Use the shared account of the four towns, the letter and the returning station,
# then introduce the crew a player will actually take into the studio.
premise = world[world.index("**The setting.**"):world.index("**Why that is a problem.**")]
crew = world[world.index("## 4. The six friends"):world.index("## 5. The Basin")].replace(
    "## 4. The six friends", "## The six friends", 1
)
credits = world[world.index("### Credits"):]
intro, chapters = game.split("## What the setting becomes at the table", 1)
Path(sys.argv[1]).write_text(
    intro + premise + crew + "## What the setting becomes at the table" + chapters + "\n" + credits
)
