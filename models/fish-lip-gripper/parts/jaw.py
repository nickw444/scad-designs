"""Upper jaw: a cam-driven hub and a sprung beak on the same frame pin.

* Hub (PETG, layer 2): pivot ring, cam hood with the slot, and a wing behind
  the pivot holding a pocket for the beak's lug and a channel for the strut.
* Beak (PETG, layers 1 + 2): the jaw itself, a layer-1 boss on the pin under
  the hub, and an arm reaching back under the wing to the lug.
* Spring (TPU 95A): a short pre-bowed strut in the hub's channel, printed
  ``strut_preload`` longer than its gap and pressed by the lug.

The hub's pocket has a catch face on one side of the lug, so the hub drives
the beak open rigidly. On the other side the lug presses the strut: the beak
can spring open of the hub (when it closes on a jaw too thick for the loop,
or is pushed open) once the strut buckles, up to about ``beak_travel``,
where the beak's top meets the hub's hood. The lug never reaches the end of
its pocket. The strut's buckling force is the clamp cap.

All geometry is in the closed assembly pose (hub at the cam's closed angle,
beak on the hub's catch). The hub prints flat; the beak prints with its
layer-1 face on the bed, everything else standing up from it.
"""
from __future__ import annotations

from functools import lru_cache
from math import cos, degrees, radians, sin

import numpy as np
from build123d import Face, fillet

from kinematics import slot_path
from params import GripperParams
from shapes import (circle, hull_of, polygon, prism, rounded_polygon,
                    soften, stadium_path)


def grip_wave(x0: float, waves: int, edge_y: float, *, depth: float, wavelength: float,
              material_below: bool):
    """Cutter that turns a jaw's aperture edge into a smooth grip wave.

    The jaw outline must stand ``depth`` proud of ``edge_y`` between ``x0``
    and ``x0 + waves * wavelength``. The wave has troughs on ``edge_y`` at
    both ends, where it meets the plain edge tangentially, and runs half a
    wavelength beyond each end without touching the plain edge there. Its
    minimum radius, (wavelength / 2 pi)^2 / (depth / 2), is about 3 mm, so
    the jaw edges can still be filleted.
    """
    from build123d import Line, Spline, Wire
    a, s, lam = depth / 2, (1 if material_below else -1), wavelength
    xa, xb = x0 - lam / 2, x0 + waves * lam + lam / 2
    xs = np.linspace(xa, xb, (waves + 1) * 12 + 1)
    pts = [(x, edge_y + s * (a - a * np.cos(2 * np.pi * (x - x0) / lam))) for x in xs]
    far = edge_y + s * 30
    return Face(Wire([Spline(*pts), Line(pts[-1], (xb, far)), Line((xb, far), (xa, far)),
                      Line((xa, far), pts[0])]))


def wave_span(x0: float, waves: int, wavelength: float) -> tuple[float, float]:
    return x0, x0 + waves * wavelength


def outer(face):
    """Outer boundaries only (holes filled), as one face or sketch."""
    pieces = [Face(f.outer_wire()) for f in face.faces()]
    out = pieces[0]
    for piece in pieces[1:]:
        out = out + piece
    return out


def hook_nose(p: GripperParams) -> tuple[float, float]:
    """Back-bottom corner of the upper jaw's hook (hub frame, before rounding).
    Its flat underside sits ``tip_gap`` above the lower jaw's flat top with the
    beak on its throat stop."""
    a = radians(p.beak_stop_angle)
    x = p.hook_back_x
    return x, (p.aperture_bottom + p.lower_ridge + p.tip_gap - x * sin(a)) / cos(a)


def polar(r: float, a_deg: float) -> tuple[float, float]:
    return r * cos(radians(a_deg)), r * sin(radians(a_deg))


def sector(r0: float, r1: float, a0: float, a1: float):
    """Annular sector about the pivot, angles in degrees (a0 < a1)."""
    n = max(2, int((a1 - a0) / 10) + 2)
    wedge = polygon([(0.0, 0.0)] + [polar(80.0, a) for a in np.linspace(a0, a1, n)])
    return (circle(0, 0, r1) - circle(0, 0, r0)) & wedge


