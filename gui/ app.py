from __future__ import annotations
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Optional

from core.eye_state import EyeState
from core.constants import UI_BG, FPS, CANVAS_W

from animation.keyframe_store import KeyframeStore
from animation.player import AnimationPlayer
from animation.exporter import export_json, load_json

from gui.toolbar import Toolbar, StatusBar
from gui.canvas_panel import CanvasPanel
from gui.properties_panel import PropertiesPanel
from gui.timeline_panel import TimelinePanel


class EyeAnimatorApp:
    """
    Root application class.

    Owns:
      - a single EyeState (the "current pose")
      - a KeyframeStore  (the animation data)
      - an AnimationPlayer (drives playback)

    Wires all GUI panels together via callbacks.
    Contains zero drawing or math logic — that all lives in the sub-modules.
    """

    def __init__(self, root: tk.Tk) -> None:
        self._root = root
        root.title("Eye Animation Studio")
        root.configure(bg=UI_BG)
        root.resizable(False, False)

        # ── state ──────────────────────────────────────────────────────────
        self._state      = EyeState()
        self._store      = KeyframeStore()
        self._player     = AnimationPlayer(self._store)
        self._current_t  = 0.0

        # ── layout ─────────────────────────────────────────────────────────
        self._toolbar = Toolbar(
            root,
            on_add_keyframe = self._add_keyframe,
            on_play_stop    = self._toggle_play,
            on_export       = self._export,
            on_load         = self._load,
        )
        self._toolbar.pack(fill="x")

        mid = tk.Frame(root, bg=UI_BG)
        mid.pack(fill="both", expand=True)

        self._canvas_panel = CanvasPanel(
            mid,
            on_state_changed=self._canvas_state_changed,
        )
        self._canvas_panel.pack(side="left", padx=(10, 6), pady=6)

        self._props = PropertiesPanel(
            mid,
            on_state_changed=self._props_state_changed,
        )
        self._props.pack(side="left", fill="y", pady=6)

        tl_frame = tk.Frame(root, bg=UI_BG, padx=10, pady=4)
        tl_frame.pack(fill="x")

        self._timeline = TimelinePanel(
            tl_frame,
            on_seek   = self._on_seek,
            on_delete = self._delete_keyframe,
        )
        self._timeline.pack(fill="x")

        self._status = StatusBar(root)
        self._status.pack(fill="x", pady=(0, 4))

        # ── initial draw ───────────────────────────────────────────────────
        self._refresh()

    # ── callbacks from canvas ─────────────────────────────────────────────────

    def _canvas_state_changed(self, state: EyeState) -> None:
        """Canvas drag finished updating state — sync sliders."""
        self._state = state
        self._props.sync(state)
        self._canvas_panel.render(state, selected=True)
        self._status.set(
            f"pos ({state.x:.0f}, {state.y:.0f})  "
            f"size {state.width*2:.0f}×{state.height*2:.0f}  "
            f"r {state.radius:.0f}"
        )

    # ── callbacks from properties panel ──────────────────────────────────────

    def _props_state_changed(self, state: EyeState) -> None:
        """Slider moved — update canvas."""
        self._state = state
        self._canvas_panel.render(state, selected=True)

    # ── timeline seek ─────────────────────────────────────────────────────────

    def _on_seek(self, t: float) -> None:
        self._current_t = t
        s = self._player.scrub(t)
        if s is not None:
            self._state = s
            self._canvas_panel.render(s, selected=True)
            self._props.sync(s)
        self._timeline.refresh(self._store, t)
        self._status.set(f"Scrubbed to t={t:.2f}s")

    # ── keyframe actions ──────────────────────────────────────────────────────

    def _add_keyframe(self) -> None:
        t = round(self._current_t, 2)
        self._store.add(t, self._state)
        self._timeline.refresh(self._store, self._current_t)
        self._status.set(
            f"Keyframe added at t={t:.2f}s  ({len(self._store)} total)"
        )

    def _delete_keyframe(self, t: float) -> None:
        self._store.delete(t)
        self._timeline.refresh(self._store, self._current_t)
        self._status.set(f"Keyframe deleted at t={t:.2f}s")

    # ── playback ──────────────────────────────────────────────────────────────

    def _toggle_play(self) -> None:
        if self._player.is_playing:
            self._player.stop()
            self._toolbar.set_playing(False)
            self._status.set("Stopped")
        else:
            if len(self._store) < 2:
                messagebox.showinfo(
                    "Need keyframes",
                    "Add at least 2 keyframes before playing.",
                )
                return
            self._player.play(from_t=0.0)
            self._toolbar.set_playing(True)
            self._play_loop()

    def _play_loop(self) -> None:
        if not self._player.is_playing:
            return
        s = self._player.tick()
        if s is not None:
            self._state = s
            self._canvas_panel.render(s, selected=False)
            self._props.sync(s)
            self._timeline.refresh(self._store, self._player.current_t)

        self._root.after(int(1000 / FPS), self._play_loop)

    # ── export / load ─────────────────────────────────────────────────────────

    def _export(self) -> None:
        if not self._store:
            messagebox.showinfo("No keyframes", "Add at least one keyframe first.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".eyeanim.json",
            filetypes=[("Eye Animation", "*.eyeanim.json"), ("JSON", "*.json")],
            title="Save animation",
        )
        if not path:
            return

        export_json(self._store, path)
        self._status.set(f"Exported {len(self._store)} keyframes → {path}")
        messagebox.showinfo("Exported",
                            f"Saved {len(self._store)} keyframes to:\n{path}")

    def _load(self) -> None:
        path = filedialog.askopenfilename(
            filetypes=[("Eye Animation", "*.eyeanim.json"), ("JSON", "*.json")],
            title="Load animation",
        )
        if not path:
            return

        store, meta = load_json(path)
        self._store  = store
        self._player = AnimationPlayer(self._store)

        # jump to first keyframe
        times = self._store.times()
        if times:
            self._current_t = times[0]
            s = self._player.scrub(times[0])
            if s:
                self._state = s
                self._canvas_panel.render(s, selected=True)
                self._props.sync(s)

        self._timeline.refresh(self._store, self._current_t)
        self._status.set(f"Loaded {len(self._store)} keyframes from {path}")

    # ── helpers ───────────────────────────────────────────────────────────────

    def _refresh(self) -> None:
        self._canvas_panel.render(self._state, selected=True)
        self._props.sync(self._state)
        self._timeline.refresh(self._store, self._current_t)