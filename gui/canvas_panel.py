from __future__ import annotations
import tkinter as tk
from typing import Callable, Optional

from core.eye_state import EyeState
from core.constants import (
    CANVAS_W, CANVAS_H, BG_COLOR, GRID_COLOR, GRID_CROSS,
)
from renderer.tkinter_renderer import TkinterRenderer


class CanvasPanel(tk.Frame):
    """
    Hosts the tk.Canvas and owns ALL mouse interaction logic:
      - drag body   → move (x, y)
      - drag top handle   → resize height
      - drag right handle → resize width
      - scroll wheel      → change radius

    Fires on_state_changed(state: EyeState) after every interaction.
    """

    HIT_BODY_PAD   = 12   # extra px around eye body for hit-test
    HIT_HANDLE_PAD = 14   # px radius around a handle centre

    def __init__(
        self,
        parent,
        *,
        on_state_changed: Callable[[EyeState], None],
        **kwargs,
    ) -> None:
        super().__init__(parent, bg=BG_COLOR, **kwargs)

        self._on_state_changed = on_state_changed
        self._renderer         = TkinterRenderer()
        self._state: Optional[EyeState] = None

        # drag bookkeeping
        self._drag_mode:  Optional[str]      = None   # "move"|"resize_h"|"resize_w"
        self._drag_ox:    float              = 0.0
        self._drag_oy:    float              = 0.0
        self._drag_orig:  Optional[EyeState] = None

        self._build()

    # ── build ─────────────────────────────────────────────────────────────────

    def _build(self) -> None:
        self.canvas = tk.Canvas(
            self,
            width=CANVAS_W, height=CANVAS_H,
            bg=BG_COLOR, highlightthickness=0,
            cursor="crosshair",
        )
        self.canvas.pack()
        self._draw_grid()
        self._bind()

    def _draw_grid(self) -> None:
        c = self.canvas
        for gx in range(0, CANVAS_W, 80):
            c.create_line(gx, 0, gx, CANVAS_H, fill=GRID_COLOR, tags="grid")
        for gy in range(0, CANVAS_H, 80):
            c.create_line(0, gy, CANVAS_W, gy, fill=GRID_COLOR, tags="grid")
        c.create_line(CANVAS_W // 2, 0, CANVAS_W // 2, CANVAS_H,
                      fill=GRID_CROSS, dash=(4, 6), tags="grid")
        c.create_line(0, CANVAS_H // 2, CANVAS_W, CANVAS_H // 2,
                      fill=GRID_CROSS, dash=(4, 6), tags="grid")

    def _bind(self) -> None:
        c = self.canvas
        c.bind("<ButtonPress-1>",   self._on_press)
        c.bind("<B1-Motion>",       self._on_drag)
        c.bind("<ButtonRelease-1>", self._on_release)
        c.bind("<MouseWheel>",      self._on_scroll)
        c.bind("<Button-4>",        self._on_scroll)   # Linux up
        c.bind("<Button-5>",        self._on_scroll)   # Linux down

    # ── public API ────────────────────────────────────────────────────────────

    def render(self, state: EyeState, selected: bool = True) -> None:
        """Draw the eye (called from app whenever state changes)."""
        self._state = state
        self._renderer.draw_eye(self.canvas, state, selected=selected)

    # ── hit tests ─────────────────────────────────────────────────────────────

    def _hit_handle_top(self, mx: float, my: float) -> bool:
        s = self._state
        if s is None:
            return False
        return (abs(mx - s.x) < self.HIT_HANDLE_PAD and
                abs(my - (s.y - s.height)) < self.HIT_HANDLE_PAD)

    def _hit_handle_right(self, mx: float, my: float) -> bool:
        s = self._state
        if s is None:
            return False
        return (abs(mx - (s.x + s.width)) < self.HIT_HANDLE_PAD and
                abs(my - s.y) < self.HIT_HANDLE_PAD)

    def _hit_body(self, mx: float, my: float) -> bool:
        s = self._state
        if s is None:
            return False
        return (abs(mx - s.x) < s.width  + self.HIT_BODY_PAD and
                abs(my - s.y) < s.height + self.HIT_BODY_PAD)

    # ── mouse handlers ────────────────────────────────────────────────────────

    def _on_press(self, event: tk.Event) -> None:
        mx, my = float(event.x), float(event.y)
        self._drag_ox   = mx
        self._drag_oy   = my
        self._drag_orig = self._state.copy() if self._state else None

        if self._hit_handle_top(mx, my):
            self._drag_mode = "resize_h"
        elif self._hit_handle_right(mx, my):
            self._drag_mode = "resize_w"
        elif self._hit_body(mx, my):
            self._drag_mode = "move"
        else:
            self._drag_mode = None

    def _on_drag(self, event: tk.Event) -> None:
        if self._drag_mode is None or self._drag_orig is None or self._state is None:
            return

        dx = event.x - self._drag_ox
        dy = event.y - self._drag_oy
        o  = self._drag_orig

        if self._drag_mode == "move":
            self._state.x = o.x + dx
            self._state.y = o.y + dy

        elif self._drag_mode == "resize_h":
            # top handle dragged DOWN → dy positive → height shrinks
            self._state.height = max(8.0, o.height - dy)

        elif self._drag_mode == "resize_w":
            # right handle dragged RIGHT → dx positive → width grows
            self._state.width = max(12.0, o.width + dx)

        self._state.clamp(CANVAS_W, CANVAS_H)
        self._on_state_changed(self._state)

    def _on_release(self, _event: tk.Event) -> None:
        self._drag_mode = None
        self._drag_orig = None

    def _on_scroll(self, event: tk.Event) -> None:
        if self._state is None:
            return
        delta = 0
        if hasattr(event, "delta") and event.delta:
            delta = 2 if event.delta > 0 else -2
        elif event.num == 4:
            delta = 2
        elif event.num == 5:
            delta = -2

        self._state.radius = max(
            0.0,
            min(
                min(self._state.width, self._state.height),
                self._state.radius + delta,
            ),
        )
        self._on_state_changed(self._state)