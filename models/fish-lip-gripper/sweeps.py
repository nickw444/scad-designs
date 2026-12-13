"""Swept (union over the stroke) 2D envelopes of the moving parts.

The frame is the complement of these envelopes, and the jaw and slider are
trimmed by each other's relative sweep, so every clearance in the mechanism
comes from its actual motion rather than hand-placed pockets.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from build123d import Pos, Rot

from kinematics import beak_limit_angle, hub_angle, physical_angle, stop_angle, stroke
from params import GripperParams
from shapes import grow, grow_union

OVERTRAVEL = 0.3     # slider travel past each end, to the hard stops


def travel(p: GripperParams) -> tuple[float, float]:
    s_open, s_lock = stroke(p)
    return s_open - OVERTRAVEL, s_lock + OVERTRAVEL


def slider_positions(p: GripperParams, step: float = 0.5) -> np.ndarray:
    s0, s1 = travel(p)
    return np.linspace(s0, s1, int(np.ceil((s1 - s0) / step)) + 1)


def hub_angles_deg(p: GripperParams, step: float = 0.75) -> np.ndarray:
    """Every hub angle reached: the cam's closed angle (less the slot's play,
    which the spring takes up) to the open overtravel."""
    lo = -float(np.degrees(p.slot_clearance / p.stroke_end))
    hi = float(np.degrees(hub_angle(travel(p)[0], p)))
    return np.linspace(lo, hi, int(np.ceil((hi - lo) / step)) + 1)


def beak_angles_deg(p: GripperParams, step: float = 0.75) -> np.ndarray:
    """Every beak angle reached: the throat stop to fully sprung open of the
    hub at its open overtravel."""
    lo = float(np.degrees(stop_angle(p)))
    hi = float(np.degrees(beak_limit_angle(travel(p)[0], p)))
    return np.linspace(lo, hi, int(np.ceil((hi - lo) / step)) + 1)


def beak_range_deg(p: GripperParams, s: float, n: int = 3) -> np.ndarray:
    """Beak angles possible at slider position ``s``: resting to fully sprung."""
    return np.degrees(np.linspace(float(physical_angle(s, p)), float(beak_limit_angle(s, p)), n))


def _union(faces):
    faces = list(faces)
    while len(faces) > 1:
        faces = [faces[i] + faces[i + 1] if i + 1 < len(faces) else faces[i]
                 for i in range(0, len(faces), 2)]
    return faces[0]


def heal(face, min_len: float = 0.05, r: float = 0.3):
    """Merge a small disc over every edge shorter than ``min_len``: unions of
    many copies leave micro-edges that later break OCCT offsets and fillets.
    It only adds material to an envelope, so clearances can only grow."""
    from shapes import circle
    tiny = [e.center() for e in face.edges() if e.length < min_len]
    for c in tiny:
        face = face + circle(c.X, c.Y, r)
    return face


def rotated_sweep(face, angles_deg):
    return heal(_union(Rot(Z=float(a)) * face for a in angles_deg))


def translated_sweep(face, xs):
    return heal(_union(Pos(float(x), 0) * face for x in xs))


def _solid_outline(face):
    """Outer boundary only (holes such as the slot and bore filled), grown."""
    from build123d import Face
    return _union(Face(f.outer_wire()) for f in face.faces())


@lru_cache(maxsize=8)
def hub_l2_world(p: GripperParams, clearance: float):
    from parts.jaw import hub_parts
    return rotated_sweep(grow_union(hub_parts(p), clearance), hub_angles_deg(p))


@lru_cache(maxsize=8)
def beak_l2_world(p: GripperParams, clearance: float):
    from parts.jaw import beak_l2_parts
    return rotated_sweep(grow_union(beak_l2_parts(p), clearance), beak_angles_deg(p))


@lru_cache(maxsize=8)
def beak_l1_world(p: GripperParams, clearance: float):
    from parts.jaw import beak_l1_parts
    return rotated_sweep(grow_union(beak_l1_parts(p), clearance), beak_angles_deg(p))


@lru_cache(maxsize=8)
def slider_l1_world(p: GripperParams, clearance: float):
    from parts.slider import slider_l1_face
    return translated_sweep(grow(slider_l1_face(p), clearance), slider_positions(p))


@lru_cache(maxsize=8)
def slider_l2_world(p: GripperParams, clearance: float):
    from parts.slider import slider_l2_face
    return translated_sweep(grow(slider_l2_face(p), clearance), slider_positions(p))


def _slider_in_beak(face, p: GripperParams):
    copies = []
    for s in slider_positions(p, 0.4):
        for beak in beak_range_deg(p, s):
            copies.append(Rot(Z=-float(beak)) * (Pos(float(s), 0) * face))
    return _union(copies)


@lru_cache(maxsize=4)
def slider_l1_in_beak(p: GripperParams):
    """Slider layer-1 plate seen from the beak, over the stroke and the beak's
    whole spring range, grown by the sweep clearance."""
    from parts.slider import l1_body
    return _slider_in_beak(grow(l1_body(p), p.sweep_clearance), p)


@lru_cache(maxsize=4)
def slider_l2_in_beak(p: GripperParams):
    """Slider's cam pin seen from the beak. (The slider's layer-2 rear section
    is itself carved clear of the beak, so it is not used here.)"""
    from parts.slider import band_y
    from shapes import circle
    pin = circle(0, band_y(p), p.cam_pin_radius + p.sweep_clearance)
    return _slider_in_beak(pin, p)


@lru_cache(maxsize=4)
def jaw_l2_in_slider(p: GripperParams):
    """Hub and beak layer-2 plates seen from the slider, over the stroke and
    the beak's spring range, grown by the sweep clearance."""
    from parts.jaw import beak_l2_parts, hub_parts
    hub = grow_union(hub_parts(p), p.sweep_clearance)
    beak = grow_union(beak_l2_parts(p), p.sweep_clearance)
    copies = []
    for s in slider_positions(p, 0.4):
        copies.append(Pos(-float(s), 0) * (Rot(Z=float(np.degrees(hub_angle(s, p)))) * hub))
        for b in beak_range_deg(p, s):
            copies.append(Pos(-float(s), 0) * (Rot(Z=float(b)) * beak))
    return _union(copies)
