"""Where each local-frame part sits in the assembly frame.

``to_assembly`` maps a part's local frame (axis +Z, bed at z = 0) onto a
station axis at (y, z); ``from_assembly`` is its inverse. Parts whose local +Z
points rearward (toward the drive end) are flipped.
"""
from __future__ import annotations

from build123d import Location, Pos, Rot

from params import SpoolerParams


def frame(name: str, p: SpoolerParams, x0: float | None = None):
    """(x0, flip) for a part: x0 is the assembly X of local z = 0."""
    table = {
        'sleeve': (p.x_backstop, True),
        'cap-nut': (p.x_cap_rear, False),
        'drum-ring': (p.x_drum[0], False),
        'dial-cam': (p.x_drum[1], True),
        'dial-knob': (-p.axial_play - 11.0, False),
        'crank-arm': (p.x_cap_rear - 2.0, True),
    }
    if name in table:
        base, flip = table[name]
        return (base if x0 is None else x0), flip
    if x0 is None:
        raise KeyError(f'{name} needs an explicit x0')
    return x0, name in FLIPPED


FLIPPED: set[str] = set()


def location(name: str, p: SpoolerParams, y: float, z: float, spin: float = 0.0,
             x0: float | None = None) -> Location:
    """``spin`` is the turn about assembly +X (right hand), whichever way
    the part's local frame faces."""
    x, flip = frame(name, p, x0)
    turn = Rot(Y=-90) if flip else Rot(Y=90)
    return Pos(x, y, z) * turn * Rot(Z=-spin if flip else spin)


def to_assembly(name, shape, p, y, z, spin=0.0, x0=None):
    return location(name, p, y, z, spin, x0) * shape


def from_assembly(name, shape, p, y, z, spin=0.0, x0=None):
    return location(name, p, y, z, spin, x0).inverse() * shape
