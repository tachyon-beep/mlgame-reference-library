"""Replay selected ledger entries through the public spectator and replay verifier."""
import argparse
import json
from pathlib import Path

from demo import Match, lineup_for, verify_replay
from experiments.challenger import digest
from spectator_policies import local_checkpoint


def verify(output):
    evaluation = json.loads((output / "evaluation.json").read_text())
    pack = output / "candidate.json"
    _, descriptor = local_checkpoint(pack, None, 5)
    assert descriptor["checkpoint"] == evaluation["checkpoint"]
    assert digest(pack) == evaluation["checkpoint"]["file_sha256"]
    models, catalog = lineup_for(5, "tiers", pack)
    checks = decisions = 0
    fixtures = [("demo", "demo", 3970000000, 1024),
                ("workshop", "workshop-v2-39673000", 3971000000, 16),
                ("workshop", "workshop-v2-39673023", 3971002300, 16)]
    for bank, arena, first, count in fixtures:
        for i in (0, count-1):
            for side in (0, 1):
                for name in ("candidate", "veteran"):
                    key = catalog["local_opponent"] if name == "candidate" else name
                    battle = Match(key, first+i, models, arena, reference_side=1-side, rules_version=5)
                    while not battle.game.done:
                        battle.advance(None)
                    end = verify_replay(battle.replay())
                    assert end.snapshot() == battle.game.snapshot()
                    result = "D" if end.winner is None else "W" if end.winner == side else "L"
                    assert evaluation["outcomes"][bank][arena][name][2*i+side] == result
                    decisions += len(battle.history)
                    checks += 1
    print(f"{checks} complete spectator games and exported replays matched, {decisions} decisions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("results"))
    verify(parser.parse_args().output)
