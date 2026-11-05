"""Printable part registry for a parameter set.

Builders return solids in assembly coordinates; ``print_pose`` turns each one
face-down for printing (decorative face on the bed, sleeve or lip upward).
"""
from __future__ import annotations

from build123d import Pos, Rot

from params import VentParams
from parts.louvre import louvre_face_full, louvre_face_left, louvre_face_right
from parts.trim import trim_frame_full, trim_frame_pieces

LOUVRE = 'louvre'
TRIM = 'trim'


def part_builders(p: VentParams) -> dict[str, tuple[str, object]]:
    """Map export name -> (family, zero-argument builder)."""
    if p.is_split:
        builders = {
            'louvre-face-groove': (LOUVRE, lambda: louvre_face_left(p)),
            'louvre-face-tongue': (LOUVRE, lambda: louvre_face_right(p)),
        }
        n = len(trim_frame_pieces(p))
        for i in range(n):
            builders[f'trim-frame-{i + 1}-of-{n}'] = (TRIM, lambda i=i: trim_frame_pieces(p)[i])
        return builders
    return {
        'louvre-face': (LOUVRE, lambda: louvre_face_full(p)),
        'trim-frame': (TRIM, lambda: trim_frame_full(p)),
    }


def print_pose(family: str, shape, p: VentParams):
    """Place a part with its room/cupboard face on the bed at Z = 0."""
    if family == LOUVRE:
        return Pos(0, 0, -p.face_z) * shape
    return Pos(0, 0, p.trim_face_z) * Rot(X=180) * shape
