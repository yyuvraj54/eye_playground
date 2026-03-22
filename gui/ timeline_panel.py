from __future__ import annotations
import tkinter as tk
from typing import Callable, Optional

from core.constants import (
    CANVAS_W, TIMELINE_SECS,
    UI_BG, UI_ACCENT, UI_MUTED, UI_DARK,
    FONT_BOLD, FONT_LABEL,
)
from animation.keyframe_store import KeyframeStore


class TimelinePanel(tk.Frame):
    """
    Horizontal timeline bar.

    - Draws second ticks and labels.
    - Draws a diamond for every keyframe.
    - Draws the playhead as a vertical orange line.
    - Left-click → fires on_seek(t).
    - Right-click on a diamond → fires on_delete(t).
    """

    _H  = 60    # canvas height
    _PL = 2     # left padding
    _PR = 2     # right padding

    def __init__(
        self,
        parent,
        *,
        on_seek:   Callable[[float], None],
        on_delete: Optional[Callable[[float], None]] = None,
        **kwargs,
    ) -> None:
        super().__init__(parent, bg=UI_BG, **kwargs)

        self._on_seek   = on_seek
        self._on_delete = on_delete

        self._build()

    # ── build ─────────────────────────────────────────────────────────────────

    def _build(self) -> None:
        tk.Label(
            self, text="TIMELINE",
            font=FONT_BOLD, fg=UI_MUTED, bg=UI_BG,
        ).pack(anchor="w")

        self._canvas = tk.Canvas(
            self,
            height=self._H,
            bg="#0E0D0C",
            highlightthickness=1,
            highlightbackground=UI_DARK,
        )
        self._canvas.pack(fill="x")
        self._canvas.bind("<Button-1>",         self._on_click)
        self._canvas.bind("<Button-3>",         self._on_right_click)
        self._canvas.bind("<Configure>",        self._on_resize)

        self._width      = CANVAS_W + 220
        self._store: Optional[KeyframeStore] = None
        self._current_t  = 0.0
        self._kf_coords: dict[float, float] = {}   # t → x (for right-click)

    # ── public API ────────────────────────────────────────────────────────────

    def refresh(self, store: KeyframeStore, current_t: float) -> None:
        self._store     = store
        self._current_t = current_t
        self._redraw()

    # ── internal ──────────────────────────────────────────────────────────────

    def _x_for_t(self, t: float) -> float:
        w = self._width
        return self._PL + (w - self._PL - self._PR) * t / TIMELINE_SECS

    def _t_for_x(self, x: float) -> float:
        w = self._width
        t = (x - self._PL) / (w - self._PL - self._PR) * TIMELINE_SECS
        return max(0.0, min(float(TIMELINE_SECS), t))

    def _redraw(self) -> None:
        c = self._canvas
        c.delete("all")
        H = self._H

        # track background
        c.create_rectangle(self._PL, 20, self._width - self._PR, 40,
                            fill="#1A1918", outline=UI_DARK)

        # second ticks + labels
        for i in range(TIMELINE_SECS + 1):
            tx = self._x_for_t(float(i))
            c.create_line(tx, 14, tx, 46, fill="#3A3530", width=1)
            c.create_text(tx, 8, text=str(i), fill="#666055",
                          font=("Courier", 7), anchor="n")

        # keyframe diamonds
        self._kf_coords.clear()
        if self._store:
            for t, _ in self._store.get_sorted():
                kx = self._x_for_t(t)
                self._kf_coords[t] = kx
                c.create_polygon(
                    kx, 22,  kx + 7, 30,  kx, 38,  kx - 7, 30,
                    fill=UI_ACCENT, outline="#1A1918", width=1,
                )
                c.create_text(kx, 47, text=f"{t:.1f}",
                              fill=UI_MUTED, font=("Courier", 6), anchor="n")

        # playhead
        px = self._x_for_t(self._current_t)
        c.create_line(px, 0, px, H, fill=UI_ACCENT, width=2)
        c.create_polygon(px - 5, 0, px + 5, 0, px, 8, fill=UI_ACCENT)

    def _on_click(self, event: tk.Event) -> None:
        t = self._t_for_x(event.x)

        # snap to nearest keyframe?
        if self._store:
            snapped = self._store.nearest(t)
            if snapped is not None:
                t = snapped

        self._current_t = t
        self._redraw()
        self._on_seek(t)

    def _on_right_click(self, event: tk.Event) -> None:
        if self._on_delete is None or not self._kf_coords:
            return
        # find nearest keyframe to click
        best_t, best_d = None, float("inf")
        for t, kx in self._kf_coords.items():
            d = abs(event.x - kx)
            if d < best_d:
                best_d, best_t = d, t
        if best_t is not None and best_d < 12:
            self._on_delete(best_t)

    def _on_resize(self, event: tk.Event) -> None:
        self._width = event.width
        self._redraw()