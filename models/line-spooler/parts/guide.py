"""Traverse (level-wind) guide for winding line onto a printed spool.

* **Cam sleeve**: slides on the hex spindle between the printed spool and
  the collar, so it turns with the spool. A closed V-groove round its rim
  moves across ``guide_stroke`` and back once per turn. It is a cross-wind,
  as on factory spools, with short blended reversals at the ends.
* **Rail**: a printed fork of two 8 mm across-flats hex bars, parallel to the
  spindle above the spool, joined at the rear by a block. Prints lying flat.
* **Bracket**: holds the fork's block in a pocket. It bolts (2 x M3 x 10,
  self-tapping) to the front plate's solid brake-anchor block, and arcs
  up and over outside every printed-spool flange.
* **Slider**: a bridge that sits on both bars in half-hex saddles, with a
  fin hanging down between the bars. The fin carries the follower (a cone in
  the groove: it drives the slider both ways, so no spring) and the eyelet
  over the barrel. At its front, two **lips** hook under the outer lower
  faces of the bars, so the groove's 45° flanks can't push it up off the
  rail. The bars' outer lower faces are cut away for the last few mm (the
  **release zone**): slide the cam sleeve forward off its seat and the slider
  rides with it into the zone, where it lifts off. Prints upside down:
  everything rises from the bridge's top face.

Only for printed spools: unbolt the bracket for big shop spools.
"""
from __future__ import annotations

from math import cos, radians, sin, sqrt

import numpy as np
from build123d import Plane, Polygon, Pos, Rot, Solid, Wire, extrude, make_hull, Circle, Rectangle

from fasteners import M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS, M3_TAP_PILOT_RADIUS
from params import SpoolerParams
from parts.rotor import ELEPHANT, hex_bore, hex_mouths
from parts.spool import spool_overall
from shapes import box, cyl, cyl_x, hexagon, lead_in, polygon, prism, yz_prism


# ---------------------------------------------------------------------------
# Traverse law and fixed positions
def groove_w(p: SpoolerParams) -> float:
    return p.cam_groove_flat + 2 * p.cam_groove_depth          # 45° flanks


def groove_z0(p: SpoolerParams) -> float:
    """Sleeve-frame z of the groove centre at the start of its stroke."""
    return p.cam_wall + groove_w(p) / 2


def cam_length(p: SpoolerParams) -> float:
    return groove_z0(p) + p.guide_stroke + groove_w(p) / 2 + p.cam_wall


def traverse(p: SpoolerParams, phi_deg):
    """Groove centre offset (0..stroke) at sleeve-frame angle phi: a constant
    speed sweep out and back per turn, with each reversal blended at constant
    acceleration over ``cam_blend`` of a turn."""
    t = (np.asarray(phi_deg, dtype=float) / 360.0) % 1.0
    b = p.cam_blend
    S = p.guide_stroke
    # Velocity is +v on the outward ramp, -v back; blends straddle t = 0 and 0.5.
    v = S / (0.5 - b / 2)                   # speed on the ramps (stroke per turn)
    def half(u):                            # u in [0, 0.5): out from 0 to S
        u = np.asarray(u)
        y = np.where(u < b / 2, v * u * u / b,                         # accelerate from 0
                     np.where(u > 0.5 - b / 2, S - v * (0.5 - u) ** 2 / b,   # decelerate to S
                              v * (u - b / 4)))
        return y
    return np.where(t < 0.5, half(t), S - half(t - 0.5))


def x_cam(p: SpoolerParams) -> float:
    """Assembly X of the cam sleeve's rear face (against the spool cap hub)."""
    return p.x_backstop + spool_overall(p)


def pin_x(p: SpoolerParams, theta_deg):
    """Assembly X of the follower for a rotor turn theta about +X. The
    follower is above the axis (+Z): sleeve-frame angle 180°, and the sleeve
    is placed unflipped, so the material there is at phi = 180 - theta."""
    return x_cam(p) + groove_z0(p) + traverse(p, 180.0 - np.asarray(theta_deg, dtype=float))


