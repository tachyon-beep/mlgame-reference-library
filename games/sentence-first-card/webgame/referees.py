"""Resolve only the supported referee builds for the process's pinned Alice stock."""

from . import engine
from .catalog import EXPERIMENTAL
from .legacy import engine as legacy

# The historical control table continues to start control games.
DEFAULT = engine if EXPERIMENTAL else legacy


def for_build(build):
    if build == engine.BUILD:
        return engine
    if build == legacy.BUILD:
        return legacy
    raise ValueError("Use the checkout pinned by this match.")