# ---------------------------------------------------------------------------
# Spring geometry (hub frame, closed pose, beak on the catch)
# ---------------------------------------------------------------------------
def lug_half_angle(p: GripperParams) -> float:
    return degrees(p.lug_width / 2 / ((p.lug_r_in + p.lug_r_out) / 2))


def lug(p: GripperParams):
    a = lug_half_angle(p)
    return sector(p.lug_r_in, p.lug_r_out, p.lug_angle - a, p.lug_angle + a)


def strut_frame(p: GripperParams):
    """Strut axis: starts on the lug's anticlockwise (radial) face at
    ``strut_radius`` and runs along the tangent, so the lug's rotation
    compresses it end-on. Returns (start, axis unit vector, outward normal)."""
    face = p.lug_angle + lug_half_angle(p)
    start = np.array(polar(p.strut_radius, face))
    axis = np.array(polar(1.0, face + 90))
    outward = np.array(polar(1.0, face))
    return start, axis, outward


def strut_outline(p: GripperParams, length: float, bow: float):
    """A bar of ``strut_width`` along the strut axis, bowed outward."""
    start, axis, out = strut_frame(p)
    u = np.linspace(0, 1, 17)
    centre = [start + axis * length * t + out * bow * np.sin(np.pi * t) for t in u]
    half = p.strut_width / 2
    side_a = [c + out * half for c in centre]
    side_b = [c - out * half for c in centre][::-1]
    return polygon([tuple(q) for q in side_a + side_b])


def strut_channel(p: GripperParams):
    """Hub pocket for the strut: snug on the inner side, room outward to bow.
    Its far end is the face the strut pushes on."""
    start, axis, out = strut_frame(p)
    L, c, half = p.strut_length, p.spring_clearance, p.strut_width / 2
    a0, a1 = start - axis * 1.0, start + axis * L
    pts = [a0 - out * (half + c), a1 - out * (half + c),
           a1 + out * (half + p.strut_room), a0 + out * (half + p.strut_room)]
    return polygon([tuple(q) for q in pts])


def hub_pocket(p: GripperParams):
    a = lug_half_angle(p)
    # The lug never reaches the far end: the hard limit is the beak meeting
    # the hood, a long in-plane contact, so the lug only ever carries the
    # spring's force.
    lug_slot = sector(p.lug_r_in - 0.3, p.lug_r_out + 0.3,
                      p.lug_angle - a, p.lug_angle + a + p.beak_travel + 3.0)
    return lug_slot + strut_channel(p)


def spring_far_angle(p: GripperParams) -> float:
    """Angular position (deg) of the strut channel's outermost corner."""
    start, axis, out = strut_frame(p)
    far = start + axis * p.strut_length + out * (p.strut_width / 2 + p.strut_room)
    return degrees(np.arctan2(far[1], far[0])) % 360, float(np.hypot(*far))


def hub_wing(p: GripperParams):
    a = lug_half_angle(p)
    wall = degrees(p.hub_wing_wall / p.strut_radius)
    lug_end = p.lug_angle + a + p.beak_travel + 3.0
    far_angle, far_r = spring_far_angle(p)
    r_out = max(p.lug_r_out + 0.3, far_r)
    return sector(p.jaw_hub_radius - 1.0, r_out + p.hub_wing_wall,
                  p.lug_angle - a - wall, max(far_angle, lug_end) + wall)


# ---------------------------------------------------------------------------
# Hub
# ---------------------------------------------------------------------------
def hood(p: GripperParams):
    """Hub ring plus the walls around the cam slot, joined by a web to the
    ring at the slot's radial end. The space under the slot's dwell is left
    free, so the beak can be full depth at its root."""
    hub = circle(0, 0, p.jaw_hub_radius)
    path = slot_path(p)
    wall_r = p.cam_pin_radius + p.slot_clearance + p.slot_wall
    walls = stadium_path(path, wall_r, step=0.5)
    web = hull_of(hub, circle(*path[0], wall_r), circle(*path[int(np.argmin(path[:, 1]))], wall_r))
    return hub + web + walls


