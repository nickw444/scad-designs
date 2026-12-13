"""Spindle and the parts that turn with it, plus the brake dial.

Local frames: each axisymmetric part is built with its print direction along
+Z and its bed face at z = 0 (see ``placement`` for how it maps onto the
station axis). The spindle is built directly along +X, lying on a hex flat.
"""
from __future__ import annotations

from math import cos, radians, sin, sqrt

import numpy as np
from build123d import Axis, Plane, Pos, Rot, chamfer, extrude

from fasteners import (M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS, M3_HEAD_HEIGHT, M3_HEAD_RADIUS,
                       M3_INSERT_PILOT_RADIUS)
from params import SpoolerParams
from shapes import (robust_fuse, bed_chamfer, top_chamfer, box, cyl, external_thread, hexagon, lead_in, polygon,
                    prism, regular, yz_prism)

ELEPHANT = 0.4


def hex_bore(p: SpoolerParams, z0, z1, clearance=None):
    """Hex hole for the spindle; flats normal to local x (assembly Z)."""
    c = p.spindle_clearance if clearance is None else clearance
    return prism(hexagon(p.hex_af + 2 * c, flat_y=False), z0, z1)


def hex_mouths(p: SpoolerParams, z0, z1, size=0.5):
    r = (p.hex_af / 2 + p.spindle_clearance) / cos(radians(30)) - 0.2
    return lead_in(r, z0, size, up=False) + lead_in(r, z1, size, up=True)


# ---------------------------------------------------------------------------
# Spindle: 8 AF hex printed lying on a flat (layers run along the axis, so
# bending and torsion stay in-plane). Drive lugs are flush with the top and
# bottom flats, so the whole bar prints without support.
SPINDLE_FOOT = 0.4


def spindle(p: SpoolerParams):
    face = Plane.YZ * hexagon(p.hex_af, flat_y=True)
    bar = yz_prism(face, p.x_stub_end, p.x_spindle_front)
    lugs = box(p.x_lug_rear, p.x_lug_front, -p.lug_span / 2, p.lug_span / 2,
               -p.hex_af / 2, p.hex_af / 2)
    bar = bar + lugs
    # Elephant-foot relief: 45° chamfer on the long edges of the bed flat
    # (bar and lugs), so a squashed first layer can't make it bind in a bore.
    zb = -p.hex_af / 2
    bed = [e for e in bar.edges()
           if abs(e.center().Z - zb) < 1e-6 and abs(e.tangent_at(0.5).X) > 0.99
           and e.length > 1.0]
    bar = chamfer(bed, SPINDLE_FOOT)
    ends = [e for e in bar.edges()
            if abs(e.center().X - p.x_stub_end) < 1e-6 or abs(e.center().X - p.x_spindle_front) < 1e-6]
    bar = chamfer(ends, 0.6)
    return bar


# ---------------------------------------------------------------------------
# Sleeve: backstop flange + journal through both plates + threaded tail.
# Printed flange (spool seat) down; placed flipped (local +Z -> assembly -X).
def sleeve_length(p):
    return p.x_backstop - p.x_sleeve_end


def sleeve_thread(p: SpoolerParams):
    """(major_r, pitch, z0, z1, depth) of the tail thread, sleeve frame."""
    L = sleeve_length(p)
    return p.journal_r - 0.05, p.sleeve_pitch, p.x_backstop - p.x_rear + 0.6, L, p.sleeve_thread_depth


