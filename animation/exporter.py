from __future__ import annotations
import json
from pathlib import Path
from typing import Tuple

from core.eye_state import EyeState
from core.constants import FPS
from animation.keyframe_store import KeyframeStore


# ── save ──────────────────────────────────────────────────────────────────────

def export_json(store: KeyframeStore, path: str | Path, eye_id: str = "left") -> None:
    """
    Serialise a KeyframeStore to a .eyeanim.json file.

    Schema
    ------
    {
        "version": 1,
        "fps": 30,
        "loop": true,
        "duration": <max_t>,
        "eye_id": "left",
        "keyframes": [
            {"t": 0.0, "x": ..., "y": ..., ...},
            ...
        ]
    }
    """
    kf_list = []
    for t, state in store.get_sorted():
        entry = {"t": t}
        entry.update(state.to_dict())
        kf_list.append(entry)

    data = {
        "version":   1,
        "fps":       FPS,
        "loop":      True,
        "duration":  store.max_time(),
        "eye_id":    eye_id,
        "keyframes": kf_list,
    }

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ── load ──────────────────────────────────────────────────────────────────────

def load_json(path: str | Path) -> Tuple[KeyframeStore, dict]:
    """
    Load a .eyeanim.json file.

    Returns
    -------
    (KeyframeStore, meta)
        meta contains "fps", "loop", "duration", "eye_id", "version".
    """
    path = Path(path)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    store = KeyframeStore()
    for kf in data.get("keyframes", []):
        t = float(kf.pop("t"))
        store.add(t, EyeState.from_dict(kf))

    meta = {k: data[k] for k in ("version", "fps", "loop", "duration", "eye_id")
            if k in data}

    return store, meta