def eyelet_offset(p: SpoolerParams) -> float:
    """Eyelet X minus follower X."""
    eye_min = p.x_backstop + p.spool_flange_t + p.guide_end_margin
    return eye_min - (x_cam(p) + groove_z0(p))


def rail_axis(p: SpoolerParams):
    """Centre line between the two bars."""
    ys, zs = p.axis
    return ys, zs + p.rail_height


def bar_ys(p: SpoolerParams):
    ry, _ = rail_axis(p)
    return ry - p.rail_spacing / 2, ry + p.rail_spacing / 2


def fork_block(p: SpoolerParams, grow: float = 0.0):
    """(Y, Z) rectangle of the fork's rear block (half width, half height)."""
    hw = p.rail_spacing / 2 + p.rail_af / sqrt(3) + 3.0 + grow
    hh = p.rail_af / 2 + grow
    return hw, hh


# ---------------------------------------------------------------------------
def cam_sleeve(p: SpoolerParams, sections: int = 240):
    """Local frame: axis +Z, z = 0 at the face against the spool (print bed)."""
    L = cam_length(p)
    R = p.cam_r
    rb = R - p.cam_groove_depth                 # groove bottom radius
    r_in = rb - p.cam_wall                      # shell bore
    hub_r = 9.0
    web = 3.0
    body = cyl(R, 0, L) - cyl(r_in, web, L + 0.1)
    body = body + cyl(hub_r, 0, L)
    body = body - hex_bore(p, -0.1, L + 0.1) - hex_mouths(p, 0, L)
    body = body - bed_cut(R)
    # Groove cutter: a ruled loft through trapezoid sections in the (r, z)
    # half-plane at each angle; the 45° flanks print without support.
    w, f = groove_w(p), p.cam_groove_flat
    wires = []
    phis = np.linspace(0, 360, sections, endpoint=False)
    zc = groove_z0(p) + traverse(p, phis)
    for phi, z in zip(phis, zc):
        c, s = cos(radians(phi)), sin(radians(phi))
        pts = [(R + 1.5, z - w / 2 - 1.5), (rb, z - f / 2), (rb, z + f / 2), (R + 1.5, z + w / 2 + 1.5)]
        wires.append(Wire.make_polygon([(r * c, r * s, zz) for r, zz in pts], close=True))
    wires.append(wires[0])
    cutter = Solid.make_loft(wires, ruled=True)
    return body - cutter


def bed_cut(R):
    from shapes import bed_chamfer
    return bed_chamfer(R, ELEPHANT)


# ---------------------------------------------------------------------------
def guide_rail(p: SpoolerParams):
    """Assembly frame: two hex bars (flats top and bottom) joined by a rear
    block in the bracket's pocket. Lies flat as printed."""
    from build123d import chamfer
    ry, rz = rail_axis(p)
    x0, x1 = rail_x(p)
    fork = None
    for by in bar_ys(p):
        face = Plane.YZ * (Pos(by, rz) * hexagon(p.rail_af, flat_y=True))
        bar = yz_prism(face, x0, x1)
        ends = [e for e in bar.edges() if abs(e.center().X - x1) < 1e-6]
        bar = chamfer(ends, 0.5)
        # Release zone: the bar's outer side shaved off (a vertical cut, so
        # it still prints flat) inboard of the lips' tips, so they lift out.
        out = -1 if by < ry else 1
        y_cut = by + out * release_shave(p)
        y_far = by + out * (p.rail_af + 2)
        bar = bar - box(x_release(p), x1 + 1, min(y_cut, y_far), max(y_cut, y_far), rz - p.rail_af, rz + p.rail_af)
        fork = bar if fork is None else fork + bar
    hw, hh = fork_block(p)
    fork = fork + box(x0, SOCKET[1], ry - hw, ry + hw, rz - hh, rz + hh)
    # Rear lip (wider in Y only, so the fork still lies flat): the fork slides
    # in from behind the bracket until the lip meets its back face (0.2 mm
    # short of it as modelled).
    fork = fork + box(x0, SOCKET[0] - 0.2, ry - hw - 2.0, ry + hw + 2.0, rz - hh, rz + hh)
    return fork


