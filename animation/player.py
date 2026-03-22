from __future__ import annotations
import time
from typing import Optional

from core.eye_state import EyeState
from core.interpolation import interpolate_state
from animation.keyframe_store import KeyframeStore


class AnimationPlayer:
    """
    Drives playback of a KeyframeStore.

    Usage
    -----
    player = AnimationPlayer(store)
    player.play()

    # call every frame from your GUI loop:
    state = player.tick()          # returns current interpolated EyeState
    player.stop()

    # or jump to a specific time without playing:
    state = player.scrub(2.5)
    """

    def __init__(self, store: KeyframeStore) -> None:
        self._store           = store
        self._playing         = False
        self._current_t       = 0.0
        self._wall_start      = 0.0
        self._easing          = "ease_in_out"

    # ── control ───────────────────────────────────────────────────────────────

    def play(self, from_t: float = 0.0) -> None:
        self._current_t  = from_t
        self._wall_start = time.time() - from_t
        self._playing    = True

    def stop(self) -> None:
        self._playing = False

    @property
    def is_playing(self) -> bool:
        return self._playing

    @property
    def current_t(self) -> float:
        return self._current_t

    # ── per-frame update ──────────────────────────────────────────────────────

    def tick(self) -> Optional[EyeState]:
        """
        Advance internal clock (only when playing) and return the
        interpolated EyeState for the current moment.
        Returns None when there are fewer than 2 keyframes.
        """
        if len(self._store) < 2:
            return None

        if self._playing:
            elapsed = time.time() - self._wall_start
            total   = self._store.max_time()
            self._current_t = elapsed % (total + 0.001)

        return self.scrub(self._current_t)

    # ── direct scrub ─────────────────────────────────────────────────────────

    def scrub(self, t: float) -> Optional[EyeState]:
        """
        Return the interpolated EyeState at absolute time *t*.
        Also updates internal current_t.
        """
        self._current_t = t
        pairs = self._store.get_sorted()
        if not pairs:
            return None
        if len(pairs) == 1:
            return pairs[0][1].copy()

        times = [p[0] for p in pairs]

        if t <= times[0]:
            return pairs[0][1].copy()
        if t >= times[-1]:
            return pairs[-1][1].copy()

        for i in range(len(pairs) - 1):
            t0, s0 = pairs[i]
            t1, s1 = pairs[i + 1]
            if t0 <= t <= t1:
                frac = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
                return interpolate_state(s0, s1, frac, self._easing)

        return pairs[-1][1].copy()

    # ── config ────────────────────────────────────────────────────────────────

    def set_easing(self, easing: str) -> None:
        self._easing = easing

    def seek(self, t: float) -> None:
        """Jump playhead to t (without starting playback)."""
        self._current_t  = t
        self._wall_start = time.time() - t