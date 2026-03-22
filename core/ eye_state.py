from __future__ import annotations
from dataclasses import dataclass, field, asdict


@dataclass
class EyeState:
    x:      float = 320.0   # centre x on canvas
    y:      float = 220.0   # centre y on canvas
    width:  float = 120.0   # half-width  of eye rect
    height: float =  55.0   # half-height of eye rect
    radius: float =  22.0   # corner radius
    scale:  float =   1.0   # uniform pupil scale
    delay:  float =   0.0   # hold delay at this keyframe (seconds)

    # ── helpers ──────────────────────────────────────────────────────────────

    def copy(self) -> EyeState:
        return EyeState(**asdict(self))

    def to_dict(self) -> dict:
        return {k: round(v, 4) for k, v in asdict(self).items()}

    @staticmethod
    def from_dict(d: dict) -> EyeState:
        return EyeState(**{k: float(v) for k, v in d.items()})

    # ── clamped setters ───────────────────────────────────────────────────────

    def clamp(self, canvas_w: int, canvas_h: int) -> None:
        self.x      = max(50,  min(canvas_w - 50,  self.x))
        self.y      = max(30,  min(canvas_h - 30,  self.y))
        self.width  = max(12,  min(canvas_w * 0.45, self.width))
        self.height = max(8,   min(canvas_h * 0.45, self.height))
        self.radius = max(0,   min(min(self.width, self.height), self.radius))
        self.scale  = max(0.2, min(2.5, self.scale))
        self.delay  = max(0.0, min(10.0, self.delay))

    # ── field metadata ────────────────────────────────────────────────────────

    FIELDS = [
        # (attr,    label,           lo,   hi,    resolution)
        ("x",      "X position",    0,    640,   1.0),
        ("y",      "Y position",    0,    440,   1.0),
        ("width",  "Width",         10,   300,   1.0),
        ("height", "Height",        5,    200,   1.0),
        ("radius", "Corner radius", 0,    100,   1.0),
        ("scale",  "Pupil scale",   0.2,  2.5,   0.05),
        ("delay",  "Hold delay(s)", 0.0,  10.0,  0.1),
    ]