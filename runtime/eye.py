from __future__ import annotations
from typing import Optional, Callable

from core.eye_state import EyeState
from animation.keyframe_store import KeyframeStore
from animation.player import AnimationPlayer
from animation.exporter import load_json


class EYE:
    """
    Production runtime class.  No GUI dependency — import this in your
    game / robot / display loop.

    Typical usage
    -------------
    eye = EYE(eye_id="left")
    eye.load_anim("left_eye.eyeanim.json")

    # in your render loop (call ~30 fps):
    dt = clock.tick() / 1000.0
    eye.tick(dt)
    state = eye.get_state()
    # → use state.x, state.y, state.width, state.height, state.radius …

    # override emotion at runtime:
    eye.set_emotion("happy")    # future extension hook
    """

    def __init__(
        self,
        eye_id:  str   = "left",
        config:  Optional[EyeState] = None,
        on_loop: Optional[Callable[[], None]] = None,
    ) -> None:
        """
        Parameters
        ----------
        eye_id  : identifier string (e.g. "left", "right")
        config  : optional initial EyeState (used when no anim file loaded)
        on_loop : optional callback fired each time the animation loops
        """
        self.eye_id   = eye_id
        self._config  = config or EyeState()
        self._on_loop = on_loop

        self._store:  KeyframeStore   = KeyframeStore()
        self._player: AnimationPlayer = AnimationPlayer(self._store)
        self._state:  EyeState        = self._config.copy()
        self._meta:   dict            = {}

        self._elapsed = 0.0
        self._loaded  = False

    # ── loading ───────────────────────────────────────────────────────────────

    def load_anim(self, path: str) -> None:
        """Load a .eyeanim.json file and start playback immediately."""
        self._store, self._meta = load_json(path)
        self._player = AnimationPlayer(self._store)
        self._elapsed = 0.0
        self._loaded  = True
        self.play()

    # ── control ───────────────────────────────────────────────────────────────

    def play(self) -> None:
        self._player.play(from_t=0.0)

    def stop(self) -> None:
        self._player.stop()

    def reset(self) -> None:
        self._elapsed = 0.0
        self._player.seek(0.0)
        self._player.play(from_t=0.0)

    def seek(self, t: float) -> None:
        self._player.seek(t)

    # ── per-frame update ──────────────────────────────────────────────────────

    def tick(self, dt: float = 0.033) -> EyeState:
        """
        Advance the animation by *dt* seconds and return the current state.
        Call this once per render frame.

        If no animation is loaded, returns the static config state.
        """
        if not self._loaded or len(self._store) < 2:
            return self._state

        prev_t = self._player.current_t
        s = self._player.tick()

        # detect loop wrap
        if self._on_loop and self._player.current_t < prev_t:
            self._on_loop()

        if s is not None:
            self._state = s

        return self._state

    # ── state access ──────────────────────────────────────────────────────────

    def get_state(self) -> EyeState:
        """Return the current interpolated EyeState (read-only copy)."""
        return self._state.copy()

    def current_time(self) -> float:
        return self._player.current_t

    def duration(self) -> float:
        return self._store.max_time()

    def is_playing(self) -> bool:
        return self._player.is_playing

    # ── runtime overrides ─────────────────────────────────────────────────────

    def set_emotion(self, emotion: str) -> None:
        """
        Hook for future emotion system.
        Currently a no-op — extend this to blend emotion keyframe sets.
        """
        pass

    def set_config(self, config: EyeState) -> None:
        """Override the base config (e.g. change radius at runtime)."""
        self._config = config.copy()
        if not self._loaded:
            self._state = config.copy()

    # ── repr ──────────────────────────────────────────────────────────────────

    def __repr__(self) -> str:
        return (
            f"EYE(id={self.eye_id!r}, "
            f"loaded={self._loaded}, "
            f"keyframes={len(self._store)}, "
            f"t={self._player.current_t:.2f})"
        )