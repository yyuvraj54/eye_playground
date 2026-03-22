from __future__ import annotations
from typing import Dict, List, Optional, Tuple

from core.eye_state import EyeState


class KeyframeStore:
    """
    Owns the ordered {t: EyeState} dictionary.
    All mutation goes through this class so there is one place to
    add validation, undo/redo, or persistence hooks.
    """

    def __init__(self) -> None:
        self._kf: Dict[float, EyeState] = {}

    # ── mutation ──────────────────────────────────────────────────────────────

    def add(self, t: float, state: EyeState) -> None:
        self._kf[round(t, 2)] = state.copy()

    def delete(self, t: float) -> None:
        key = round(t, 2)
        self._kf.pop(key, None)

    def clear(self) -> None:
        self._kf.clear()

    # ── queries ───────────────────────────────────────────────────────────────

    def get_sorted(self) -> List[Tuple[float, EyeState]]:
        """Return [(t, state), ...] sorted by t ascending."""
        return sorted(self._kf.items())

    def times(self) -> List[float]:
        return sorted(self._kf.keys())

    def __len__(self) -> int:
        return len(self._kf)

    def __contains__(self, t: float) -> bool:
        return round(t, 2) in self._kf

    def get(self, t: float) -> Optional[EyeState]:
        return self._kf.get(round(t, 2))

    def nearest(self, t: float, threshold: float = 0.15) -> Optional[float]:
        """
        Return the keyframe time closest to *t* if it is within *threshold*,
        otherwise None.
        """
        best_t, best_d = None, float("inf")
        for kt in self._kf:
            d = abs(kt - t)
            if d < best_d:
                best_d, best_t = d, kt
        return best_t if best_d <= threshold else None

    def max_time(self) -> float:
        return max(self._kf.keys()) if self._kf else 0.0

    def to_raw(self) -> Dict[float, EyeState]:
        """Return a shallow copy of the internal dict (read-only use)."""
        return dict(self._kf)