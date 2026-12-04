# Pig and Pepper on the same deal

At row III, the printed Door keeps A open at all three stages. The experiment keeps B open at *Have the Last Word*. The first two stages still ask for Nerve 3, then Tall 2 + Lessons 1. The last stage changes from Small 3 to Tall 2 + Nerve 1.

## The deal

Seed 24 was the first positive seed with *Pig and Pepper* at the front of the Hall. The two synthetic seats played the opening and the early Chapters with the printed Door. We admitted it when offered, steered Alice to other Doors until row III, then copied the position before she chose her visitors. Both copies had the same hands, deck order, board, resources and 134 prior choices. The usual Alice policy preferred *The Mock Turtle’s Story* in both copies. We directed her to visit *Pig and Pepper* to test play inside it.

This was Chapter 4. Alice led 5–3 and had 12 Comfits to Wonderland’s 6. The March Hare, the Cook and the Duchess were face up at the Door. Alice Out of Patience had 1 Composure. The other five Alices had 3 each. Alice had no set-out item or waiting Companion to carry, and no Retort in hand that answered these three pieces. Both seats acted from their own views. The variant used the December 2 stock in memory.

## Who objected

| Stage | Printed ending | Changed ending |
| --- | --- | --- |
| Find the Way In | The March Hare insisted on Manners. Alice let Manners pass. | Same play. |
| Make Sense of It | The Duchess raised Lessons to 2. Curious Alice put her foot down to meet it, with Nine Feet High supplying Tall. | The Cook took a Comfit. Alice at Her Lessons supplied Lessons and Nine Feet High supplied Tall. |
| Have the Last Word | Wonderland passed. Nobody in the party had Small. Alice let Small pass. | The Duchess added Lessons 1 to Tall 2 + Nerve 1. The two contributors covered Tall and Lessons. Alice let Nerve pass. |

The automatic seats muddled through in three Beats both ways, giving Wonderland two concession points. The changed route brought Alice at Her Lessons into the party in place of Curious Alice. Nine Feet High and Out of Patience went in both versions.

We then swapped the Cook and the Duchess on the changed route. Wonderland spent the same three Objections and paid the same costs. The Duchess raised Lessons on the middle stage, which Alice at Her Lessons could already cover. At the finish the Cook took a Comfit, Alice at Her Lessons put her foot down for Tall 2 and Nine Feet High supplied Nerve 1. Wonderland earned just the one concession point from the March Hare at the entrance.

## Who Alice saved

For a second pair, Alice took Alice at Her Lessons, Nine Feet High and Out of Patience in both versions. Wonderland used its usual policy. Alice used spare Beats to retry after an Objection. Both replays made the same choices and payments through Beat 3.

| Beat | Printed ending | Changed ending |
| --- | --- | --- |
| 1 | Alice at Her Lessons led into the March Hare. Alice spent only the lead’s Composure, kept the stage open and saved Out of Patience. | Same play. |
| 2 | The Cook took a Comfit. Out of Patience put her foot down for Nerve 3 and cleared the entrance alone. | Same play. |
| 3 | Wonderland passed. Nine Feet High supplied Tall 2. Alice at Her Lessons supplied Lessons 2 and had 1 Composure left. | Same play. |
| 4 | Wonderland passed. This party had no Small. Alice let Small pass and muddled through. | Nine Feet High led. The Duchess added Lessons 1. Alice spent only Nine Feet High’s Composure and kept the stage open. |
| 5 | Visit over. | The Duchess had been used. Alice at Her Lessons spent her last Composure and put her foot down for Tall 2. Nine Feet High supplied Nerve 1. Alice kept her head and earned the Door’s 2 points. |

The timing of the Duchess’s Objection was worth a point against the automatic Alice. The planned retries show why Alice might save the last point of Composure on a particular visitor. This was one directed visit against a heuristic opponent. Other deals, kit and defensive choices could give different results.

## Replay the five visits

From the repository root, the following command checks the catalogue, the common starting state and each final state. The [command record](pig-and-pepper-seed-24.json) includes the seed, seat choices, route, visit outcome and scoring for each replay.

```sh
SENTENCE_FIRST_EDITION=0001.20261202T1153Z python3 - <<'PY'
import copy
import json
from pathlib import Path
from unittest.mock import patch

from webgame import catalog, engine, lifecycle

record = json.loads(Path("webgame/study/pig-and-pepper-seed-24.json").read_text())
assert (catalog.EDITION, catalog.CONTENT_HASH) == (record["edition"], record["stock_sha256"])
start = lifecycle.new_game(record["seed"])
for seat, action in record["setup"]:
    engine.advance(start, seat, action)
assert engine.digest(start) == record["fork_sha256"]

for visit in record["visits"]:
    state = copy.deepcopy(start)
    events = []
    with patch.dict(catalog.DOORS["D10"], tight_pattern=list(visit["route"])):
        for seat, action in visit["commands"]:
            events.extend(engine.advance(state, seat, action))
    result = {
        "outcome": next(e["data"]["reason"] for e in events if e["kind"] == "visit_end"),
        "beats": sum(e["kind"] == "declared" for e in events),
        "alice_clean_points": sum(e["data"]["points"] for e in events if e["kind"] == "clean_award"),
        "wonderland_concession_points": sum(e["data"]["points"] for e in events if e["kind"] == "let_it_pass"),
    }
    assert result == visit["expected"] and engine.digest(state) == visit["end_sha256"]
    print(visit["name"], result)
PY
```
