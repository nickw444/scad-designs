"""TPU 95A band: a closed loop round the horn post and the frame post.

Printed flat as a racetrack of its free length; stretched over the posts at
assembly. ``band_outline`` gives the stretched shape at any lever angle for
the sweeps and the views.
"""
from __future__ import annotations

from functools import lru_cache
from math import pi

import numpy as np
from build123d import Pos, Rot

from kinematics import frame_post, free_length, horn_post, wrap_radius
from params import GripperParams
from shapes import circle, hull_of, prism


def racetrack(a, b, r_in: float, r_out: float):
    """Loop round two equal circles centred at ``a`` and ``b``."""
    outer = hull_of(circle(*a, r_out), circle(*b, r_out))
    inner = hull_of(circle(*a, r_in), circle(*b, r_in))
    return outer - inner


def band_outline(p: GripperParams, deg: float):
    h, f = horn_post(p, deg), frame_post(p)
    r_in = p.post_radius
    return racetrack(tuple(map(float, h)), tuple(map(float, f)), r_in, r_in + p.band_width)


# Alternative bands: the same loop printed shorter or longer, so it goes on
# with more or less stretch. Only the band changes; the standard band uses
# ``band_preload`` from the parameters.
BAND_VARIANTS = {'soft': 0.10, 'firm': 0.16, 'extra-firm': 0.19}


def variant_params(p: GripperParams, name: str) -> GripperParams:
    from dataclasses import replace
    return replace(p, band_preload=BAND_VARIANTS[name])


def free_centre_distance(p: GripperParams) -> float:
    return (free_length(p) - 2 * pi * wrap_radius(p)) / 2


@lru_cache(maxsize=4)
def band(p: GripperParams):
    """As printed: the free (unstretched) loop, along X."""
    d = free_centre_distance(p)
    face = racetrack((0.0, 0.0), (d, 0.0), p.post_radius, p.post_radius + p.band_width)
    return prism(face, 0.0, p.band_height)


@lru_cache(maxsize=4)
def band_stretched(p: GripperParams, deg: float):
    z0, z1 = p.band_z
    return prism(band_outline(p, deg), z0, z1)


def placed(p: GripperParams, deg: float):
    return band_stretched(p, round(float(deg), 3))


def free_shape_check(p: GripperParams) -> float:
    """Free loop's inner perimeter minus the posts' wrap: positive if the band
    must stretch to go on (it must)."""
    h, f = horn_post(p, 0.0), frame_post(p)
    return float(np.linalg.norm(f - h) - free_centre_distance(p))


__all__ = ['band', 'band_outline', 'band_stretched', 'placed', 'Pos', 'Rot']