SOCKET = (27.0, 42.0)        # through-pocket for the fork's block (assembly X)
LIP = 2.0                    # fork block's rear lip: stops it against the bracket


def rail_x(p: SpoolerParams):
    return SOCKET[0] - LIP, x_release(p) + HOOK_LEN + 3.0


def x_release(p: SpoolerParams) -> float:
    """Assembly X where the bars' outer lower faces end (release zone in
    front): 1 mm ahead of the hooks at the front of the stroke."""
    x_front_most = x_cam(p) + groove_z0(p) + p.guide_stroke
    return x_front_most + SLIDER_FRONT + 1.0


def release_shave(p: SpoolerParams) -> float:
    """Bar half-width left in the release zone: 0.4 mm inboard of the
    lips' tips (where the clearance-grown hex face is HOOK_DEPTH down)."""
    R = (p.rail_af + 2 * p.rail_clearance) / sqrt(3)
    return R - HOOK_DEPTH / sqrt(3) - 0.4


def pin_release(p: SpoolerParams) -> float:
    """Follower X with the hooks wholly in the release zone."""
    return x_release(p) + 1.5 + HOOK_LEN - SLIDER_FRONT


# Slider layout relative to the follower X ------------------------------------
SLIDER_FRONT = 6.0           # body ahead of the follower
SLIDER_BACK = 22.0           # body behind the follower
HOOK_LEN = 10.0              # lips under the bars: the slider's front 10 mm (over the follower)
HOOK_DEPTH = 3.0             # lips reach this far below the bars' widest corners
EYE_RING = 2.0               # eyelet wall


def bracket_bolts(p: SpoolerParams):
    """Into the front plate's anchor block (outer face), (Y, Z)."""
    return [(3.0, 85.0), (-7.0, 96.0)]


def guide_bracket(p: SpoolerParams):
    """Assembly frame. Base and arm sit on the front plate's outer face
    (X 38..46); the rail socket block reaches back over the plates' tops."""
    ys, zs = p.axis
    ry, rz = rail_axis(p)
    xf = p.x_front
    xt = bracket_face(p)
    # Base pad over the anchor block, trimmed to stay outside r = 42.5.
    pad = Pos(1.5, 91.0) * Rectangle(17, 28)      # Y -7..10: clear of the leaf root at Y = -9
    ring_clear = Pos(ys, zs) * Circle(42.5)
    # Arm: annular sector from the pad up to the rail.
    def sector(r0, r1, a0, a1, n=40):
        pts = [(ys + r1 * cos(radians(a)), zs + r1 * sin(radians(a))) for a in np.linspace(a0, a1, n)]
        pts += [(ys + r0 * cos(radians(a)), zs + r0 * sin(radians(a))) for a in np.linspace(a1, a0, n)]
        return polygon(pts)
    arm = sector(p.rail_height - 9.0, p.rail_height + 7.0, 22.0, 96.0)
    bw, bh = fork_block(p)
    block = Pos(ry, rz) * Rectangle(2 * bw + 6, 2 * bh + 6)
    profile = (pad + arm + block) - ring_clear
    plate = yz_prism(Plane.YZ * profile, xf, xt)
    plate = plate + yz_prism(Plane.YZ * block, SOCKET[0], xf + 0.01)
    pw, ph = fork_block(p, grow=0.1)                     # snug through-pocket (no ceiling to print)
    plate = plate - box(SOCKET[0] - 0.1, xt + 0.1, ry - pw, ry + pw, rz - ph, rz + ph)
    for (y, z) in bracket_bolts(p):                      # heads sit on the 4 mm pad
        plate = plate - cyl_x(M3_CLEARANCE_RADIUS, xf - 0.1, xt + 0.1, y, z)
    return plate


def bracket_face(p: SpoolerParams) -> float:
    """Front (spool-side) face of the bracket: a 4 mm pad on the front plate,
    kept behind the eyelet's rearmost position."""
    return p.x_front + 4.0


