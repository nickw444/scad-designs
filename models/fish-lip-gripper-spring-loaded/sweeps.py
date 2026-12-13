"""Swept (union over the travel) 2D envelopes of the lever and the band.

The frame's walls are the body outline minus these envelopes, so every
clearance comes from the actual motion.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from build123d import Rot

from params import GripperParams
from shapes import circle, grow_union

OVERCLOSE = 0.3      # deg the sweep runs past closed (the closing stop is a pad)


def union_faces(faces):
    faces = list(faces)
    while len(faces) > 1:
        faces = [faces[i] + faces[i + 1] if i + 1 < len(faces) else faces[i]
                 for i in range(0, len(faces), 2)]
    return faces[0]


def heal(face, min_len: float = 0.05, r: float = 0.3):
    """Merge a small disc over every micro-edge of an envelope (only adds
    material to it, so clearances can only grow)."""
    for c in [e.center() for e in face.edges() if e.length < min_len]:
        face = face + circle(c.X, c.Y, r)
    return face


def angles_deg(p: GripperParams, step: float = 0.5) -> np.ndarray:
    lo, hi = -OVERCLOSE, p.stop_angle
    return np.linspace(lo, hi, int(np.ceil((hi - lo) / step)) + 1)


def rotated_sweep(face, angles):
    return heal(union_faces(Rot(Z=float(a)) * face for a in angles))


@lru_cache(maxsize=8)
def lever_world(p: GripperParams, clearance: float):
    """Lever's mechanism-layer plan over its whole travel."""
    from parts.lever import lever_parts
    return rotated_sweep(grow_union(lever_parts(p), clearance), angles_deg(p))


@lru_cache(maxsize=8)
def band_world(p: GripperParams, clearance: float):
    """Stretched band (its outer outline) over the travel."""
    from parts.band import band_outline
    from shapes import grow
    return union_faces(grow(band_outline(p, float(a)), clearance) for a in angles_deg(p, 1.0))
