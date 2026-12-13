"""Swappable printed line spool: a core (flange + barrel) and a cap flange
that screws onto a threaded spigot on the barrel. No hardware.

Both halves print flat with no support, and both threads have 45° flanks and
are vertical in print. The core prints flange down. The cap prints inner
(line) face down, so the face the line bears on is the smooth bed face. The
hex bore in the core keys the spool to the spindle. The collar presses on the
cap's hub and the spigot end together, so the cap can't back off in use.
Unscrew the cap (two turns) and the old line slides off the slightly tapered
barrel as one coil.
"""
from __future__ import annotations

from math import cos, radians, sin

from build123d import Cone, Pos

from params import SpoolerParams
from parts.rotor import ELEPHANT, hex_bore, hex_mouths
from shapes import (CENTRE, bed_chamfer, cyl, external_thread, internal_ridge, lead_in, polygon, prism,
                    robust_fuse, top_chamfer)

TAPER = 0.2          # barrel radius loss toward the cap (line slides off)
CAP_HUB_R = 21.0
CAP_HUB_H = 3.0


def cap_thickness(p: SpoolerParams) -> float:
    return p.spool_flange_t + CAP_HUB_H


def spool_overall(p: SpoolerParams) -> float:
    return 2 * p.spool_flange_t + p.spool_width + CAP_HUB_H


def _barrel_top(p: SpoolerParams) -> float:
    return p.spool_flange_t + p.spool_width


def _thread_z0(p: SpoolerParams) -> float:
    """Core-frame start of the spigot thread (also the cap's phase reference)."""
    return _barrel_top(p) + 0.4


def rim_notch(p: SpoolerParams, z0, z1, angle=0.0):
    """Tapered line-keeper slot in a flange rim (pinches the loose end)."""
    R = p.spool_flange_d / 2
    a = radians(angle)
    pts = [(R + 1, -0.9), (R - 7, -0.15), (R - 7, 0.15), (R + 1, 0.9)]
    rot = [(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)) for x, y in pts]
    return prism(polygon(rot), z0 - 0.1, z1 + 0.1)


def spool_core(p: SpoolerParams):
    R = p.spool_flange_d / 2
    t = p.spool_flange_t
    rc = p.spool_core_d / 2
    top = _barrel_top(p)
    end = top + cap_thickness(p)
    rt, pitch, depth = p.spool_thread_r, p.spool_thread_pitch, p.spool_thread_depth
    body = cyl(R, 0, t)
    body = body + Pos(0, 0, t - 0.01) * Cone(rc, rc - TAPER, p.spool_width + 0.01, align=CENTRE)
    body = robust_fuse(body, cyl(rt - depth, top - 0.01, end))
    body = robust_fuse(body, external_thread(rt, pitch, _thread_z0(p), end - 0.3, depth))
    body = body - bed_chamfer(R, ELEPHANT) - top_chamfer(R, t, 0.8) - top_chamfer(rt, end, 0.8)
    body = body - hex_bore(p, -0.1, end + 0.1) - hex_mouths(p, 0, end)
    # Tie-off hole beside the barrel and the rim keeper.
    body = body - cyl(1.3, -0.1, t + 0.1, x=rc + 2.2, y=0.0)
    body = body - rim_notch(p, 0, t, 180.0)
    return body


def spool_cap(p: SpoolerParams):
    R = p.spool_flange_d / 2
    t = p.spool_flange_t
    h = cap_thickness(p)
    rt, pitch, depth = p.spool_thread_r, p.spool_thread_pitch, p.spool_thread_depth
    c = p.thread_clearance
    body = cyl(R, 0, t) + cyl(CAP_HUB_R, t - 0.01, h)
    body = body - bed_chamfer(R, ELEPHANT) - top_chamfer(R, t, 0.8) - top_chamfer(CAP_HUB_R, h, 0.8)
    body = body - cyl(rt + c, -0.1, h + 0.1)
    # The cap sits on the barrel top, so cap z = core z - barrel top: build
    # the ridge against the core thread's phase, then shift it down.
    top = _barrel_top(p)
    ridge = internal_ridge(rt, pitch, _thread_z0(p), top, top + h, depth, c)
    body = robust_fuse(body, Pos(0, 0, -top) * ridge)
    body = body - lead_in(rt + c, 0, 0.8, up=False) - lead_in(rt + c, h, 0.8, up=True)
    body = body - rim_notch(p, 0, t, 180.0)
    return body
