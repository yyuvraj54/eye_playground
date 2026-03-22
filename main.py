"""
Eye Animation Studio
====================
Run:  python main.py

Controls
--------
  Drag eye body          → move (x, y)
  Drag top handle        → resize height   (drag down = shorter)
  Drag right handle      → resize width    (drag right = wider)
  Scroll wheel on eye    → change corner radius
  Sliders (right panel)  → fine-tune all parameters
  ＋ Add Keyframe         → record pose at current timeline position
  Click timeline         → jump / scrub to that second
  Right-click diamond    → delete that keyframe
  ▶ Play                 → preview looping animation
  ⬇ Export               → save .eyeanim.json
  ⬆ Load                 → open existing .eyeanim.json
"""

import tkinter as tk
from tkinter import ttk

from gui.app import EyeAnimatorApp
from core.constants import UI_BG, UI_DARK


def _apply_style(root: tk.Tk) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "Horizontal.TScale",
        background=UI_BG,
        troughcolor=UI_DARK,
        sliderlength=14,
        sliderrelief="flat",
    )


def main() -> None:
    root = tk.Tk()
    _apply_style(root)
    EyeAnimatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()