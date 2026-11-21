"""Single-gang training environment with a fixed opponent and padded action features."""
import math
import random
from numbers import Real

from engine import CYLINDER_LOS_RULES_VERSION, RULES_VERSION, Game, feature_names
from policy import choose
from policy_packs import load_policies
from spectator_policies import local_checkpoint, sampler
from workshop import workshop_seed


# Two fighters can each move to at most every other node on a current map, plus
# hold, aim and up to two shots. The remaining slots are masked out.
ACTION_SLOTS = 48


def action_observation(game):
    """Build the public learner observation at the game's current decision."""
    legal = game.legal_actions()
    if len(legal) > ACTION_SLOTS:
        raise RuntimeError("Arena exceeds the number of supported action slots")
    rows = [game.features(action) for action in legal]
    padding = ACTION_SLOTS - len(legal)
    rows.extend([[0.0] * len(game.feature_names) for _ in range(padding)])
    return {"features": rows, "action_mask": [1] * len(legal) + [0] * padding}


class GangEnv:
    """A standard-library reset/step interface. The learner controls one gang.

    Legal action slots are local to each observation. Score each feature row
    with a shared model and mask out padding before sampling an index. Set
    rules_version to opt into a staged rule set. Supply opponent_weights in
    env.feature_names order for a custom opponent (including historical rules).
    A local trainer pack can instead be selected with opponent_checkpoint and
    its optional opponent_key. Loading a Gym actor requires NumPy.
    """

    def __init__(self, opponent=None, side=0, arena="demo", max_decisions=None, *,
                 rules_version=RULES_VERSION, opponent_weights=None, opponent_checkpoint=None,
                 opponent_key=None):
        if type(side) is not int or side not in (0, 1):
            raise ValueError("side must be 0 or 1")
        if max_decisions is not None and (type(max_decisions) is not int or max_decisions < 1):
            raise ValueError("max_decisions must be a positive integer")
        self.rules_version = rules_version
        self.feature_names = feature_names(rules_version)
        self.checkpoint = None
        if opponent_key is not None and opponent_checkpoint is None:
            raise ValueError("Supply opponent_checkpoint when selecting an opponent_key")
        if opponent_checkpoint is not None:
            if opponent is not None or opponent_weights is not None:
                raise ValueError("Choose one opponent source: checkpoint, named opponent or weights")
            self.model, entry = local_checkpoint(opponent_checkpoint, opponent_key, rules_version,
                                                 key_option="opponent_key")
            opponent = entry["id"]
            self.opponent_source = "local_checkpoint"
            self.checkpoint = entry["checkpoint"]
        elif opponent_weights is None:
            opponent = "veteran" if opponent is None else opponent
            if rules_version < 3:
                raise ValueError(f"Supply opponent_weights in feature_names({rules_version}) order for this rules version")
            try:
                models = load_policies(rules_version=rules_version)
                if rules_version == 5 and opponent not in models:
                    from calibrated_lineup import ADDITIONAL_CHECKPOINTS, load_lineup
                    if opponent in ADDITIONAL_CHECKPOINTS:
                        models, _ = load_lineup()
                    elif isinstance(opponent, str) and opponent.startswith("scale_"):
                        from scale_lineup import load_lineup as load_scales
                        models, _ = load_scales()
            except FileNotFoundError as exc:
                raise ValueError(f"Missing checkpoint for rules v{rules_version}. "
                                 f"Supply opponent_weights in feature_names({rules_version}) order") from exc
            if opponent not in models:
                raise ValueError(f"Unknown opponent {opponent!r}")
            self.model = models[opponent]
            self.opponent_source = "checkpoint"
        else:
            self.model = self._supplied_weights(opponent_weights)
            self.opponent_source = "supplied"
        self.opponent = "veteran" if opponent is None else opponent
        self.side = side
        if isinstance(arena, str):
            self.arena_pool = ()
            self.arena = arena
        elif isinstance(arena, (tuple, list)) and arena and all(isinstance(name, str) and name for name in arena):
            self.arena_pool = tuple(arena)
            for name in dict.fromkeys(self.arena_pool):
                if name.startswith("workshop-") and rules_version >= CYLINDER_LOS_RULES_VERSION:
                    workshop_seed(name)
                else:
                    try:
                        Game(name, seed=0, rules_version=rules_version)
                    except KeyError as error:
                        raise ValueError(f"Unknown arena in training pool: {name!r}") from error
            self.arena = self.arena_pool[0]
        else:
            raise ValueError("Choose an arena name or a nonempty list of arena names")
        self.max_decisions = max_decisions
        self.cut = False
        self.game = None

    def _supplied_weights(self, weights):
        """Take a private, finite copy in this environment's feature order."""
        try:
            weights = tuple(weights)
            if len(weights) != len(self.feature_names) or any(
                    isinstance(x, bool) or not isinstance(x, Real) or not math.isfinite(x) for x in weights):
                raise ValueError
            return tuple(float(x) for x in weights)
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"Expected {len(self.feature_names)} finite numeric opponent weights "
                             f"in feature_names({self.rules_version}) order") from exc

    def _opponent_turns(self):
        events = []
        while not self.game.done and self.game.turn != self.side:
            if hasattr(self.model, "decision"):
                action, _ = self.model.decision(self.game, self.opponent_rng)
            else:
                action = choose(self.game, self.model, self.opponent_rng)
            events.append(self.game.step(action))
        return events

    def _info(self, events):
        info = {"seed": self.seed, "arena": self.arena, "side": self.side, "opponent": self.opponent,
                "rules_version": self.rules_version, "opponent_source": self.opponent_source,
                "actions": self.game.legal_actions(), "events": events, "round": self.game.round,
                "winner": self.game.winner, "reason": "training_cutoff" if self.cut else self.game.reason,
                "learner_decisions": self.decisions}
        if self.arena_pool:
            info["layout_seed"] = self.layout_seed
        if self.checkpoint is not None:
            info["checkpoint"] = self.checkpoint.copy()
        return info

    def reset(self, *, seed=None, layout_seed=None):
        if seed is not None and (type(seed) is not int or not 0 <= seed < 2**53):
            raise ValueError("seed must be a nonnegative safe integer")
        if layout_seed is not None:
            if not self.arena_pool:
                raise ValueError("Supply an arena pool when selecting a layout seed")
            if type(layout_seed) is not int or not 0 <= layout_seed < 2**53:
                raise ValueError("layout_seed must be a nonnegative safe integer")
        self.seed = random.SystemRandom().getrandbits(48) if seed is None else seed
        if self.arena_pool:
            self.layout_seed = self.seed if layout_seed is None else layout_seed
            # Separate stream from deployment, priority, combat and both policies.
            self.arena = random.Random(f"stand-off-layout-v1/{self.layout_seed}").choice(self.arena_pool)
        self.game = Game(self.arena, self.seed, rules_version=self.rules_version)
        self.cut = False
        self.decisions = 0
        self.opponent_rng = sampler(self.model, self.seed, 1 - self.side)
        events = self._opponent_turns()
        return action_observation(self.game), self._info(events)

    def step(self, slot):
        if self.game is None or self.game.done or self.cut:
            raise RuntimeError("Reset the environment before taking another step")
        actions = self.game.legal_actions()
        if type(slot) is not int or not 0 <= slot < len(actions):
            raise ValueError("Choose a legal action slot from the current observation")
        events = [self.game.step(actions[slot])]
        self.decisions += 1
        events.extend(self._opponent_turns())
        # The 18-round draw is a scored result in this game. Only an external
        # training cutoff leaves a real next decision from which to bootstrap.
        self.cut = not self.game.done and self.decisions == self.max_decisions
        reward = 0
        if self.game.done and self.game.winner is not None:
            reward = 1 if self.game.winner == self.side else -1
        return action_observation(self.game), reward, self.game.done, self.cut, self._info(events)