def hub_parts(p: GripperParams):
    """Simple pieces whose union contains the hub (for swept envelopes)."""
    return [hood(p), hub_wing(p)]


@lru_cache(maxsize=4)
def hub_outer(p: GripperParams):
    """Hub silhouette with its pocket and slot filled."""
    return soften(hood(p) + hub_wing(p), 2.0)


@lru_cache(maxsize=4)
def hub_face(p: GripperParams):
    slot = stadium_path(slot_path(p), p.cam_pin_radius + p.slot_clearance)
    bore = circle(0, 0, p.pivot_pin_radius + p.pivot_clearance + p.insert_relief)
    return hub_outer(p) - slot - bore - hub_pocket(p)


@lru_cache(maxsize=4)
def jaw_hub(p: GripperParams):
    return prism(hub_face(p), p.l2_bottom, p.l2_top).clean()


# ---------------------------------------------------------------------------
# Beak
# ---------------------------------------------------------------------------
@lru_cache(maxsize=4)
def beak_profile(p: GripperParams):
    """The jaw itself: a tapered beak with a grip wave and a square hook whose
    back face is vertical and whose flat underside closes onto the lower jaw.
    Its top edge stays below the slider even with the beak sprung fully open."""
    at, tip = p.aperture_top, p.jaw_tip_x
    wa, wb = wave_span(p.upper_wave_start, p.upper_waves, p.ridge_pitch)
    hx, ny = hook_nose(p)
    face = rounded_polygon(
        [(2, -6), (14, at), (wa, at), (wa, at - p.ridge_height), (wb, at - p.ridge_height),
         (wb, at), (hx, at), (hx, ny), (tip - 3, ny), (tip + 1.5, ny + 3), (tip + 2, at - 1),
         (tip - 3, at + 5), (46, at + 10.5), (26, at + 13.0), (8, at + 13.0)],
        [0, 3, 0, 0, 0, 0, 2, p.hook_corner, 4, 3, 3, 5, 30, 0, 0])
    return face - grip_wave(wa, p.upper_waves, at, depth=p.ridge_height,
                            wavelength=p.ridge_pitch, material_below=False)


def beak_arm(p: GripperParams):
    """Layer-1 arm from the boss back under the hub's wing: carries the lug and
    supports the strut at every spring position."""
    a = lug_half_angle(p)
    far_angle, far_r = spring_far_angle(p)
    r_out = max(p.lug_r_out, far_r)
    return sector(p.jaw_boss_radius - 1.0, r_out, p.lug_angle - a, far_angle + 1.0)


def beak_l1_parts(p: GripperParams):
    """Simple pieces whose union is the beak's layer-1 footprint."""
    return [circle(0, 0, p.jaw_boss_radius), beak_profile(p), beak_arm(p)]


@lru_cache(maxsize=4)
def beak_l1_face(p: GripperParams):
    """Layer-1 footprint. Its shape keeps it clear of the slider through the
    stroke and the beak's spring travel (``validate.py`` checks this)."""
    blank = beak_l1_parts(p)
    face = soften(blank[0] + blank[1] + blank[2], 2.0)
    return face - circle(0, 0, p.pivot_pin_radius + p.pivot_clearance)


@lru_cache(maxsize=4)
def hub_in_beak(p: GripperParams):
    """Hub silhouette seen from the beak over its spring travel, grown by a
    running clearance."""
    from sweeps import rotated_sweep
    from shapes import grow_union
    angles = -np.linspace(0, p.beak_travel, int(np.ceil(p.beak_travel / 0.5)) + 1)
    return rotated_sweep(grow_union(hub_parts(p), 0.3), angles)


