"""Cam kinematics: thumb slider -> upper jaw, with a straight locking dwell.

The slider carries a pin at ``(s, h)`` (``h = cam_pin_height``) and slides
along X. The upper jaw pivots on ``A = (0, 0)``; positive ``phi`` is the open
direction (counter-clockwise, tip up) and ``phi = 0`` is closed.

Motion law
----------
Over the drive the slot is radial in the jaw (a Scotch yoke): the jaw follows
the pin's polar angle exactly, so the pin force is always tangential to the
jaw's rotation (zero pressure angle). A smoothstep then blends the jaw's rate
to zero, and over the final ``dwell_length`` the slot is a straight segment
parallel to the slide. In that dwell the jaw cannot rotate and any torque on
it reaches the pin as a force perpendicular to the slide, which carries no
component along the slide. Jaw load cannot push the slider back, whatever the
friction.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from params import GripperParams


def rot2(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s], [s, c]])


def _weight(s, p: GripperParams):
    x = np.clip((np.asarray(s, float) - p.blend_start) / p.blend_length, 0.0, 1.0)
    return 1.0 - (3 * x ** 2 - 2 * x ** 3)


@lru_cache(maxsize=16)
def _table(p: GripperParams):
    h = p.cam_pin_height
    s = np.linspace(-80.0, p.stroke_end, 40001)
    rate = _weight(s, p) * h / (s ** 2 + h ** 2)          # -dphi/ds
    # phi(s) = integral from s to stroke_end of rate
    seg = 0.5 * (rate[1:] + rate[:-1]) * np.diff(s)
    phi = np.concatenate([np.cumsum(seg[::-1])[::-1], [0.0]])
    return s, phi, rate


def jaw_angle(s, p: GripperParams):
    """Upper-jaw angle (radians, + = open) for slider pin X ``s``."""
    table_s, table_phi, _ = _table(p)
    return np.interp(s, table_s, table_phi)


def jaw_rate(s, p: GripperParams):
    """-dphi/ds: jaw closing rotation per mm of forward slide (rad/mm)."""
    table_s, _, rate = _table(p)
    return np.interp(s, table_s, rate)


def stop_angle(p: GripperParams) -> float:
    """Throat-stop angle of the beak (radians, + = open of the cam's closed
    angle). The hub reaches the cam's closed angle; the beak rests on the stop,
    so the TPU spring between them stays wound and both are held without play."""
    return float(np.radians(p.beak_stop_angle))


def hub_angle(s, p: GripperParams):
    """Hub (cam-driven part of the upper jaw) angle: exactly the cam law."""
    return jaw_angle(s, p)


def physical_angle(s, p: GripperParams):
    """Beak angle with no load on it: it follows the hub on the hub's catch
    until the throat stop holds it."""
    return np.maximum(hub_angle(s, p), stop_angle(p))


def beak_limit_angle(s, p: GripperParams):
    """Most open the beak can be pushed (hard limit of its spring travel)."""
    return hub_angle(s, p) + np.radians(p.beak_travel)


def stroke(p: GripperParams) -> tuple[float, float]:
    """Slider pin X at fully open and at locked."""
    table_s, table_phi, _ = _table(p)
    if table_phi[0] < p.open_rad:
        raise ValueError('opening angle not reachable within the table')
    s_open = float(np.interp(-p.open_rad, -table_phi, table_s))
    return s_open, p.stroke_end


def dwell_start(p: GripperParams) -> float:
    return p.blend_start + p.blend_length


def stroke_samples(p: GripperParams, n: int) -> np.ndarray:
    s_open, s_lock = stroke(p)
    return np.linspace(s_open, s_lock, n)


def pin_world(s: float, p: GripperParams) -> np.ndarray:
    return np.array([s, p.cam_pin_height])


def pin_in_jaw(s, p: GripperParams) -> np.ndarray:
    """Pin centre expressed in the jaw's (closed-pose) frame."""
    s = np.atleast_1d(np.asarray(s, float))
    phi = jaw_angle(s, p)
    c, si = np.cos(-phi), np.sin(-phi)
    x, y = s, np.full_like(s, p.cam_pin_height)
    return np.stack([c * x - si * y, si * x + c * y], 1)


def slot_path(p: GripperParams, n: int = 241) -> np.ndarray:
    """Pin centre path in the jaw frame, extended at both ends by the margin."""
    pts = pin_in_jaw(stroke_samples(p, n), p)
    ends = []
    for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        d = a - b
        ends.append(a + d / np.linalg.norm(d) * p.slot_end_margin)
    return np.vstack([ends[0], pts, ends[1]])


@dataclass
class Transmission:
    s: np.ndarray
    phi_deg: np.ndarray
    rate_deg_per_mm: np.ndarray
    pressure_deg: np.ndarray
    backdrive_n_per_nm: np.ndarray  # slider axial force per N.m of jaw torque


def transmission(p: GripperParams, n: int = 601) -> Transmission:
    """Frictionless force transmission along the stroke.

    ``pressure_deg``: angle between the slot-wall normal (the pin force) and
    the jaw's velocity at the pin; 0 is ideal, the blend peaks below 50.
    ``backdrive_n_per_nm``: axial slider force produced by 1 N.m of jaw torque
    (virtual work: F = tau * dphi/ds). Zero means the jaw cannot back-drive the
    slider at that point; it is exactly zero across the dwell.
    """
    s = stroke_samples(p, n)
    phi = jaw_angle(s, p)
    rate = jaw_rate(s, p)
    path = pin_in_jaw(s, p)
    tangent = np.gradient(path, axis=0)
    c, si = np.cos(phi), np.sin(phi)
    tw = np.stack([c * tangent[:, 0] - si * tangent[:, 1],
                   si * tangent[:, 0] + c * tangent[:, 1]], 1)
    normal = np.stack([-tw[:, 1], tw[:, 0]], 1)
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    vel = np.stack([-np.full_like(s, p.cam_pin_height), s], 1)
    vel /= np.linalg.norm(vel, axis=1)[:, None]
    pressure = np.degrees(np.arccos(np.clip(np.abs((normal * vel).sum(1)), 0, 1)))
    # In the dwell the jaw does not move; the pressure angle is undefined there.
    pressure[rate < 1e-6] = np.nan
    return Transmission(s, np.degrees(phi), np.degrees(rate), pressure,
                        rate * 1000.0)


if __name__ == '__main__':
    params = GripperParams()
    s0, s1 = stroke(params)
    t = transmission(params)
    print(f'stroke {s0:.2f} -> {s1:.2f} mm ({s1 - s0:.1f} mm); dwell from {dwell_start(params):.1f}')
    print(f'max drive pressure angle {np.nanmax(t.pressure_deg):.1f} deg')
    path = slot_path(params)
    print(f'slot radius {np.linalg.norm(path, axis=1).min():.1f}..{np.linalg.norm(path, axis=1).max():.1f}')
