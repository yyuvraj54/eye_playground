from __future__ import annotations
import math
from typing import List


def rounded_rect_points(
    cx: float, cy: float,
    hw: float, hh: float,
    r: float,
    segments: int = 40,
) -> List[float]:
    """
    Return a flat list [x0,y0, x1,y1, ...] that approximates a rounded
    rectangle centred at (cx, cy) with half-extents (hw, hh) and corner
    radius r.  Safe to pass directly to tk.Canvas.create_polygon().
    """
    r = min(r, hw, hh)
    pts: List[float] = []
    segs = max(4, segments // 4)

    # (arc-centre-x, arc-centre-y, arc-start-angle, arc-end-angle)
    corners = [
        (cx + hw - r, cy - hh + r,  0,        -math.pi / 2),
        (cx + hw - r, cy + hh - r,  0,         0),
        (cx - hw + r, cy + hh - r,  math.pi,   math.pi / 2),
        (cx - hw + r, cy - hh + r,  math.pi,   math.pi),
    ]

    for ox, oy, start, end in corners:
        for i in range(segs + 1):
            ang = start + (end - start) * i / segs
            pts.extend([ox + r * math.cos(ang), oy + r * math.sin(ang)])

    return pts


def eyelid_points(
    cx: float, cy: float,
    hw: float, hh: float,
    arch_factor: float = 0.28,
    steps: int = 30,
) -> List[float]:
    """
    Return polygon points for the top eyelid mask (fills from the lid
    line upward to cover the top of the eye body).
    """
    pts: List[float] = []
    for i in range(steps + 1):
        t  = i / steps
        lx = cx - hw + 2 * hw * t
        arch = hh * arch_factor * math.sin(math.pi * t)
        ly = cy - hh - arch
        pts.extend([lx, ly])

    # close the mask rectangle back across the top
    pts.extend([cx + hw, cy - hh, cx - hw, cy - hh])
    return pts