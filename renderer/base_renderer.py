from __future__ import annotations
from abc import ABC, abstractmethod
from core.eye_state import EyeState


class BaseRenderer(ABC):
    """
    Every renderer must implement draw_eye().
    The surface/canvas argument is renderer-specific (tk.Canvas, pygame
    Surface, etc.) and is passed in at call time so one renderer instance
    can draw to different targets.
    """

    @abstractmethod
    def draw_eye(self, surface, state: EyeState, selected: bool = False) -> None:
        """
        Render the eye described by *state* onto *surface*.
        If *selected* is True, draw resize handles.
        """
        ...

    @abstractmethod
    def clear(self, surface) -> None:
        """Remove all eye-related items from the surface."""
        ...