def sleeve(p: SpoolerParams):
    L = sleeve_length(p)
    z_tail = p.x_backstop - p.x_rear        # local z where the tail starts (rear plate outer face)
    major_r, pitch, z0, z1, depth = sleeve_thread(p)
    body = cyl(p.flange_r, 0, p.flange_t) + cyl(p.journal_r, p.flange_t, z0 + 0.3)
    body = robust_fuse(body, external_thread(major_r, pitch, z0, z1 - 0.4, depth))
    body = robust_fuse(body, cyl(major_r - depth, z1 - 0.4, z1))
    # Elephant-foot chamfer on the bed edge of the flange.
    body = body - bed_chamfer(p.flange_r, ELEPHANT)
    # Keyway for the drum ring's tab: open at the tail, ends just inside the drum.
    z_key0 = p.x_backstop - p.x_drum[1] - 1.0
    body = body - box(-p.keyway_w / 2, p.keyway_w / 2, p.journal_r - p.keyway_d, p.journal_r + 2,
                      z_key0, L + 0.1)
    # Drive-lug slot across the tail end.
    w = p.hex_af / 2 + p.key_clearance
    body = body - box(-w, w, -p.journal_r - 2, p.journal_r + 2, L - p.lug_slot_depth, L + 0.1)
    body = body - hex_bore(p, -0.1, L + 0.1) - hex_mouths(p, 0, L)
    return body


# ---------------------------------------------------------------------------
def drum_ring(p: SpoolerParams):
    x0, x1 = p.x_drum
    t = x1 - x0
    bore = p.journal_r + p.hex_slide
    ring = cyl(p.drum_r, 0, t) - cyl(bore, -0.1, t + 0.1)
    tab_w = p.keyway_w - 2 * p.key_clearance
    tab_in = p.journal_r - p.keyway_d + p.key_clearance
    ring = ring + box(-tab_w / 2, tab_w / 2, tab_in, bore + 0.5, 0, t)
    # Light the ring and keep its rim (the braking surface) a solid band.
    for i in range(6):
        a = radians(30 + 60 * i)
        ring = ring - cyl(5.0, -0.1, t + 0.1, x=15.0 * cos(a), y=15.0 * sin(a))
    ring = ring - lead_in(bore, 0, 0.5, up=False) - lead_in(bore, t, 0.5, up=True)
    return ring


# ---------------------------------------------------------------------------
# Cap nut: end wall on the bed, internal thread rising. Its internal thread is
# cut by the sleeve's own thread (grown by the clearance) placed exactly as
# assembled, so the two are always in phase.
def cap_nut_blank(p: SpoolerParams):
    h = -p.axial_play - p.x_cap_rear
    nut = regular(12, p.cap_r, 15)
    body = prism(nut, 0, h)
    body = body - cyl(p.hex_corner_r + 0.6, -0.1, p.cap_wall + 0.1)
    return body


def cap_nut(p: SpoolerParams):
    """Internal thread built in the sleeve's frame (same helix phase as the
    sleeve's thread), carried into the nut's frame as assembled."""
    from placement import from_assembly, to_assembly
    from shapes import internal_ridge
    major_r, pitch, z0, z1, depth = sleeve_thread(p)
    # Nut thread spans assembly X from the nut's front face to the sleeve end.
    L = sleeve_length(p)
    u0 = p.x_backstop - (-p.axial_play)          # sleeve-frame z of the nut front face
    ridge = internal_ridge(major_r, pitch, z0, u0, L, depth, p.thread_clearance)
    ridge_local = from_assembly('cap-nut', to_assembly('sleeve', ridge, p, 0.0, 0.0), p, 0.0, 0.0)
    h = -p.axial_play - p.x_cap_rear
    body = cap_nut_blank(p) - cyl(major_r + p.thread_clearance, p.cap_wall, h + 0.1)
    body = robust_fuse(body, ridge_local)
    body = body - lead_in(major_r + p.thread_clearance, h, 0.8, up=True)
    return body


# ---------------------------------------------------------------------------
# Collar: hex prism printed on a side flat; its bore's flats are parallel to
# the bed. An M3 x 20 thumbscrew through a heat-set insert presses a spindle
# flat. Local frame: axis +Z, thumbscrew along +x.
def collar(p: SpoolerParams):
    L = p.collar_length
    body = prism(hexagon(p.collar_af, flat_y=False), 0, L)
    body = body - hex_bore(p, -0.1, L + 0.1) - hex_mouths(p, 0, L)
    top = p.collar_af / 2
    zc = L / 2
    body = body - Pos(top - 6.2, 0, zc) * Rot(Y=90) * cyl(M3_INSERT_PILOT_RADIUS, 0, 6.3)
    body = body - Pos(0, 0, zc) * Rot(Y=90) * cyl(M3_CLEARANCE_RADIUS, 0, top)
    return body


