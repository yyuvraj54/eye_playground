from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.eye_state import EyeState


# ── math primitives ───────────────────────────────────────────────────────────

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_in(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 2


EASINGS = {
    "linear":      lambda t: max(0.0, min(1.0, t)),
    "ease_in_out": ease_in_out,
    "ease_in":     ease_in,
    "ease_out":    ease_out,
}


# ── state interpolation ───────────────────────────────────────────────────────

def interpolate_state(
    s1: "EyeState",
    s2: "EyeState",
    t: float,
    easing: str = "ease_in_out",
) -> "EyeState":
    """
    Return a new EyeState interpolated between s1 and s2.
    t = 0.0 → s1 exactly,  t = 1.0 → s2 exactly.
    """
    from core.eye_state import EyeState   # late import avoids circular deps

    fn = EASINGS.get(easing, ease_in_out)
    e  = fn(t)

    kwargs = {
        attr: lerp(getattr(s1, attr), getattr(s2, attr), e)
        for attr, *_ in EyeState.FIELDS
    }
    return EyeState(**kwargs)