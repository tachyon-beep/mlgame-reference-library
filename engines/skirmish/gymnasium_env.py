"""Optional Gymnasium interface for a learner controlling one gang."""
import gymnasium as gym
import numpy as np
from gymnasium import spaces

from gym_env import ACTION_SLOTS, GangEnv


class GangActionSpace(spaces.Discrete):
    """Default random exploration samples a legal candidate at the current turn."""

    def __init__(self):
        super().__init__(ACTION_SLOTS)
        self.legal = None

    def sample(self, mask=None, probability=None):
        if mask is None and probability is None:
            mask = self.legal
        return super().sample(mask=mask, probability=probability)


class StandOffEnv(gym.Env):
    """One learner, one frozen opponent, one observation per gang decision."""

    metadata = {"render_modes": []}

    def __init__(self, *, opponent=None, side=0, arena="demo", max_decisions=None,
                 rules_version=3, opponent_weights=None, opponent_checkpoint=None, opponent_key=None):
        self.battle = GangEnv(opponent, side, arena, max_decisions, rules_version=rules_version,
                              opponent_weights=opponent_weights, opponent_checkpoint=opponent_checkpoint,
                              opponent_key=opponent_key)
        self.action_space = GangActionSpace()
        self.observation_space = spaces.Dict({
            "features": spaces.Box(-1.0, 1.0, (ACTION_SLOTS, len(self.battle.feature_names)), dtype=np.float32),
            "action_mask": spaces.MultiBinary(ACTION_SLOTS),
        })

    def _observation(self, observation):
        legal = np.asarray(observation["action_mask"], dtype=np.int8)
        self.action_space.legal = legal.copy()
        return {"features": np.asarray(observation["features"], dtype=np.float32), "action_mask": legal}

    @staticmethod
    def _info(info):
        # Gymnasium builds typed arrays for vector infos. Its per-key masks
        # represent missing outcomes in lanes where the battle is still live.
        return {key: value for key, value in info.items() if value is not None}

    def reset(self, *, seed=None, options=None):
        if isinstance(seed, np.integer):
            seed = int(seed)
        super().reset(seed=seed)
        match_seed = seed if seed is not None and seed < 2**53 else int(self.np_random.integers(2**53))
        layout_seed = options.get("layout_seed") if options else None
        if isinstance(layout_seed, np.integer):
            layout_seed = int(layout_seed)
        observation, info = self.battle.reset(seed=match_seed, layout_seed=layout_seed)
        return self._observation(observation), self._info(info)

    def step(self, action):
        if isinstance(action, np.integer):
            action = int(action)
        observation, reward, terminated, truncated, info = self.battle.step(action)
        return self._observation(observation), reward, terminated, truncated, self._info(info)


gym.register("Underhive/StandOff-v0", entry_point="gymnasium_env:StandOffEnv")