THUMB_KNOB_H = 15.0
HEAD_POCKET_R = 2.55          # Ø5.1 for the Ø5.5 cap head: 0.2 mm interference per side,
                              # the same rule as the Ø4.4 inserts in Ø4.0 pilots
HEAD_POCKET_DEPTH = 3.3       # head (3.0) finishes 0.3 mm below the top
HEAD_RELIEF_R = 3.2           # shallow Ø6.4 recess that takes the displaced melt
HEAD_RELIEF_DEPTH = 0.5


def thumb_knob_floor() -> float:
    """Height of the head's seat above the knob's base."""
    return THUMB_KNOB_H - HEAD_POCKET_DEPTH


def thumb_knob(p: SpoolerParams, height=THUMB_KNOB_H):
    """Ø17 fluted knob. An M3 cap head is heat-set into its undersized
    pocket, like a heat-set insert: the head's knurl grips the melt."""
    r = p.thumb_knob_r
    body = cyl(r, 0, height)
    for i in range(10):
        a = radians(36 * i)
        body = body - cyl(1.3, -0.1, height + 0.1, x=(r + 0.5) * cos(a), y=(r + 0.5) * sin(a))
    body = body - cyl(M3_CLEARANCE_RADIUS, -0.1, height + 0.1)
    body = body - cyl(HEAD_POCKET_R, height - HEAD_POCKET_DEPTH, height + 0.1)
    body = body - cyl(HEAD_RELIEF_R, height - HEAD_RELIEF_DEPTH, height + 0.1)
    body = body - top_chamfer(r, height, 0.8)
    return body


# ---------------------------------------------------------------------------
def cone_height(p: SpoolerParams) -> float:
    from math import tan
    return (p.cone_big_r - p.cone_small_r) * tan(radians(p.cone_slope))


def cone(p: SpoolerParams):
    """Centring cone: wedges into a shop spool's bore from one side; use a
    pair. Shallow (30° off the base) so one cone covers Ø11.5-57 bores. Snug
    on the hex: rattle there would be centring error."""
    from build123d import Cone
    from shapes import CENTRE
    t = p.cone_base_t
    h = cone_height(p)
    body = cyl(p.cone_base_r, 0, t) + Pos(0, 0, t - 0.01) * Cone(p.cone_big_r, p.cone_small_r, h + 0.01, align=CENTRE)
    body = body - bed_chamfer(p.cone_base_r, ELEPHANT)
    body = body - hex_bore(p, -0.1, t + h + 0.1, clearance=p.hex_snug)
    r = (p.hex_af / 2 + p.hex_snug) / cos(radians(30)) - 0.2
    return body - lead_in(r, 0, 0.5, up=False)        # bed-side mouth only: the tip wall is thin


ADAPTER_MARGIN = 0.3     # contact ring kept this far inside each end of a cone


def adapter_for(p: SpoolerParams, bore_d: float):
    """(adapter, seat, centring error) for a shop spool's bore.

    adapter: 'bare' (spool straight on the hex, backstop to collar) or
    'cone' (one each side, point into the bore). seat: how far the spool face
    sits from the backstop/collar. Centring error: worst radial offset of the
    bore from the spindle axis."""
    from math import tan
    r = bore_d / 2
    if p.cone_small_r + ADAPTER_MARGIN <= r <= p.cone_big_r - ADAPTER_MARGIN:
        return 'cone', p.cone_base_t + (p.cone_big_r - r) * tan(radians(p.cone_slope)), p.hex_snug
    if p.hex_corner_r + 0.1 < r < p.cone_small_r + ADAPTER_MARGIN:
        return 'bare', 0.0, r - p.hex_corner_r
    return None, None, None


