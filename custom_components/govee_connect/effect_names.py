"""Shared effect-name normalisation (single source of truth).

Dependency-light on purpose: the effect selector, the routing
state projection and the LAN light all need the exact same
clear/off sentinel semantics, but the selector imports the effect
compiler/catalogue machinery that the routing module must not
pull in.  Keeping the normalisation here -- stdlib only -- means
an accepted alias can never drift between the path that applies
an effect and the path that classifies it as scene or static.
"""

from __future__ import annotations

from typing import Any

# The local effect selector's clear/off sentinel: an effect
# operation or report carrying this value (in any accepted alias)
# means "clear the effect, repaint static colour" -- the opposite
# of selecting a scene.
EFFECT_OFF = "off"

_EFFECT_QUOTE_CHARS = "\"'“”‘’"


def normalise_effect_name(effect_name: Any) -> str | None:
    """Normalise an effect name for comparison.

    Strips surrounding whitespace and quote characters (straight
    or curly), collapses internal whitespace runs to one space
    and case-folds.  A non-string value is no name at all and
    normalises to ``None``; an empty/whitespace-only string
    normalises to ``""``.
    """
    if not isinstance(effect_name, str):
        return None
    stripped = effect_name.strip().strip(_EFFECT_QUOTE_CHARS).strip()
    return " ".join(stripped.split()).casefold()


def is_effect_off(effect_name: Any) -> bool:
    """True only for the clear/off sentinel, in any accepted alias."""
    return normalise_effect_name(effect_name) == EFFECT_OFF


def effect_value_mode(effect_name: Any) -> str | None:
    """Active mode an effect value means: clear -> ``"static"``, a
    named effect/scene/music/video/custom -> ``"scene"``
    (non-static), an empty/non-string value -> no mode evidence
    at all (``None``)."""
    normalised = normalise_effect_name(effect_name)
    if not normalised:
        return None
    return "static" if normalised == EFFECT_OFF else "scene"


__all__ = [
    "EFFECT_OFF",
    "effect_value_mode",
    "is_effect_off",
    "normalise_effect_name",
]
