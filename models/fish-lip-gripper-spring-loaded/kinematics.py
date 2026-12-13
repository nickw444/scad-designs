"""Lever motion and the TPU band spring.

The lever turns about the pivot pin at the origin: 0 is closed (on the
closing stop), + opens. A loop of TPU 95A runs from a post on the lever's
horn, straight above the pivot, forward along the handle to a post on the
frame. Opening swings the horn back, stretching the band; the band's pull,
above the pivot, turns the lever closed.

The band is modelled as two straight strands plus half wraps round equal
posts, linear in strain (``tpu_modulus``). Printed TPU 95A is stiffer at
small strain and softens past about 30 %, so the forces are estimates; the
validator keeps the strain where the linear model is fair.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, pi, radians, sin

import numpy as np

from params import GripperParams


def rot(points, deg: float) -> np.ndarray:
    a = radians(deg)
    c, s = cos(a), sin(a)
    pts = np.asarray(points, float)
    return pts @ np.array([[c, s], [-s, c]])


def horn_post(p: GripperParams, deg: float) -> np.ndarray:
    return rot([0.0, p.horn_radius], deg)


def frame_post(p: GripperParams) -> np.ndarray:
    return np.array([p.band_post_x, p.horn_radius])


def wrap_radius(p: GripperParams) -> float:
    """Strand centre-line radius round a post."""
    return p.post_radius + p.band_width / 2


def loop_length(p: GripperParams, deg: float) -> float:
    d = np.linalg.norm(frame_post(p) - horn_post(p, deg))
    return 2 * d + 2 * pi * wrap_radius(p)


def free_length(p: GripperParams) -> float:
    """Centre-line length of the band as printed."""
    return loop_length(p, 0.0) / (1 + p.band_preload)


def strain(p: GripperParams, deg: float) -> float:
    return loop_length(p, deg) / free_length(p) - 1


def band_tension(p: GripperParams, deg: float) -> float:
    """Pull of the whole band (both strands) on each post, N."""
    return 2 * p.tpu_modulus * p.band_width * p.band_height * max(strain(p, deg), 0.0)


def closing_torque(p: GripperParams, deg: float) -> float:
    """Band torque turning the lever closed (N.mm, + closes)."""
    h, f = horn_post(p, deg), frame_post(p)
    u = (f - h) / np.linalg.norm(f - h)
    force = band_tension(p, deg) * u
    return -float(h[0] * force[1] - h[1] * force[0])


def point_travel(r: float, deg: float) -> float:
    return r * radians(deg)


@dataclass
class SpringState:
    deg: float
    strain: float
    stress_mpa: float
    tension_n: float
    torque_nmm: float


def spring_state(p: GripperParams, deg: float) -> SpringState:
    e = strain(p, deg)
    return SpringState(deg, e, p.tpu_modulus * e, band_tension(p, deg), closing_torque(p, deg))


def clamp_force(p: GripperParams, deg: float, x: float) -> float:
    """Force the upper jaw presses down at distance ``x`` ahead of the pivot."""
    return closing_torque(p, deg) / x


def hook_x(p: GripperParams) -> float:
    return (p.hook_back_x + p.jaw_tip_x) / 2


def finger_x(p: GripperParams) -> float:
    """Centre of the fingers on the trigger."""
    return (p.trigger_start_x + p.trigger_front_x) / 2 + 8.0


def trigger_force(p: GripperParams, deg: float) -> float:
    return closing_torque(p, deg) / finger_x(p)


if __name__ == '__main__':
    params = GripperParams()
    for d in (0.0, params.open_angle / 2, params.open_angle, params.stop_angle):
        s = spring_state(params, d)
        print(f'{d:5.1f} deg: strain {s.strain:.3f}, {s.stress_mpa:.1f} MPa, band {s.tension_n:.0f} N, '
              f'torque {s.torque_nmm:.0f} N.mm, hook {clamp_force(params, d, hook_x(params)):.1f} N, '
              f'trigger {trigger_force(params, d):.1f} N')
    print(f'band free length {free_length(params):.1f} mm, tip opening '
          f'{point_travel(params.jaw_tip_x, params.open_angle):.1f} mm')
