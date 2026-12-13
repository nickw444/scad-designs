"""Printable part registry and print poses.

Each builder returns the part in assembly coordinates (jaw closed, slider at
its own origin). ``print_pose`` turns it onto the bed in the orientation the
README specifies, with the minimum Z at 0.
"""
from __future__ import annotations

from build123d import Pos, Rot

from params import GripperParams
from parts.frame import frame, lid
from parts.jaw import jaw_hub, jaw_spring, upper_jaw
from parts.slider import slider

PARTS = {
    'frame': frame,
    'lid': lid,
    'jaw-hub': jaw_hub,
    'upper-jaw': upper_jaw,
    'jaw-spring': jaw_spring,
    'thumb-slider': slider,
}

MATERIAL = {name: 'PETG' for name in PARTS} | {'jaw-spring': 'TPU 95A'}

# Bed face for each part: which assembly face goes down.
FLIP = {
    'frame': False,        # floor outer face on the bed
    'lid': False,          # inner (mating) face on the bed; counterbores open upward
    'jaw-hub': False,      # flat plate
    'upper-jaw': False,    # layer-1 face on the bed; the full-depth beak and lug stand up
    'jaw-spring': False,   # flat ring
    'thumb-slider': False, # layer-1 face on the bed; pin, rear section and pad stand up
}


def print_pose(name: str, shape, p: GripperParams | None = None):
    if FLIP[name]:
        shape = Rot(X=180) * shape
    box = shape.bounding_box()
    return Pos(-box.center().X, -box.center().Y, -box.min.Z) * shape


def build_part(name: str, p: GripperParams):
    return PARTS[name](p)