def beak_top_clip(p: GripperParams):
    """Region under the beak's full-depth top edge: a smooth line kept below
    everything that passes over the beak (the hub's hood and ring over the
    beak's spring travel, and the slider's cam pin). Drawn explicitly rather
    than cut by those swept envelopes, whose booleans leave edges too small
    to fillet; ``validate.py`` checks the clearance through the motion.
    ``beak_top_lift`` sets where its hard limit against the hood falls."""
    lift = p.beak_top_lift
    pts_r = [((11.0, -30), 0), ((11.0, -5.0), 2.0), ((16.0, 4.4 + lift), 3.0), ((27.0, 4.3 + lift), 4.0),
             ((32.0, 6.0), 3.0), ((36.0, 12.0), 0), ((36.0, 40), 0), ((100, 40), 0), ((100, -30), 0)]
    return rounded_polygon([q for q, _ in pts_r], [r for _, r in pts_r])


def slim_zone(p: GripperParams, back: float = 0.0):
    """Everything ahead of ``beak_slim_x - back``: where the beak is layer 1 only."""
    x = p.beak_slim_x - back
    return polygon([(x, -60), (200, -60), (200, 60), (x, 60)])


def _l2_jaw(p: GripperParams, slim: bool = True):
    jaw = beak_profile(p) & beak_top_clip(p)
    if slim:
        jaw = jaw - slim_zone(p)
    jaw = soften(jaw, 2.0)
    return sorted(jaw.faces(), key=lambda f: f.area, reverse=True)[0]


def beak_l2_parts(p: GripperParams):
    """The jaw in layer 2 (behind the slim front), and the lug."""
    return [_l2_jaw(p), lug(p)]


@lru_cache(maxsize=4)
def beak_l2_face(p: GripperParams):
    """Full-depth part of the beak: the jaw under the hub's sweep, plus the lug."""
    jaw, lug_face = beak_l2_parts(p)
    return jaw + lug_face


def beak_outer(p: GripperParams):
    """Beak's plan silhouette over both layers, holes filled."""
    out = None
    for piece in beak_l1_parts(p) + beak_l2_parts(p):
        out = piece if out is None else out + piece
    return out


def beak_parts(p: GripperParams):
    return beak_l1_parts(p) + beak_l2_parts(p)


@lru_cache(maxsize=4)
def upper_jaw(p: GripperParams):
    """The beak. Behind ``beak_slim_x`` it is one full-depth (layers 1 + 2)
    block; its front, the part that goes into the fish's mouth, is a 5 mm
    layer-1 blade, reached down a 45 degree ramp. The boss and arm under the
    hub are layer 1 only.

    The full-depth jaw prism is cut by one solid (a wedge behind the ramp
    plus a slab at blade height ahead of it), so the block and blade are a
    single body, then every exposed edge is rounded except the ramp's top
    edge, which is already an obtuse 135 degrees (rounding it leaves OCCT a
    corner patch it cannot close)."""
    from build123d import Box, Plane, Polygon, Pos, extrude
    jaw = _l2_jaw(p, slim=False) + lug(p)
    l1 = beak_l1_face(p)
    r = p.jaw_edge_fillet
    sx, z0, z1, z2 = p.beak_slim_x, p.l1_bottom, p.l1_top, p.l2_top
    rise = z2 - z1

    def at(solid, z):
        return [e for e in solid.edges() if all(abs(v.Z - z) < 0.01 for v in e.vertices())]

    def ramp_top(e):
        return (all(abs(v.Z - z2) < 0.01 for v in e.vertices())
                and abs(e.center().X - (sx - rise)) < 0.05)

    wedge = extrude(Plane.XZ * Polygon((-200, -50), (sx, -50), (sx, z1), (sx - rise - 5, z2 + 5),
                                       (-200, z2 + 5), align=None), amount=200, both=True)
    slab = Pos(sx - 1 + 100, 0, (z1 - 50) / 2) * Box(200, 400, z1 + 50)
    beak = prism(jaw, z0, z2) & (wedge + slab)
    try:
        beak = fillet(at(beak, z0), r)
        ramp = [f for f in beak.faces() if f.geom_type.name == 'PLANE'
                and f.normal_at().X > 0.2 and f.normal_at().Z > 0.2]
        edges = ([e for e in at(beak, z2) if not ramp_top(e)]
                 + [e for e in ramp[0].edges() if not ramp_top(e)]
                 + [e for e in at(beak, z1) if e.center().X > sx - 0.01])
        beak = fillet(edges, r)
    except Exception:  # noqa: BLE001  OCCT raises several types here
        print('  note: beak edge fillets skipped')
    # The pin bore is already in the layer-1 face; the full-depth block stays
    # clear of the hub ring, so no further cut is needed.
    return (beak + prism(l1 - jaw, z0, z1)).clean()


