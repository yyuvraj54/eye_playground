"""
Demo: using the EYE runtime class without the GUI.

Run from the eye_animator/ root:
    python samples/demo_runtime.py

It loads a sample animation (or creates a dummy one in memory),
ticks it 60 frames, and prints state each frame.
"""

import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.eye_state import EyeState
from animation.keyframe_store import KeyframeStore
from animation.exporter import export_json, load_json
from runtime.eye import EYE


# ── build a tiny demo animation in memory ─────────────────────────────────────

def make_demo_store() -> KeyframeStore:
    store = KeyframeStore()
    store.add(0.0, EyeState(x=320, y=220, width=120, height=55, radius=22))
    store.add(1.0, EyeState(x=200, y=160, width=90,  height=35, radius=35, scale=1.3))
    store.add(2.0, EyeState(x=420, y=280, width=140, height=65, radius=10, scale=0.8))
    store.add(3.0, EyeState(x=320, y=220, width=120, height=55, radius=22))
    return store


def main():
    # Save demo animation to a temp file, then load it via EYE
    tmp = "/tmp/demo.eyeanim.json"
    export_json(make_demo_store(), tmp)

    eye = EYE(eye_id="left", on_loop=lambda: print("  ↻ loop"))
    eye.load_anim(tmp)

    print(f"Loaded: duration={eye.duration():.1f}s\n")
    print(f"{'t':>6}  {'x':>6}  {'y':>6}  {'w':>6}  {'h':>6}  {'r':>5}  {'scale':>6}")
    print("-" * 55)

    fps   = 30
    dt    = 1.0 / fps
    total = eye.duration() * 1.5   # show 1.5 loops

    t = 0.0
    while t < total:
        s = eye.tick(dt)
        if int(t * fps) % 3 == 0:   # print every 3rd frame
            print(f"{t:6.2f}  {s.x:6.1f}  {s.y:6.1f}  "
                  f"{s.width*2:6.1f}  {s.height*2:6.1f}  "
                  f"{s.radius:5.1f}  {s.scale:6.2f}")
        t += dt
        time.sleep(dt * 0.05)   # run fast for demo

    print("\nDone.")


if __name__ == "__main__":
    main()