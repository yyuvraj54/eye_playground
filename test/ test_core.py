"""
Unit tests for core/ and animation/ — no GUI required.
Run:  python -m pytest tests/
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from core.eye_state import EyeState
from core.interpolation import lerp, ease_in_out, interpolate_state
from animation.keyframe_store import KeyframeStore
from animation.player import AnimationPlayer


# ── EyeState ──────────────────────────────────────────────────────────────────

def test_eye_state_defaults():
    s = EyeState()
    assert s.x == 320.0
    assert s.scale == 1.0

def test_eye_state_copy_is_independent():
    s = EyeState(x=100)
    c = s.copy()
    c.x = 999
    assert s.x == 100

def test_eye_state_roundtrip():
    s = EyeState(x=50, y=75, width=80, height=30, radius=10, scale=1.2, delay=0.5)
    s2 = EyeState.from_dict(s.to_dict())
    assert abs(s2.x - s.x) < 0.001
    assert abs(s2.scale - s.scale) < 0.001

def test_clamp_keeps_values_in_range():
    s = EyeState(x=-100, y=9999, width=2, height=2, radius=500)
    s.clamp(640, 440)
    assert s.x >= 50
    assert s.y <= 410
    assert s.radius <= min(s.width, s.height)


# ── Interpolation ─────────────────────────────────────────────────────────────

def test_lerp_endpoints():
    assert lerp(0, 10, 0.0) == 0.0
    assert lerp(0, 10, 1.0) == 10.0

def test_lerp_midpoint():
    assert abs(lerp(0, 10, 0.5) - 5.0) < 1e-9

def test_ease_in_out_clamps():
    assert ease_in_out(-1) == 0.0
    assert ease_in_out(2)  == 1.0

def test_ease_in_out_symmetric():
    assert abs(ease_in_out(0.5) - 0.5) < 1e-9

def test_interpolate_state_at_zero():
    s1 = EyeState(x=0)
    s2 = EyeState(x=100)
    out = interpolate_state(s1, s2, 0.0)
    assert abs(out.x - 0.0) < 0.01

def test_interpolate_state_at_one():
    s1 = EyeState(x=0)
    s2 = EyeState(x=100)
    out = interpolate_state(s1, s2, 1.0)
    assert abs(out.x - 100.0) < 0.01


# ── KeyframeStore ─────────────────────────────────────────────────────────────

def test_store_add_and_len():
    store = KeyframeStore()
    store.add(0.0, EyeState())
    store.add(1.0, EyeState(x=100))
    assert len(store) == 2

def test_store_get_sorted_order():
    store = KeyframeStore()
    store.add(2.0, EyeState())
    store.add(0.5, EyeState())
    store.add(1.0, EyeState())
    times = [t for t, _ in store.get_sorted()]
    assert times == sorted(times)

def test_store_delete():
    store = KeyframeStore()
    store.add(1.0, EyeState())
    store.delete(1.0)
    assert len(store) == 0

def test_store_nearest_snaps():
    store = KeyframeStore()
    store.add(1.0, EyeState())
    assert store.nearest(1.05, threshold=0.15) == 1.0

def test_store_nearest_returns_none_when_far():
    store = KeyframeStore()
    store.add(1.0, EyeState())
    assert store.nearest(3.0, threshold=0.15) is None


# ── AnimationPlayer ───────────────────────────────────────────────────────────

def test_player_scrub_returns_first_state_before_start():
    store = KeyframeStore()
    store.add(0.0, EyeState(x=10))
    store.add(2.0, EyeState(x=20))
    player = AnimationPlayer(store)
    s = player.scrub(-1.0)
    assert abs(s.x - 10) < 0.01

def test_player_scrub_returns_last_state_after_end():
    store = KeyframeStore()
    store.add(0.0, EyeState(x=10))
    store.add(2.0, EyeState(x=20))
    player = AnimationPlayer(store)
    s = player.scrub(99.0)
    assert abs(s.x - 20) < 0.01

def test_player_scrub_midpoint():
    store = KeyframeStore()
    store.add(0.0, EyeState(x=0))
    store.add(2.0, EyeState(x=100))
    player = AnimationPlayer(store)
    s = player.scrub(1.0)
    assert 0 < s.x < 100   # somewhere in between


if __name__ == "__main__":
    pytest.main([__file__, "-v"])