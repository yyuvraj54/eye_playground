# Eye Animation Studio

Author, preview, and export eye animations — then replay them in any Python project.

## Folder structure

```
eye_animator/
│
├── main.py                    ← entry point  (python main.py)
│
├── core/                      ← pure data + math, no GUI
│   ├── eye_state.py           ← EyeState dataclass
│   ├── interpolation.py       ← lerp, easing, interpolate_state
│   └── constants.py           ← colours, canvas size, FPS
│
├── renderer/                  ← drawing layer
│   ├── base_renderer.py       ← ABC: draw_eye(), clear()
│   ├── tkinter_renderer.py    ← concrete Tkinter implementation
│   └── eye_shapes.py          ← polygon math (no canvas calls)
│
├── animation/                 ← animation data + playback
│   ├── keyframe_store.py      ← add/delete/get keyframes
│   ├── player.py              ← tick(), scrub(), play/stop
│   └── exporter.py            ← export_json(), load_json()
│
├── gui/                       ← Tkinter GUI panels
│   ├── app.py                 ← orchestrator (no drawing/math)
│   ├── canvas_panel.py        ← drag, resize, scroll interactions
│   ├── properties_panel.py    ← sliders for all EyeState fields
│   ├── timeline_panel.py      ← timeline bar, keyframe diamonds
│   ├── toolbar.py             ← buttons + status bar
│   └── widgets/
│       └── labeled_slider.py  ← reusable slider compound widget
│
├── runtime/                   ← production playback (no GUI)
│   └── eye.py                 ← EYE class: load_anim(), tick(), get_state()
│
├── samples/
│   └── demo_runtime.py        ← CLI demo without GUI
│
└── tests/
    └── test_core.py           ← pytest unit tests (no display needed)
```

## Quickstart

```bash
# Launch the GUI
python main.py

# Run CLI demo
python samples/demo_runtime.py

# Run tests
python -m pytest tests/ -v
```

## GUI controls

| Interaction | Effect |
|---|---|
| Drag eye body | Move (x, y) |
| Drag top handle | Resize height |
| Drag right handle | Resize width |
| Scroll wheel | Change corner radius |
| Sliders (right panel) | Fine-tune all parameters |
| ＋ Add Keyframe | Record pose at current timeline position |
| Click timeline | Scrub to that second |
| Right-click diamond | Delete that keyframe |
| ▶ Play | Preview looping animation |
| ⬇ Export | Save `.eyeanim.json` |
| ⬆ Load | Open existing `.eyeanim.json` |

## Using EYE in your own code

```python
from runtime.eye import EYE

eye = EYE(eye_id="left")
eye.load_anim("my_animation.eyeanim.json")

# in your render loop (~30 fps):
state = eye.tick(dt)
print(state.x, state.y, state.width, state.height, state.radius)
```

## Animation file format (`.eyeanim.json`)

```json
{
  "version": 1,
  "fps": 30,
  "loop": true,
  "duration": 3.0,
  "eye_id": "left",
  "keyframes": [
    { "t": 0.0, "x": 320, "y": 220, "width": 120, "height": 55,
      "radius": 22, "scale": 1.0, "delay": 0.0 },
    { "t": 1.5, "x": 200, "y": 160, "width": 90,  "height": 35,
      "radius": 35, "scale": 1.3, "delay": 0.0 },
    { "t": 3.0, "x": 320, "y": 220, "width": 120, "height": 55,
      "radius": 22, "scale": 1.0, "delay": 0.0 }
  ]
}
```

## Dependency direction

```
core  ←  renderer
core  ←  animation
core + renderer + animation  ←  gui
core + animation             ←  runtime
```

`core` never imports from any other project module.  
`runtime` never imports `gui` or `renderer`.  
Tests cover `core` and `animation` without a display.