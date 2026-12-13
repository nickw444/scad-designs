"""The stand: two side plates, a brake flexure per station, a table clamp.

Both plates are one (Y, Z) profile extruded along X, so each prints flat on
its outer face. Every bore (sleeve journals, dial shafts, joining bolts) is
then a vertical hole, and every load (line pull, clamp, brake) bends the
plates in the plane of their layers.

* Rear plate (X 0..8): journal bore, dial-shaft bore, the dial stop
  groove (recessed into its outer/bed face), heat-set insert bosses.
* Front plate (X 30..38): journal bore and the brake flexure. The flexure
  is a 3.5 mm leaf cut free of the plate by a slot and standing 28 mm
  tall from the plate's outer face back into the gap, over the drum ring.
  The dial cam presses the leaf tip; a shoe midway along presses the drum.
* Clamp: the plates' C-profile hooks under the table edge. A printed nut
  block, keyed into pockets in both plates, takes the printed clamp screw.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, radians, sin

from build123d import Circle, Plane, Pos, Rectangle, Rot, make_hull

from fasteners import M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS
from params import SpoolerParams
from parts.rotor import ELEPHANT, dial_lug_angle_deg
from shapes import (robust_fuse, box, cyl, cyl_x, external_thread, lead_in, prism,
                    yz_prism)

BOSS_R = 4.5
ANCHOR_SEAT = 12.0      # anchor bolt head seat above the leaf's back face: ~7.7 mm of thread
POCKET = 3.0            # nut-block key depth into each plate
KEY_INSET = 3.0         # keys stop this far inside the jaw's top and bottom: closed pockets hold the nut
CLAMP_NUT_W = 20.0      # nut block along Y
CLAMP_SCREW_LEN = 62.0
CLAMP_HANDLE_H = 9.0
CLAMP_REF_TABLE = 25.0  # table thickness at which the nut thread is cut in phase


# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Arm:
    d: int               # +1: the leaf runs toward +Y from its root
    root_y: float
    shoe_y: float
    tip_y: float
    bottom: float        # underside of the leaf (the shoe hangs below)
    top: float
    cam_y: float
    cam_z: float


def arm(p: SpoolerParams) -> Arm:
    """The brake leaf runs outboard (toward -Y) from an anchor near the table
    edge, so its dial sits at the stand's outer top corner."""
    ys, zs = p.axis
    d = -1
    root = ys - d * p.arm_shoe
    tip = root + d * p.arm_length
    bottom = zs + p.drum_r + p.arm_gap0 + p.shoe_h
    top = bottom + p.arm_t
    from brake import support
    return Arm(d, root, ys, tip, bottom, top, tip, top + float(support(p, [0.0])[0]) + 0.05)


def jaw_top(p):
    return -p.table_max


def jaw_bottom(p):
    return -p.table_max - p.jaw


def clamp_jaw_end(p):
    return p.clamp_y + CLAMP_NUT_W / 2 + 2 * BOSS_R + 4.0


ANCHOR_W = 14.0


def anchor_face_box(p: SpoolerParams):
    a = arm(p)
    y0, y1 = sorted((a.root_y, a.root_y - a.d * ANCHOR_W))
    return y0, y1, a.bottom - 7.0, a.top + 6.0


def anchor_site(p: SpoolerParams) -> tuple[float, float]:
    """Joining bolt through the flexure anchor block."""
    y0, y1, z0, z1 = anchor_face_box(p)
    return ((y0 + y1) / 2, (z0 + z1) / 2)


def bolt_sites(p: SpoolerParams) -> list[tuple[float, float]]:
    ys, zs = p.axis
    a = arm(p)
    return [
        (-p.spine / 2, 9.0),                       # over the spine
        (p.base_length - 6.0, 9.0),                # base, inner end
        (-p.spine / 2, jaw_bottom(p) + 7.0),       # spine foot
        (clamp_jaw_end(p) - 6.0, jaw_bottom(p) + 7.0),   # jaw tip
        (ys + 5.0, a.cam_z + 4.0),                 # over the drum
        (ys + 12.0, zs - 34.0),                    # under the drum
    ]


