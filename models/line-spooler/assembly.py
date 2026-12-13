"""Placed components of the spooler.

``make_assembly`` loads the spindle with either a commercial filler spool
between two cones (``load='commercial'``: filling a reel, brake dial set) or
a printed spool (``load='printed'``: stripping a reel onto it with the crank
or a drill). Hardware (M3 bolts, heat-set inserts) is modelled as plain
cylinders. A table slab is included for context and excluded from fit checks.

``theta`` turns the rotor about +X and ``dial`` sets the brake dial, so the
same function drives the rotation and brake sweeps in validate.py.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import Pos, Rot

import paths  # noqa: F401
from cad_assembly import Assembly, Component
from fasteners import (M3_HEAD_HEIGHT, M3_HEAD_RADIUS, M3_INSERT_BODY_RADIUS, M3_INSERT_LENGTH,
                       M3_THREAD_RADIUS)
from params import SpoolerParams
from parts import PARTS
from parts.rotor import adapter_for
from parts.spool import spool_overall
from parts.stand import ANCHOR_SEAT, CLAMP_REF_TABLE, anchor_site, arm, bolt_sites, clamp_screw_at
from placement import to_assembly
from shapes import cyl, cyl_x

TABLE_T = CLAMP_REF_TABLE


@dataclass(frozen=True)
class CommercialSpool:
    """Stand-in for a shop spool (default: Ø16 bore, the common Japanese size)."""
    flange_d: float = 110.0
    width: float = 54.0          # overall, flange to flange
    bore_d: float = 16.0
    barrel_d: float = 62.0
    flange_t: float = 2.0
    line_d: float = 92.0         # wound line OD

    def solid(self):
        r = self.flange_d / 2
        s = cyl(r, 0, self.flange_t) + cyl(r, self.width - self.flange_t, self.width)
        s = s + cyl(self.barrel_d / 2, 0, self.width)
        return s - cyl(self.bore_d / 2, -0.1, self.width + 0.1)

    def line(self):
        return cyl(self.line_d / 2, self.flange_t, self.width - self.flange_t) - cyl(
            self.barrel_d / 2 + 0.01, self.flange_t - 0.1, self.width)


def bolt(x_head_seat, y, z, length, direction=-1):
    """M3 cap head along X: head on the +X side of the seat when direction is -1."""
    if direction < 0:
        head = cyl_x(M3_HEAD_RADIUS, x_head_seat, x_head_seat + M3_HEAD_HEIGHT, y, z)
        shank = cyl_x(M3_THREAD_RADIUS, x_head_seat - length, x_head_seat, y, z)
    else:
        head = cyl_x(M3_HEAD_RADIUS, x_head_seat - M3_HEAD_HEIGHT, x_head_seat, y, z)
        shank = cyl_x(M3_THREAD_RADIUS, x_head_seat, x_head_seat + length, y, z)
    return head + shank


def insert(x_mouth, y, z, direction=-1):
    """Heat-set insert pressed in from x_mouth toward ``direction``."""
    x0, x1 = sorted((x_mouth, x_mouth + direction * M3_INSERT_LENGTH))
    return cyl_x(M3_INSERT_BODY_RADIUS, x0, x1, y, z) - cyl_x(1.5, x0 - 0.1, x1 + 0.1, y, z)


# Shop spools the checks mount: a small US filler spool, the default, and a bulk spool.
SHOP_SPOOLS = {
    'filler-10mm': CommercialSpool(flange_d=89.0, width=22.0, bore_d=10.0, barrel_d=40.0, line_d=80.0),
    'spool-16mm': CommercialSpool(),
    'bulk-45mm': CommercialSpool(flange_d=140.0, width=60.0, bore_d=45.0, barrel_d=80.0, line_d=126.0),
}


def rotor_components(p: SpoolerParams, theta: float, load: str, explode: float = 0.0,
                     hardware: bool = True, crank: bool = False, commercial: CommercialSpool | None = None,
                     guide: bool = False):
    ys, zs = p.axis
    e = explode
    out = []

    def add(name, part, shape):
        out.append(Component(name, part, shape))

    add('spindle', 'spindle', Pos(0, ys, zs) * Rot(X=theta) * PARTS['spindle'](p))
    add('sleeve', 'sleeve', Pos(1.0 * e, 0, 0) * to_assembly('sleeve', PARTS['sleeve'](p), p, ys, zs, theta))
    add('drum-ring', 'drum-ring', Pos(0, 0, 1.5 * e) * to_assembly('drum-ring', PARTS['drum-ring'](p), p, ys, zs, theta))
    add('cap-nut', 'cap-nut', Pos(-1.0 * e, 0, 0) * to_assembly('cap-nut', PARTS['cap-nut'](p), p, ys, zs, theta))
    x = p.x_backstop
    if load == 'printed':
        add('spool-core', 'spool-core',
            Pos(1.6 * e, 0, 0) * to_assembly('spool-core', PARTS['spool-core'](p), p, ys, zs, theta, x0=x))
        x_cap = x + p.spool_flange_t + p.spool_width
        add('spool-cap', 'spool-cap',
            Pos(2.2 * e, 0, 0) * to_assembly('spool-cap', PARTS['spool-cap'](p), p, ys, zs, theta, x0=x_cap))
        x_collar = x + spool_overall(p)
        if guide:
            from parts.guide import cam_length, x_cam
            add('cam-sleeve', 'cam-sleeve',
                Pos(2.9 * e, 0, 0) * to_assembly('cam-sleeve', PARTS['cam-sleeve'](p), p, ys, zs, theta, x0=x_cam(p)))
            x_collar = x_cam(p) + cam_length(p)
    else:
        spool = commercial or CommercialSpool()
        kind, seat, _ = adapter_for(p, spool.bore_d)
        if kind is None:
            raise ValueError(f'no adapter centres a Ø{spool.bore_d} bore')
        if kind != 'bare':
            add('cone-rear', kind, Pos(1.4 * e, 0, 0) * to_assembly('cone', PARTS[kind](p), p, ys, zs, theta, x0=x))
        x_sp = x + seat
        body = Pos(x_sp, ys, zs) * Rot(Y=90) * spool.solid()
        line = Pos(x_sp, ys, zs) * Rot(Y=90) * spool.line()
        add('filler-spool', 'filler-spool', Pos(2.2 * e, 0, 0) * body)
        add('line', 'line', Pos(2.2 * e, 0, 0) * line)
        x_collar = x_sp + spool.width + seat
        if kind != 'bare':
            add('cone-front', kind, Pos(3.0 * e, 0, 0) * (Pos(x_collar, ys, zs) * Rot(Y=-90) * Rot(Z=-theta)
                                                       * PARTS[kind](p)))
    add('collar', 'collar', Pos(3.6 * e, 0, 0) * to_assembly('collar', PARTS['collar'](p), p, ys, zs, theta,
                                                              x0=x_collar))
    # Thumbscrew (M3 x 20) through the collar's insert, tip on a spindle flat;
    # its knob is pressed onto the cap head. Points -Z at theta = 0.
    xc = x_collar + p.collar_length / 2
    from parts.rotor import THUMB_KNOB_H, thumb_knob_floor
    head_top = p.hex_af / 2 + 20.0 + M3_HEAD_HEIGHT
    knob_base = head_top - M3_HEAD_HEIGHT - thumb_knob_floor()
    place = Pos(xc, ys, zs) * Rot(X=theta) * Rot(X=180)
    add('thumb-knob', 'thumb-knob', Pos(3.6 * e, 0, -0.6 * e) * place * Pos(0, 0, knob_base) * PARTS['thumb-knob'](p))
    if hardware:
        screw = (cyl(M3_HEAD_RADIUS, head_top - M3_HEAD_HEIGHT, head_top)
                 + cyl(M3_THREAD_RADIUS, head_top - M3_HEAD_HEIGHT - 20.0, head_top - M3_HEAD_HEIGHT))
        add('thumbscrew', 'bolt', Pos(3.6 * e, 0, -0.6 * e) * place * screw)
    if crank:
        add('crank-arm', 'crank-arm', Pos(-2.0 * e, 0, 0) * to_assembly('crank-arm', PARTS['crank-arm'](p), p, ys, zs, theta))
    return out


def dial_components(p: SpoolerParams, dial_deg: float, explode=0.0, hardware=True):
    a = arm(p)
    e = explode
    out = [Component('dial-cam', 'dial-cam',
                     Pos(0, 0, 1.5 * e) * to_assembly('dial-cam', PARTS['dial-cam'](p), p, a.cam_y, a.cam_z,
                                                      -dial_deg)),
           Component('dial-knob', 'dial-knob',
                     Pos(-1.6 * e, 0, 0) * to_assembly('dial-knob', PARTS['dial-knob'](p), p, a.cam_y, a.cam_z,
                                                       -dial_deg))]
    if hardware:
        x_seat = -p.axial_play - 11.0 + M3_HEAD_HEIGHT + 0.2
        out.append(Component('dial-bolt', 'bolt',
                             Pos(-2.2 * e, 0, 0) * bolt(x_seat, a.cam_y, a.cam_z, 10.0, direction=+1)))
        if p.fixings == 'insert':
            x_mouth = -p.axial_play - 5.0
            out.append(Component('dial-insert', 'insert',
                                 Pos(-0.8 * e, 0, 0) * insert(x_mouth, a.cam_y, a.cam_z, direction=+1)))
    return out


def stand_components(p: SpoolerParams, explode=0.0, hardware=True, table=True, table_t=TABLE_T):
    e = explode
    out = [Component('rear-plate', 'rear-plate', Pos(-0.6 * e, 0, 0) * PARTS['rear-plate'](p)),
           Component('front-plate', 'front-plate', Pos(0.6 * e, 0, 0) * PARTS['front-plate'](p)),
           Component('clamp-nut', 'clamp-nut', Pos(0, 0, -0.5 * e) * PARTS['clamp-nut'](p)),
           Component('clamp-screw', 'clamp-screw', Pos(0, 0, -1.2 * e) * clamp_screw_at(p, table_t))]
    if hardware:
        xm = (p.x_gap0 + p.x_gap1) / 2
        for i, (y, z) in enumerate(bolt_sites(p)):
            out.append(Component(f'joint-bolt-{i}', 'bolt', Pos(1.4 * e, 0, 0) * bolt(p.x_front - 5.0, y, z, 20.0)))
            if p.fixings == 'insert':
                out.append(Component(f'joint-insert-{i}', 'insert', Pos(-0.3 * e, 0, 0) * insert(xm, y, z)))
        ay, az = anchor_site(p)
        out.append(Component('anchor-bolt', 'bolt', Pos(1.4 * e, 0, 0) * bolt(p.arm_x[0] + ANCHOR_SEAT, ay, az, 20.0)))
        if p.fixings == 'insert':
            out.append(Component('anchor-insert', 'insert', Pos(-0.3 * e, 0, 0) * insert(p.arm_x[0] - 0.2, ay, az)))
    if table:
        from shapes import box
        out.append(Component('table', 'table', box(-70, 190, 0, 230, -table_t, 0)))
    return out


def guide_components(p: SpoolerParams, theta: float, explode=0.0, hardware=True):
    """Rail, bracket (and its two bolts) and the slider at the follower
    position for rotor angle theta."""
    from parts.guide import bracket_bolts, guide_slider, pin_x
    e = explode
    out = [Component('guide-bracket', 'guide-bracket', Pos(0, 0, 1.2 * e) * PARTS['guide-bracket'](p)),
           Component('guide-rail', 'guide-rail', Pos(0, 0, 1.8 * e) * PARTS['guide-rail'](p)),
           Component('guide-slider', 'guide-slider',
                     Pos(0, 0, 2.6 * e) * guide_slider(p, float(pin_x(p, theta))))]
    if hardware:
        from parts.guide import bracket_face
        for i, (y, z) in enumerate(bracket_bolts(p)):
            out.append(Component(f'guide-bolt-{i}', 'bolt',
                                 Pos(0.6 * e, 0, 1.2 * e) * bolt(bracket_face(p), y, z, 10.0)))
    return out


def make_assembly(p: SpoolerParams | None = None, *, theta=0.0, dial=0.0, load='printed', crank=True,
                  explode=0.0, hardware=True, table=True, guide=False,
                  commercial: CommercialSpool | None = None) -> Assembly:
    p = p or SpoolerParams()
    items = stand_components(p, explode, hardware, table)
    items += rotor_components(p, theta, load, explode, hardware, crank, commercial, guide and load == 'printed')
    if guide and load == 'printed':
        items += guide_components(p, theta, explode, hardware)
    items += dial_components(p, dial, explode, hardware)
    return Assembly(tuple(items))
