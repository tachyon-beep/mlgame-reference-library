"""Check whether turning a whole arena creates different training decisions."""
import random
from unittest.mock import patch

from engine import Game, _arena, _fixed_terrain, generate_workshop
from policy import choose
from policy_packs import load_policies


def transformed_arena(name, turns, reflected):
    def transform(x, y):
        if reflected:
            x = -x
        for _ in range(turns):
            x, y = -y, x
        return x, y

    factory = generate_workshop if name.startswith("workshop-") else _fixed_terrain
    nodes, edges, pillars = factory(name)
    for node in nodes.values():
        node["x"], node["y"] = transform(node["x"], node["y"])
    pillars = [(*transform(x, y), radius) for x, y, radius in pillars]
    # Rebuild *all* distance, visibility, crawl and assistance tables using the
    # real v5 map compiler. Keep production terrain and its LRU cache untouched.
    target = "engine.generate_workshop" if name.startswith("workshop-") else "engine._fixed_terrain"
    with patch(target, return_value=(nodes, edges, pillars)):
        return _arena.__wrapped__(name, geometry_revision=2)


def run():
    names = ["demo", "foundry", "conduit", "switchyard"] + [f"workshop-v1-{306100+i}" for i in range(12)]
    models = load_policies(rules_version=5)
    pairs = decisions = 0
    for index, name in enumerate(names):
        original = Game(name, rules_version=5).map
        for reflected in (False, True):
            for turns in range(4):
                if not reflected and turns == 0:
                    continue
                rotated = transformed_arena(name, turns, reflected)
                for field in ("routes", "distances", "hit", "long_range", "crawl", "aid"):
                    if getattr(original, field) != getattr(rotated, field):
                        raise ValueError(f"{field} changed for {name}, rotation {turns}, reflection {reflected}")
                for side, opponent in enumerate(("rookie", "veteran")):
                    seed = 308000000 + 2*index + side
                    game = Game(name, seed, rules_version=5)
                    twin = Game(name, seed, rules_version=5)
                    twin.map = rotated
                    rngs = [random.Random(seed*8 + 1 + actor) for actor in (0, 1)]
                    while not game.done:
                        legal = game.legal_actions()
                        if legal != twin.legal_actions() or any(game.features(a) != twin.features(a) for a in legal):
                            raise ValueError(f"Legal action features changed at {seed}")
                        model = models[opponent if game.turn == side else "reference"]
                        action = choose(game, model, rngs[game.turn])
                        if game.step(action) != twin.step(action):
                            raise ValueError(f"Outcome changed at {seed}")
                        decisions += 1
                    if (twin.done, twin.winner, twin.reason) != (True, game.winner, game.reason):
                        raise ValueError(f"Terminal state changed at {seed}")
                    pairs += 1
    print(f"{len(names)} maps, 7 transforms each, {pairs} match pairs, {decisions} identical decisions")


if __name__ == "__main__":
    run()