# ---------------------------------------------------------------------------
def _rect(y0, y1, z0, z1):
    return Pos((y0 + y1) / 2, (z0 + z1) / 2) * Rectangle(y1 - y0, z1 - z0)


def _circ(y, z, r):
    return Pos(y, z) * Circle(r)


def _hull(*faces):
    edges = []
    for f in faces:
        edges += f.edges()
    return make_hull(edges)


def outline(p: SpoolerParams):
    ys, zs = p.axis
    a = arm(p)
    rb = p.boss_r
    jb, jt = jaw_bottom(p), jaw_top(p)
    ay, az = anchor_site(p)
    cam = _circ(a.cam_y, a.cam_z, 13.0)
    station = _circ(ys, zs, rb)
    anchor = _circ(ay, az, 12.0)
    foot = _rect(-p.spine, 24.0, 0, 18)
    shape = _rect(-p.spine, p.base_length, 0, 18)               # base on the table
    shape += _rect(-p.spine, 0, jb, 18)                         # spine down the edge
    shape += _rect(-p.spine, clamp_jaw_end(p), jb, jt)          # lower jaw
    shape += _hull(cam, station, anchor)                        # head: bearing, leaf, dial
    shape += _hull(station, anchor, foot)                       # frame down to the base
    shape += _hull(station, _circ(ys + 12.0, zs - 34.0, 9.0), foot)
    return shape


def windows(p: SpoolerParams):
    """Lightening cut-out through both plates, clear of every feature."""
    ys, zs = p.axis
    return _hull(_circ(-5, 32, 5), _circ(14, 26, 4), _circ(-10, 64, 5), _circ(4, 70, 4))


def slot_region(p: SpoolerParams, a: Arm):
    y_end = a.tip_y + a.d * (4.0 + p.slot_w)
    y0, y1 = sorted((a.root_y, y_end))
    return _rect(y0, y1, a.bottom - p.shoe_h - 3.0, a.top + p.slot_w)


def arm_face(p: SpoolerParams, a: Arm):
    """The leaf plus its shoe, (Y, Z) section."""
    from shapes import polygon
    y_end = a.tip_y + a.d * 4.0
    y0, y1 = sorted((a.root_y - a.d * 1.0, y_end))
    leaf = _rect(y0, y1, a.bottom, a.top)
    ys, zs = p.axis
    rs = p.drum_r + p.arm_gap0
    h = p.shoe_half_angle
    pts = [(ys + rs * sin(radians(t)), zs + rs * cos(radians(t))) for t in range(int(-h), int(h) + 1, 2)]
    pts = pts + [(ys + rs * sin(radians(h)), a.bottom + 0.5), (ys - rs * sin(radians(h)), a.bottom + 0.5)]
    return leaf + polygon(pts)


def anchor_face(p: SpoolerParams):
    return _rect(*anchor_face_box(p))


def nut_bottom(p) -> float:
    """Underside of the clamp nut: KEY_INSET above the jaw's underside, so
    its keys are flush with it (they print straight off the bed) and the
    plates keep a floor under each pocket."""
    return jaw_bottom(p) + KEY_INSET


def nut_pocket_face(p: SpoolerParams, grow=0.2):
    """Closed pocket (blind recess in each plate's inner face): the nut's
    keys bear on its floor and ceiling, so the nut can't move up or down."""
    return _rect(p.clamp_y - CLAMP_NUT_W / 2 - grow, p.clamp_y + CLAMP_NUT_W / 2 + grow,
                 nut_bottom(p) - grow, jaw_top(p) - KEY_INSET + grow)


def _profile_prism(face, x0, x1):
    return yz_prism(Plane.YZ * face, x0, x1)


