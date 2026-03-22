from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from core.constants import UI_BG, UI_FG, UI_ACCENT, UI_MUTED, FONT_LABEL


class LabeledSlider(tk.Frame):
    """
    A compound widget:  [label ─────── slider ───────── value]

    Parameters
    ----------
    parent     : parent widget
    label      : display text on the left
    from_, to  : slider range
    resolution : step size
    width      : label column character width (default 13)
    on_change  : callback(attr, value) fired on every slider move
    attr       : arbitrary string forwarded to on_change
    """

    def __init__(
        self,
        parent,
        *,
        label: str,
        from_: float,
        to: float,
        resolution: float = 1.0,
        width: int = 13,
        on_change: Optional[Callable[[str, float], None]] = None,
        attr: str = "",
        **kwargs,
    ) -> None:
        super().__init__(parent, bg=UI_BG, **kwargs)

        self._attr      = attr
        self._on_change = on_change
        self._var       = tk.DoubleVar(value=from_)

        # label
        tk.Label(
            self, text=label, font=FONT_LABEL,
            fg=UI_MUTED, bg=UI_BG,
            width=width, anchor="w",
        ).pack(side="left")

        # value readout
        self._val_lbl = tk.Label(
            self, text=f"{from_:.1f}", font=FONT_LABEL,
            fg=UI_ACCENT, bg=UI_BG,
            width=5, anchor="e",
        )
        self._val_lbl.pack(side="right")

        # slider
        self._slider = ttk.Scale(
            self,
            from_=from_, to=to,
            orient="horizontal",
            variable=self._var,
            command=self._on_slider,
        )
        self._slider.pack(side="left", fill="x", expand=True, padx=4)

    # ── internal ──────────────────────────────────────────────────────────────

    def _on_slider(self, _event=None) -> None:
        v = self._var.get()
        self._val_lbl.config(text=f"{v:.2f}".rstrip("0").rstrip(".") or "0")
        if self._on_change:
            self._on_change(self._attr, v)

    # ── public API ────────────────────────────────────────────────────────────

    def set_value(self, v: float) -> None:
        self._var.set(v)
        self._val_lbl.config(text=f"{v:.2f}".rstrip("0").rstrip(".") or "0")

    def get_value(self) -> float:
        return self._var.get()