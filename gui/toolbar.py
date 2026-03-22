from __future__ import annotations
import tkinter as tk
from typing import Callable

from core.constants import (
    UI_BG, UI_FG, UI_ACCENT, UI_DARK, UI_HOVER,
    FONT_TITLE, FONT_MAIN, FONT_LABEL,
)


class Toolbar(tk.Frame):
    """
    Top bar: app title + action buttons.
    All logic lives in the callbacks; this widget has none.
    """

    def __init__(
        self,
        parent,
        *,
        on_add_keyframe: Callable[[], None],
        on_play_stop:    Callable[[], None],
        on_export:       Callable[[], None],
        on_load:         Callable[[], None],
        **kwargs,
    ) -> None:
        super().__init__(parent, bg=UI_BG, pady=6, padx=10, **kwargs)

        self._on_play_stop = on_play_stop

        tk.Label(
            self, text="EYE ANIMATOR",
            font=FONT_TITLE, fg=UI_ACCENT, bg=UI_BG,
        ).pack(side="left")

        btn = dict(
            bg=UI_DARK, fg=UI_FG, relief="flat",
            activebackground=UI_HOVER, activeforeground=UI_ACCENT,
            font=FONT_MAIN, padx=10, pady=4, cursor="hand2",
        )

        self._play_btn = tk.Button(
            self, text="▶  Play", command=on_play_stop, **btn
        )
        self._play_btn.pack(side="right", padx=4)

        tk.Button(
            self, text="⬇  Export", command=on_export, **btn
        ).pack(side="right", padx=4)

        tk.Button(
            self, text="⬆  Load", command=on_load, **btn
        ).pack(side="right", padx=4)

        tk.Button(
            self, text="＋  Add Keyframe", command=on_add_keyframe, **btn
        ).pack(side="right", padx=4)

    # ── public API ────────────────────────────────────────────────────────────

    def set_playing(self, playing: bool) -> None:
        self._play_btn.config(text="■  Stop" if playing else "▶  Play")


class StatusBar(tk.Label):
    """Single-line status label at the bottom of the window."""

    def __init__(self, parent, **kwargs) -> None:
        super().__init__(
            parent,
            text="Ready — drag eye to move  |  drag handles to resize  |  scroll to change radius",
            font=FONT_LABEL,
            fg="#555045", bg=UI_BG,
            anchor="w", padx=10,
            **kwargs,
        )

    def set(self, text: str) -> None:
        self.config(text=text)