def _bores(p: SpoolerParams, x0, x1, face_x):
    ys, zs = p.axis
    r = p.journal_r + p.journal_clearance
    c = cyl_x(r, x0 - 0.1, x1 + 0.1, ys, zs)
    # 0.5 mm lead-in on the bed face (elephant-foot relief).
    return c + Pos(face_x, ys, zs) * Rot(Y=90 if face_x == x0 else -90) * lead_in(r, 0, 0.5, up=False)


def rear_plate(p: SpoolerParams):
    x0, x1 = p.x_rear, p.x_gap0
    face = outline(p) - windows(p)
    plate = _profile_prism(face, x0, x1)
    for (y, z) in bolt_sites(p):
        plate = plate + cyl_x(BOSS_R, x1 - 0.01, (x1 + p.x_gap1) / 2, y, z)
        plate = plate - cyl_x(p.fixing_pilot_r, (x1 + p.x_gap1) / 2 - 9.0,
                              (x1 + p.x_gap1) / 2 + 0.1, y, z)
    ay, az = anchor_site(p)
    plate = plate + cyl_x(BOSS_R, x1 - 0.01, p.arm_x[0] - 0.3, ay, az)
    plate = plate - cyl_x(p.fixing_pilot_r, 1.0, p.arm_x[0] - 0.2, ay, az)
    plate = plate - _bores(p, x0, x1, x0)
    plate = plate - _profile_prism(nut_pocket_face(p), x1 - POCKET - 0.2, x1 + 0.1)
    a = arm(p)
    plate = plate - cyl_x(p.cam_shaft_r + p.journal_clearance, x0 - 0.1, x1 + 0.1, a.cam_y, a.cam_z)
    plate = plate - Pos(x0, a.cam_y, a.cam_z) * Rot(Y=90) * lead_in(p.cam_shaft_r + 0.3, 0, 0.5, up=False)
    plate = plate - dial_groove(p, a)
    return plate