def guide_slider(p: SpoolerParams, x_pin: float | None = None):
    """Assembly frame, follower at assembly X ``x_pin`` (default: stroke start).

    A bridge over both bars with half-hex saddles open underneath, and a fin
    (Y half-thickness ``fin_half``) hanging between the bars that carries the
    follower cone and the eyelet."""
    ys, zs = p.axis
    ry, rz = rail_axis(p)
    xp = (x_cam(p) + groove_z0(p)) if x_pin is None else x_pin
    c = p.rail_clearance
    corner = p.rail_af / sqrt(3)                       # bar vertex distance (Y)
    by0, by1 = bar_ys(p)
    top = rz + p.rail_af / 2 + c + 2.8                 # bridge top
    hw = p.rail_spacing / 2 + corner + c + 2.6         # bridge half width
    x0, x1 = xp - SLIDER_BACK, xp + SLIDER_FRONT
    bridge = box(x0, x1, ry - hw, ry + hw, rz, top)
    for by in (by0, by1):                              # half-hex saddles (lower half open)
        sad = Plane.YZ * (Pos(by, rz) * hexagon(p.rail_af + 2 * c, flat_y=True))
        bridge = bridge - yz_prism(sad, x0 - 1, x1 + 1)
    # Lips: outboard of each bar, under its outer lower face (front HOOK_LEN).
    for by in (by0, by1):
        out = -1 if by < ry else 1
        lip = box(x1 - HOOK_LEN, x1, min(by, ry + out * hw), max(by, ry + out * hw), rz - HOOK_DEPTH, rz + 0.01)
        sad = Plane.YZ * (Pos(by, rz) * hexagon(p.rail_af + 2 * c, flat_y=True))
        bridge = bridge + (lip - yz_prism(sad, x0 - 1, x1 + 1))
    # Fin: (X, Z) profile extruded through Y = ry +- fin_half.
    rb = p.cam_r - p.cam_groove_depth
    apex = zs + rb + 0.4                               # cone tip 0.4 above the groove bottom
    tip_base = zs + p.cam_r + 0.3                      # cone reaches above the lands
    a = 0.3 + (tip_base - apex)                        # cone base radius
    xe = xp + eyelet_offset(p)
    ze = zs + p.eyelet_height
    ro = p.eyelet_r + EYE_RING
    f = p.fin_half
    stem = Pos(xp, (tip_base + rz) / 2) * Rectangle(2 * a, rz - tip_base + 0.02)
    arm = make_hull((Pos(xe, ze) * Circle(ro)).edges() +
                    (Pos(x0 + 5, rz - 1.5) * Rectangle(10, 3)).edges())
    fin = Plane.XZ * (stem + arm)
    fin = Pos(0, ry - f, 0) * extrude(fin, amount=-2 * f)    # Plane.XZ normal is -Y
    tip = Solid.make_cone(0.3, min(a, f), tip_base - apex, Plane(origin=(xp, ry, apex), z_dir=(0, 0, 1)))
    slider = bridge + fin + tip
    # Eyelet bore along Y: a teardrop whose point is at the bottom (a V-cradle
    # for the line; it is the top of the bore as printed, upside down).
    r = p.eyelet_r
    drop = Plane.XZ * make_hull((Pos(xe, ze) * Circle(r)).edges() +
                                (Pos(xe, ze - r * sqrt(2)) * Rectangle(0.2, 0.2)).edges())
    slider = slider - Pos(0, ry + f + 0.1, 0) * extrude(drop, amount=2 * f + 0.2)
    for yy, sgn in ((ry - f, -1), (ry + f, 1)):
        slider = slider - Pos(xe, yy, ze) * Rot(X=-90 * sgn) * lead_in(r, 0, 0.8, up=False)
    return slider


def _frustum(x, y, z_bottom, z_top, half_top, top_flat=0.6):
    """Square pyramid frustum, apex down (45° faces), flat bottom of half
    width ``top_flat``/2."""
    from build123d import Solid as S
    hb = top_flat / 2
    ht = hb + (z_top - z_bottom)
    def sq(h, z):
        return Wire.make_polygon([(x - h, y - h, z), (x + h, y - h, z), (x + h, y + h, z), (x - h, y + h, z)],
                                 close=True)
    return S.make_loft([sq(hb, z_bottom), sq(ht, z_top)], ruled=True)
