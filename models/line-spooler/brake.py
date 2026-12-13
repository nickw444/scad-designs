"""Brake model: dial angle -> leaf deflection -> shoe force -> drag -> line tension.

* The dial cam is a spiral; the flat top of the leaf follows it. The leaf tip
  moves by the cam's support function (its extent toward the leaf) relative
  to dial zero. This is computed from the same profile points the CAD lobe
  is built from.
* The shoe pushes the drum down through the journal clearance before it
  grips, so the gap it has to close is ``arm_gap0 + journal_clearance``.
* The leaf is a cantilever (root at the anchor block): shoe at ``arm_shoe``,
  cam contact at ``arm_length``. Until the shoe gap closes the leaf bends
  freely. After that the shoe is a prop on the drum, and the shoe force
  follows from two-point influence coefficients.
* Drag torque is the shoe friction at the drum radius plus the friction of
  the two journals, which carry the reaction: T = mu * R * (r_drum + r_journal).
"""
from __future__ import annotations

from dataclasses import dataclass
from math import radians

import numpy as np

from params import SpoolerParams
from parts.rotor import cam_profile_points

E_PETG = 1600.0          # MPa, Prusament PETG datasheet (1.5-1.6 GPa)
MU = (0.2, 0.3, 0.4)     # PETG on PETG, dry: low / nominal / high (no reliable source; see RESEARCH.md)


def support(p: SpoolerParams, dial_deg) -> np.ndarray:
    """Extent of the lobe toward the leaf (local -x) at each dial angle."""
    pts = np.array(cam_profile_points(p, 1441))
    out = []
    for d in np.atleast_1d(dial_deg):
        a = radians(d)
        x = pts[:, 0] * np.cos(a) - pts[:, 1] * np.sin(a)
        out.append(float((-x).max()))
    return np.array(out)


def lift(p: SpoolerParams, dial_deg) -> np.ndarray:
    return support(p, dial_deg) - support(p, [0.0])[0]


def leaf_ei(p: SpoolerParams) -> float:
    b = p.arm_x[1] - p.arm_x[0]
    return E_PETG * b * p.arm_t ** 3 / 12.0


def _f(x, s, ei):
    """Cantilever deflection at x from a unit load at s (root at 0)."""
    if x <= s:
        return x * x * (3 * s - x) / (6 * ei)
    return s * s * (3 * x - s) / (6 * ei)


@dataclass
class BrakeState:
    dial: np.ndarray
    tip: np.ndarray          # imposed tip (cam) displacement, mm
    shoe_force: np.ndarray   # N
    cam_force: np.ndarray    # N
    root_moment: np.ndarray  # N mm (max |M| along the leaf)
    stress: np.ndarray       # MPa
    contact_dial: float      # dial angle at which the shoe touches


def effective_gap(p: SpoolerParams) -> float:
    return p.arm_gap0 + p.journal_clearance


def brake_curve(p: SpoolerParams, dial=None, gap0=None) -> BrakeState:
    dial = np.linspace(0, p.cam_sweep, 301) if dial is None else np.asarray(dial, float)
    g0 = effective_gap(p) if gap0 is None else gap0
    ei = leaf_ei(p)
    a_s, a_c = p.arm_shoe, p.arm_length
    f_cc, f_ss, f_cs = _f(a_c, a_c, ei), _f(a_s, a_s, ei), _f(a_s, a_c, ei)
    tip = lift(p, dial)
    R = np.zeros_like(tip)
    P = np.zeros_like(tip)
    contact_tip = g0 * f_cc / f_cs
    for i, d in enumerate(tip):
        if d <= contact_tip:
            P[i] = d / f_cc
            continue
        A = np.array([[f_cc, -f_cs], [f_cs, -f_ss]])
        P[i], R[i] = np.linalg.solve(A, [d, g0])
    b = p.arm_x[1] - p.arm_x[0]
    m_root = np.abs(P * a_c - R * a_s)
    m_shoe = np.abs(P * (a_c - a_s))
    M = np.maximum(m_root, m_shoe)
    sigma = 6 * M / (b * p.arm_t ** 2)
    hit = np.flatnonzero(tip > contact_tip)
    contact = float(dial[hit[0]]) if len(hit) else float('nan')
    return BrakeState(dial, tip, R, P, M, sigma, contact)


def drag_torque(p: SpoolerParams, shoe_force, mu=MU[1]):
    """N mm."""
    return mu * np.asarray(shoe_force) * (p.drum_r + p.journal_r)


def self_locking_margin(p: SpoolerParams, mu=MU[0]) -> float:
    """Worst ratio of resisting friction moment to back-driving moment over
    the dial range (>1 means the leaf cannot turn the dial back)."""
    th = np.linspace(1, p.cam_sweep - 1, 300)
    h = support(p, th)
    dh = np.gradient(h, np.radians(th))         # mm per rad: contact offset from the axis
    resist = mu * (h + p.cam_shaft_r)
    return float(np.min(resist / np.maximum(np.abs(dh), 1e-9)))