# ---------------------------------------------------------------------------
# Brake dial: a spiral cam in the gap, its Ø10 shaft through the rear plate,
# keyed to a knob outside by an 8 AF spigot and held by an M3 x 10 into a
# heat-set insert. Printed lobe end down. Local frame: +Z points rearward.
def cam_lift_at(p: SpoolerParams, theta):
    """Designed lift (mm) at dial angle theta: a fast rise that closes the
    shoe gap, then a slow working rise to full drag."""
    th = np.clip(np.asarray(theta, dtype=float), 0, p.cam_sweep)
    fast = p.cam_close_lift * th / p.cam_close_deg
    slow = p.cam_close_lift + (p.cam_lift - p.cam_close_lift) * (th - p.cam_close_deg) / (
        p.cam_sweep - p.cam_close_deg)
    return np.where(th <= p.cam_close_deg, fast, slow)


def cam_radius(p: SpoolerParams, phi_deg):
    """Lobe radius at local polar angle phi (deg). The point that faces the
    leaf (local 180°) at dial angle theta is phi = 180 - theta. Beyond the
    usable sweep the profile is a flat lying on the leaf plane at dial zero
    (so nothing protrudes toward the leaf at rest), blended to r_max."""
    phi = (np.asarray(phi_deg, dtype=float) - 180.0 + 360.0) % 360.0 - 360.0   # (-360, 0]
    theta = -phi
    r_max = p.cam_r_min + p.cam_lift
    rise = p.cam_r_min + cam_lift_at(p, theta)
    delta = np.radians(np.clip(360.0 - theta, 0.0, 89.0))
    flat = np.minimum(r_max, (p.cam_r_min - 0.02) / np.cos(delta))
    return np.where(theta <= p.cam_sweep, rise, flat)


def cam_profile_points(p: SpoolerParams, n=361):
    phis = np.linspace(0, 360, n, endpoint=False)
    rs = cam_radius(p, phis)
    return [(r * cos(radians(a)), r * sin(radians(a))) for a, r in zip(phis, rs)]


def dial_cam_length(p):
    return p.x_drum[1] - (-p.axial_play - 5.0)


def dial_cam(p: SpoolerParams):
    x_lobe0, x_lobe1 = p.x_drum              # lobe spans the same X as the drum
    lobe_t = x_lobe1 - x_lobe0
    L = dial_cam_length(p)
    body = prism(polygon(cam_profile_points(p)), 0, lobe_t)
    z_plate_out = x_lobe1 - p.x_rear          # local z of the rear plate's outer face
    body = body + cyl(p.cam_shaft_r, lobe_t, z_plate_out + p.axial_play)
    body = body + prism(hexagon(8.0, flat_y=False), z_plate_out + p.axial_play, L)
    body = body - cyl(p.fixing_pilot_r, L - 8.0, L + 0.1)
    return body


def dial_knob(p: SpoolerParams):
    """Printed rear (grip) face down; the socket and the stop lug face up."""
    r, t = p.dial_r, 11.0
    body = cyl(r, 0, t)
    for i in range(16):
        a = radians(22.5 * i)
        body = body - cyl(1.4, -0.1, t + 0.1, x=(r + 0.6) * cos(a), y=(r + 0.6) * sin(a))
    body = body - prism(hexagon(8.0 + 2 * p.hex_snug, flat_y=False), t - 5.2, t + 0.1)
    body = body - cyl(M3_CLEARANCE_RADIUS, -0.1, t)
    body = body - cyl(M3_COUNTERBORE_RADIUS, -0.1, M3_HEAD_HEIGHT + 0.2)
    # Pointer: a groove across the grip face toward the stop lug.
    body = body - box(-0.8, 0.8, 6.0, r + 1, -0.1, 1.0)
    # Stop lug (rides in the plate's 300° groove).
    body = body + box(-1.4, 1.4, 11.0 - 1.4, 11.0 + 1.4, t, t + 1.0)
    return body


def dial_lug_angle_deg():
    """Local polar angle of the stop lug on the knob (local +y)."""
    return 90.0