def blade_thickness(p: GripperParams, x: float) -> float:
    """Beak thickness (Z) at ``x``: full depth, down the ramp, then the blade."""
    z1, z2 = p.l1_top, p.l2_top
    return min(z2, z1 + max(p.beak_slim_x - x, 0.0)) - p.l1_bottom


# ---------------------------------------------------------------------------
# TPU spring
# ---------------------------------------------------------------------------
SPRING_Z_CLEARANCE = 0.2


@lru_cache(maxsize=4)
def jaw_spring(p: GripperParams):
    """TPU 95A strut, as printed (pre-bowed, ``strut_preload`` longer than its
    gap), at its place in the hub's channel."""
    face = strut_outline(p, p.strut_length + p.strut_preload, p.strut_bow)
    return prism(face, p.l2_bottom + SPRING_Z_CLEARANCE, p.l2_top - SPRING_Z_CLEARANCE)


def spring_buckling_force(p: GripperParams) -> float:
    """Euler load (N) of the strut, bending in the plane."""
    h = p.jaw_thickness - 2 * SPRING_Z_CLEARANCE
    I = h * p.strut_width ** 3 / 12
    le = p.strut_end_factor * p.strut_length
    return np.pi ** 2 * p.tpu_modulus * I / le ** 2


def spring_force(p: GripperParams, compression: float) -> float:
    """Strut force (N) at an end-to-end compression (mm): linear (axial
    stiffness, softened by the pre-bow) up to the buckling load, then a
    gently rising plateau as it bows."""
    h = p.jaw_thickness - 2 * SPRING_Z_CLEARANCE
    k_axial = p.tpu_modulus * h * p.strut_width / p.strut_length
    k_pre = k_axial / (1 + 3 * (p.strut_bow / p.strut_width) ** 2)
    f_cr = spring_buckling_force(p)
    if compression * k_pre <= f_cr:
        return compression * k_pre
    extra = compression - f_cr / k_pre
    return f_cr * (1 + 0.15 * extra / p.strut_length)


def spring_rate(p: GripperParams) -> float:
    """Pre-buckling stiffness of the strut (N/mm)."""
    h = p.jaw_thickness - 2 * SPRING_Z_CLEARANCE
    k_axial = p.tpu_modulus * h * p.strut_width / p.strut_length
    return k_axial / (1 + 3 * (p.strut_bow / p.strut_width) ** 2)


def spring_torque(p: GripperParams, beta_deg: float) -> float:
    """Torque (N.mm) the strut puts between hub and beak with the beak sprung
    ``beta_deg`` open of the hub's catch (0 = on the catch)."""
    compression = p.strut_preload + p.strut_radius * radians(beta_deg)
    return spring_force(p, compression) * p.strut_radius


def strut_bow_at(p: GripperParams, compression: float) -> float:
    """Bow amplitude (mm) of the strut at a given end shortening (inextensible
    buckled column: a ~ (2 L / pi) sqrt(shortening / L)), at least its pre-bow."""
    L = p.strut_length
    return max(p.strut_bow, 2 * L / np.pi * np.sqrt(max(compression, 0) / L))
