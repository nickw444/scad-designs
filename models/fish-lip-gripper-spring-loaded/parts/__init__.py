"""Printable part registry and print poses.

Each builder returns the part in assembly coordinates (lever closed; the band
as printed, flat at the origin). ``print_pose`` puts it on the bed in the
orientation the README specifies, with the minimum Z at 0.
"""
from __future__ import annotations

from build123d import Pos, Rot

from params import GripperParams
from parts.band import band
from parts.frame import cover, frame
from parts.lever import lever

PARTS = {
    'frame': frame,
    'cover': cover,
    'lever': lever,
    'band': band,
}

MATERIAL = {name: 'PETG' for name in PARTS} | {'band': 'TPU 95A'}

# Bed face for each part: which assembly face goes down.
FLIP = {
    'frame': False,   # floor's outer face on the bed
    'cover': False,   # inner (mating) face on the bed; counterbores open upward
    'lever': False,   # frame-side face on the bed; the band post and thick trigger stand up
    'band': False,    # flat loop
}


def print_pose(name: str, shape, p: GripperParams | None = None):
    if FLIP[name]:
        shape = Rot(X=180) * shape
    box = shape.bounding_box()
    return Pos(-box.center().X, -box.center().Y, -box.min.Z) * shape


def build_part(name: str, p: GripperParams):
    return PARTS[name](p)
