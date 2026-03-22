from __future__ import annotations
import tkinter as tk

from core.eye_state import EyeState
from core.constants import (
    EYE_COLOR, EYE_STROKE, PUPIL_COLOR, IRIS_COLOR,
    SHINE_COLOR, HANDLE_COL, BG_COLOR, SHADOW_COLOR,
)
from renderer.base_renderer import BaseRenderer
from renderer.eye_shapes import rounded_rect_points, eyelid_points

_EYE_TAG = "eye_layer"


class TkinterRenderer(BaseRenderer):
    """
    Draws the eye onto a tk.Canvas using create_polygon / create_oval.
    All items share the tag _EYE_TAG so clear() can wipe them in one call.
    """

    # ── public API ────────────────────────────────────────────────────────────

    def draw_eye(self, surface: tk.Canvas, state: EyeState, selected: bool = False) -> None:
        self.clear(surface)
        self._draw_shadow(surface, state)
        self._draw_body(surface, state, selected)
        self._draw_iris(surface, state)
        self._draw_pupil(surface, state)
        self._draw_shine(surface, state)
        self._draw_eyelid(surface, state)
        if selected:
            self._draw_handles(surface, state)

    def clear(self, surface: tk.Canvas) -> None:
        surface.delete(_EYE_TAG)

    # ── private drawing helpers ───────────────────────────────────────────────

    def _tag(self, *extra: str):
        return (_EYE_TAG, *extra)

    def _draw_shadow(self, c: tk.Canvas, s: EyeState) -> None:
        pts = rounded_rect_points(s.x + 4, s.y + 5, s.width, s.height, s.radius)
        c.create_polygon(
            pts,
            fill=SHADOW_COLOR,
            stipple="gray25",
            outline="",
            tags=self._tag("shadow"),
        )

    def _draw_body(self, c: tk.Canvas, s: EyeState, selected: bool) -> None:
        pts = rounded_rect_points(s.x, s.y, s.width, s.height, s.radius)
        stroke_w = 3 if selected else 2
        stroke_c = HANDLE_COL if selected else EYE_STROKE
        c.create_polygon(
            pts,
            fill=EYE_COLOR,
            outline=stroke_c,
            width=stroke_w,
            tags=self._tag("body"),
        )

    def _draw_iris(self, c: tk.Canvas, s: EyeState) -> None:
        iris_r = s.height * 0.62 * s.scale
        cx, cy = s.x, s.y
        c.create_oval(
            cx - iris_r, cy - iris_r,
            cx + iris_r, cy + iris_r,
            fill=IRIS_COLOR,
            outline="",
            tags=self._tag("iris"),
        )
        self._iris_r = iris_r   # cache for pupil / shine

    def _draw_pupil(self, c: tk.Canvas, s: EyeState) -> None:
        iris_r = getattr(self, "_iris_r", s.height * 0.62 * s.scale)
        pup_r  = iris_r * 0.55
        cx, cy = s.x, s.y
        c.create_oval(
            cx - pup_r, cy - pup_r,
            cx + pup_r, cy + pup_r,
            fill=PUPIL_COLOR,
            outline="",
            tags=self._tag("pupil"),
        )
        self._pup_r = pup_r

    def _draw_shine(self, c: tk.Canvas, s: EyeState) -> None:
        pup_r  = getattr(self, "_pup_r", 20.0)
        cx, cy = s.x, s.y

        s1r = pup_r * 0.35
        c.create_oval(
            cx - pup_r * 0.4 - s1r, cy - pup_r * 0.5 - s1r,
            cx - pup_r * 0.4 + s1r, cy - pup_r * 0.5 + s1r,
            fill=SHINE_COLOR, outline="",
            tags=self._tag("shine1"),
        )
        s2r = s1r * 0.5
        c.create_oval(
            cx + pup_r * 0.3 - s2r, cy - pup_r * 0.2 - s2r,
            cx + pup_r * 0.3 + s2r, cy - pup_r * 0.2 + s2r,
            fill=SHINE_COLOR, outline="",
            tags=self._tag("shine2"),
        )

    def _draw_eyelid(self, c: tk.Canvas, s: EyeState) -> None:
        pts = eyelid_points(s.x, s.y, s.width, s.height)
        c.create_polygon(
            pts,
            fill=BG_COLOR,
            outline="",
            tags=self._tag("lid"),
        )

    def _draw_handles(self, c: tk.Canvas, s: EyeState) -> None:
        cx, cy = s.x, s.y

        # Top-centre handle  (controls height)
        c.create_rectangle(
            cx - 6, cy - s.height - 8,
            cx + 6, cy - s.height + 8,
            fill=HANDLE_COL, outline=EYE_STROKE, width=1,
            tags=self._tag("handle_top"),
        )

        # Right-centre handle  (controls width)
        c.create_rectangle(
            cx + s.width - 8, cy - 6,
            cx + s.width + 8, cy + 6,
            fill=HANDLE_COL, outline=EYE_STROKE, width=1,
            tags=self._tag("handle_right"),
        )