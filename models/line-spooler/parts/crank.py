"""One-piece hand crank for the drive stub.

The arm prints flat on its stand-side face. The hex socket hub and the fixed
handle peg both rise from it, so nothing overhangs and no hardware is needed.
The peg is rounded at its tip and smooth, so it turns easily in a loose
grip.
"""
from __future__ import annotations

from params import SpoolerParams
from parts.rotor import ELEPHANT
from shapes import bed_chamfer, box, cyl, hexagon, prism, top_chamfer


def crank_arm(p: SpoolerParams):
    t, w, R = p.crank_arm_t, p.crank_arm_w, p.crank_radius
    arm = box(0, R, -w / 2, w / 2, 0, t) + cyl(w / 2, 0, t) + cyl(w / 2, 0, t, x=R)
    hub_h = p.crank_hub_depth + 2.0
    arm = arm + cyl(p.crank_hub_r, 0, hub_h)
    arm = arm - bed_chamfer(p.crank_hub_r, ELEPHANT)
    arm = arm - prism(hexagon(p.hex_af + 2 * p.hex_snug, flat_y=False), -0.1, hub_h + 0.1)
    arm = arm - top_chamfer(p.crank_hub_r, hub_h, 0.8)
    top = t + p.crank_handle_len
    handle = cyl(p.crank_handle_r, t - 0.01, top) - top_chamfer(p.crank_handle_r, top, 2.0)
    arm = arm + Pos_x(R, handle)
    return arm


def Pos_x(x, shape):
    from build123d import Pos
    return Pos(x, 0, 0) * shape