def dial_groove(p: SpoolerParams, a: Arm):
    """Arc groove in the rear plate's outer face for the dial's stop lug.
    The lug sits at assembly angle psi = -theta (theta = dial angle)."""
    from shapes import polygon
    r_mid, half_w, depth = 11.0, 1.6 + 0.2, 1.4
    lug_half = 11.0                       # lug half-width is 8.3° at its inner corner
    a0, a1 = -p.cam_sweep - lug_half, lug_half
    n = 64
    outer = [(a.cam_y + (r_mid + half_w) * cos(radians(a0 + (a1 - a0) * i / n)),
              a.cam_z + (r_mid + half_w) * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    inner = [(a.cam_y + (r_mid - half_w) * cos(radians(a1 - (a1 - a0) * i / n)),
              a.cam_z + (r_mid - half_w) * sin(radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
    face = polygon(outer + inner)
    return _profile_prism(face, -0.1, depth)


def front_plate(p: SpoolerParams):
    x0, x1 = p.x_gap1, p.x_front
    face = outline(p) - windows(p)
    a = arm(p)
    face = face - slot_region(p, a)
    plate = _profile_prism(face, x0, x1)
    xa0, xa1 = p.arm_x
    plate = plate + _profile_prism(arm_face(p, a), xa0, xa1)
    plate = plate + _profile_prism(anchor_face(p), xa0, xa1)
    xm = (p.x_gap0 + p.x_gap1) / 2
    for (y, z) in bolt_sites(p):
        plate = plate + cyl_x(BOSS_R, xm, x0 + 0.01, y, z)
        plate = plate - cyl_x(M3_CLEARANCE_RADIUS, xm - 0.1, x1 + 0.1, y, z)
        plate = plate - cyl_x(M3_COUNTERBORE_RADIUS, x1 - 5.0, x1 + 0.1, y, z)
    ay, az = anchor_site(p)
    plate = plate - cyl_x(M3_CLEARANCE_RADIUS, xa0 - 0.1, x1 + 0.1, ay, az)
    plate = plate - cyl_x(M3_COUNTERBORE_RADIUS, xa0 + ANCHOR_SEAT, x1 + 0.1, ay, az)
    plate = plate - _bores(p, x0, x1, x1)
    plate = plate - _profile_prism(nut_pocket_face(p), x0 - 0.1, x0 + POCKET + 0.2)
    # Self-tapping pilots for the traverse-guide bracket, in the anchor block.
    from parts.guide import bracket_bolts
    for (y, z) in bracket_bolts(p):
        plate = plate - cyl_x(p.fixing_pilot_r, x1 - 9.0, x1 + 0.1, y, z)
    return plate


# ---------------------------------------------------------------------------
# Table clamp: nut block (keyed into both plates) and printed screw. Built in
# assembly coordinates (screw axis vertical at X = gap centre, Y = clamp_y).
def clamp_axis(p):
    return (p.x_gap0 + p.x_gap1) / 2, p.clamp_y


def clamp_thread(p):
    return p.clamp_major_r, p.clamp_pitch, p.clamp_depth


def clamp_screw_local(p: SpoolerParams):
    """Local frame: bed at the handle's underside, axis +Z (tip up)."""
    major, pitch, depth = clamp_thread(p)
    h0 = CLAMP_HANDLE_H
    L = CLAMP_SCREW_LEN
    handle = box(-30, 30, -6, 6, 0, h0) + cyl(10, 0, h0 + 3)
    for sx in (-1, 1):
        handle = handle + cyl(6, 0, h0, x=30 * sx)
    shaft = external_thread(major, pitch, h0 + 2, h0 + L - 2, depth)
    shaft = robust_fuse(shaft, cyl(major - depth, h0, h0 + 2.1) + cyl(major - depth, h0 + L - 2.1, h0 + L))
    from build123d import Sphere
    dome = (Pos(0, 0, h0 + L - 4.0) * Sphere(major - depth + 0.5)) & cyl(major, h0 + L - 0.5, h0 + L + 8)
    return robust_fuse(robust_fuse(handle, shaft), dome)


def clamp_screw_tip(p) -> float:
    return CLAMP_HANDLE_H + CLAMP_SCREW_LEN + (p.clamp_major_r - p.clamp_depth + 0.5) - 4.0


def clamp_screw_at(p: SpoolerParams, table: float):
    """Screw placed for a table of thickness ``table`` (tip on its underside),
    turned so its thread stays in phase with the nut."""
    xc, yc = clamp_axis(p)
    z_tip = -table
    z0 = z_tip - clamp_screw_tip(p)
    spin = 360.0 * (table - CLAMP_REF_TABLE) / p.clamp_pitch * -1.0
    return Pos(xc, yc, z0) * Rot(Z=spin) * clamp_screw_local(p)


def clamp_nut(p: SpoolerParams):
    from shapes import internal_ridge
    xc, yc = clamp_axis(p)
    x0, x1 = p.x_gap0 - POCKET, p.x_gap1 + POCKET
    jb, jt = nut_bottom(p), jaw_top(p)
    y0, y1 = yc - CLAMP_NUT_W / 2, yc + CLAMP_NUT_W / 2
    block = box(p.x_gap0, p.x_gap1, y0, y1, jb, jt)
    # Keys into the plates' closed pockets, flush with the nut's underside.
    block = block + box(x0, p.x_gap0 + 0.01, y0, y1, jb, jt - KEY_INSET)
    block = block + box(p.x_gap1 - 0.01, x1, y0, y1, jb, jt - KEY_INSET)
    major, pitch, depth = clamp_thread(p)
    c = p.thread_clearance
    block = block - cyl(major + c, jb - 0.1, jt + 0.1, x=xc, y=yc)
    # Screw frame at the reference table thickness (spin 0): local z = Z - z_base.
    z_base = -CLAMP_REF_TABLE - clamp_screw_tip(p)
    ridge = internal_ridge(major, pitch, CLAMP_HANDLE_H + 2, jb - z_base, jt - z_base, depth, c)
    block = robust_fuse(block, Pos(xc, yc, z_base) * ridge)
    for z, up in ((jb, False), (jt, True)):
        block = block - Pos(xc, yc, 0) * lead_in(major + c, z, 0.8, up=up)
    return block
