"""Frame (body with the fixed lower jaw) and lid.

The frame is printed floor-down. Above the floor it is the complement of the
moving parts' swept envelopes: wherever nothing passes in layer 1 it rises to
the top of layer 1, and wherever nothing passes in either layer it rises to
the lid. That leaves the slider channel, the thumb opening, the jaw window and
the hard stops exactly where the motion needs them, and a solid, buoyant body
everywhere else.

The lid is printed inner-face down, so its counterbores open upward with no
bridging, and its outer edges are filleted on top.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from build123d import Axis, Face, Line, Rot, Spline, Wire, chamfer, fillet

from fasteners import (M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS,
                       M3_INSERT_PILOT_DEPTH, M3_INSERT_PILOT_RADIUS)
from kinematics import stop_angle, stroke
from params import GripperParams
from parts.jaw import beak_outer, grip_wave, wave_span
from parts.slider import detent_bump_centre
from shapes import circle, cylinder, grow, polygon, prism, rounded_polygon, soften
from sweeps import (beak_l1_world, beak_l2_world, hub_l2_world, slider_l1_world,
                    slider_l2_world)


def handle_face(p: GripperParams):
    """Handle: straight top (the slider runs under it), a soft spline underside
    with shallow grooves for the middle, ring and little fingers (the index
    finger sits behind the guard), and a palm swell at the butt."""
    from sweeps import travel
    ht, rear, hb = p.handle_top, p.handle_rear, p.handle_bottom
    g, pitch = p.finger_groove_depth, p.finger_pitch
    # The straight top covers the slider's channel back to its rear end at
    # the open overtravel, plus a margin.
    top_end = travel(p)[0] - p.slider_length - 4.0
    if top_end - (rear + 12) < 4.0:
        raise ValueError('handle too short for the slider: raise handle_rear or slider_length')
    # Middle, ring and little finger grooves, behind the index finger's place
    # at the guard; ridges between them.
    grooves = [-42.0 - k * pitch for k in range(3)]
    under = []
    for k, x in enumerate(grooves[::-1]):
        lift = (0.6, 0.2, -0.2)[k]
        under.append((x, hb - lift))
        if k < 2:
            under.append((x + pitch / 2, hb - lift - g))
    # One spline from the end of the straight top, round the butt and along
    # the underside: tangent at both ends.
    curve = [(top_end, ht), ((top_end + rear + 12) / 2, ht - 1.2), (rear + 12, ht - 3.5),
             (rear + 2, ht - 10), (rear, ht - 21), (rear + 3, hb - 4), (rear + 15, hb - 5.5),
             (grooves[-1] - 9, hb - 2.5), *under, (-33, hb + 0.2), (-24, hb)]
    wire = Wire([Line((-22, ht), curve[0]), Spline(*curve, tangents=[(-1, 0), (1, 0)]),
                 Line(curve[-1], (-16, hb)), Line((-16, hb), (-16, ht)), Line((-16, ht), (-22, ht))])
    return Face(wire)


def head_face(p: GripperParams):
    """Round head centred on the jaw pivot, cut square at the back by the thumb
    stop and, ahead of the throat, at the aperture top."""
    ce = p.cover_edge
    clip = polygon([(p.head_rear, p.handle_bottom), (0, -16), (p.throat_x + 6, -16),
                    (p.throat_x + 6, ce), (100, ce), (100, 100), (p.head_rear, 100)])
    return circle(0, 0, p.head_radius) & clip


def _lower_nose(p: GripperParams):
    """Top of the lower jaw's nose: flat at the aperture floor, or a ridge
    ``lower_ridge`` high whose back face lines up with the hook's."""
    tip, ab, h = p.jaw_tip_x, p.aperture_bottom, p.lower_ridge
    if h <= 0:
        return [((tip + 1.5, ab), 3)]
    if h < 5.0:
        raise ValueError('lower_ridge must be 0 or at least 5 mm (corner radii)')
    return [((tip + 1.5, ab + h), 3), ((p.hook_back_x, ab + h), 3), ((p.hook_back_x, ab), 1.5)]


def jaw_face(p: GripperParams):
    """Finger guard sweeping down from the handle into the beak-like lower jaw.
    Its top is flat from the grip wave to the nose, under the upper hook."""
    ab, lb, tip, hb = (p.aperture_bottom, p.lower_jaw_bottom,
                           p.jaw_tip_x, p.handle_bottom)
    wa, wb = wave_span(p.lower_wave_start, p.lower_waves, p.ridge_pitch)
    pts_r = [((-44, 0), 0), ((-38, hb + 1), 0), ((-25, hb - 2.5), 12), ((-9, lb + 0.5), 18),
             ((36, lb), 80), ((tip - 8, lb + 3.5), 8), ((tip + 1.5, lb + 7), 3),
             *_lower_nose(p), ((wb, ab), 0), ((wb, ab + p.ridge_height), 0),
             ((wa, ab + p.ridge_height), 0), ((wa, ab), 0), ((p.throat_x + 6, ab), 0),
             ((p.throat_x + 6, p.cover_edge), 0),
             ((0, p.cover_edge), 0)]
    face = rounded_polygon([q for q, _ in pts_r], [r for _, r in pts_r])
    return face - grip_wave(wa, p.lower_waves, ab, depth=p.ridge_height,
                            wavelength=p.ridge_pitch, material_below=True)


@lru_cache(maxsize=4)
def outline(p: GripperParams):
    """Side profile of the whole body, aperture excluded. Every corner is
    rounded except the thumb stop's root and the throat's top, which the
    slider pad and the jaw seat against, and the aperture's back-bottom corner,
    where the lower jaw's joint line crosses square."""
    face = handle_face(p) + head_face(p) + jaw_face(p)
    keep = [(p.head_rear, p.handle_top), (p.throat_x + 6, p.cover_edge),
            (p.throat_x + 6, p.aperture_bottom)]
    face = round_near(face, [((p.head_rear, head_top_at_stop(p)), 4.0),
                             (_disc_meets_aperture(p), 5.0)])
    return soften(face, 6.0, keep=keep)


def head_top_at_stop(p: GripperParams) -> float:
    return float(np.sqrt(p.head_radius ** 2 - p.head_rear ** 2))


def _disc_meets_aperture(p: GripperParams):
    return (float(np.sqrt(p.head_radius ** 2 - p.cover_edge ** 2)), p.cover_edge)


def round_near(face, corners, tol=1.0):
    """Fillet the vertex nearest each point (within ``tol``)."""
    for (x, y), r in corners:
        verts = sorted(face.vertices(), key=lambda v: (v.X - x) ** 2 + (v.Y - y) ** 2)
        if not verts or (verts[0].X - x) ** 2 + (verts[0].Y - y) ** 2 > tol ** 2:
            raise ValueError(f'no outline vertex near ({x:.1f}, {y:.1f})')
        face = fillet([verts[0]], r)
    return face


def jaw_joint_x(p: GripperParams) -> float:
    """Where the full-height head meets the layer-1 lower jaw: 1 mm ahead of
    the throat face, so the cut crosses the aperture's corner arc instead of
    running tangent to it."""
    return p.throat_x + 7


def lower_jaw_zone(p: GripperParams):
    """Lower jaw ahead of the head: floor + layer 1 only, no lid."""
    x = jaw_joint_x(p)
    y = p.cover_edge - 0.5                 # clear of the window edge: no coincident edges
    return polygon([(x, -100), (200, -100), (200, y), (x, y)])


@lru_cache(maxsize=4)
def lid_outline(p: GripperParams):
    """Head, handle and finger guard: everything but the lower jaw."""
    face = outline(p) - lower_jaw_zone(p)
    bottom = min((v for v in face.vertices() if abs(v.X - jaw_joint_x(p)) < 0.05),
                 key=lambda v: v.Y)
    return round_near(face, [((bottom.X, bottom.Y), 5.0)])


def bolt_sites(p: GripperParams):
    """Lid fixings: the jaw pivot pin plus posts in solid frame."""
    return [(0.0, 0.0), (-14.0, 33.0), (-62.0, 1.5), (p.handle_rear + 20.0, 11.0), (9.5, -24.0)]


@lru_cache(maxsize=4)
def regions(p: GripperParams):
    """(layer-1 region, full-height region) of the head and handle, before
    features. The lower jaw ahead of the throat is built separately."""
    body = outline(p)
    l1_moving = beak_l1_world(p, p.sweep_clearance) + slider_l1_world(p, p.slide_clearance)
    l2_moving = (hub_l2_world(p, p.sweep_clearance) + beak_l2_world(p, p.sweep_clearance)
                 + slider_l2_world(p, p.slide_clearance))
    l1 = opened(body - l1_moving, p.min_wall / 2)
    full = opened(l1 - l2_moving, p.min_wall / 2)
    relief = pinch_relief(p)
    full = full - relief + stop_pad(p)
    zone = lower_jaw_zone(p)
    return l1 - relief - zone, full - zone


def jaw_outer(p: GripperParams):
    """The beak's full plan silhouette (both layers, no holes): the part of
    the upper jaw that seats on the stop and meets the fish."""
    return beak_outer(p)


def pinch_relief(p: GripperParams):
    """Frame within ``pinch_gap`` of the closed jaw on its aperture side (ahead
    of the stop contact, below the pivot), removed so tissue cannot be pinched
    between the jaw and the frame. The stop contact itself sits 4 mm behind
    the throat face."""
    from parts.jaw import beak_parts
    from shapes import grow_union
    a = float(np.degrees(stop_angle(p)))
    near = Rot(Z=a) * grow_union(beak_parts(p), p.pinch_gap)
    box = polygon([(stop_front(p), -40), (100, -40), (100, 0), (stop_front(p), 0)])
    return near & box


def stop_front(p: GripperParams) -> float:
    """Front of the stop contact: 3 mm behind the throat face, out of reach of
    tissue, and where the beak is already nearly full depth."""
    return p.throat_x + 3


def opened(region, r: float, px: float = 0.1):
    """Remove slivers and necks narrower than 2r from a planar region.

    OCCT's 2D offsets fail on these swept boundaries (and split at exactly the
    necks we want gone), so the thin parts are found on a raster (a
    morphological opening) and each thin cluster's slightly grown convex hull
    is cut from the exact geometry. Clusters are small, so this only removes
    the slivers themselves."""
    from scipy import ndimage
    from scipy.spatial import ConvexHull
    from raster import mask
    box = region.bounding_box()
    xs, ys, m = mask(region, box.min.X - 1, box.max.X + 1, box.min.Y - 1, box.max.Y + 1, px)
    k = max(1, int(round(r / px)) - 1)
    yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
    thin = m & ~ndimage.binary_opening(m, xx * xx + yy * yy <= k * k)
    labels, count = ndimage.label(thin)
    out = region
    for i in range(1, count + 1):
        jj, ii = np.nonzero(labels == i)
        if len(jj) * px * px < 0.05:
            continue
        pts = np.column_stack([xs[ii], ys[jj]])
        pts = np.vstack([pts + d for d in ((px, 0), (-px, 0), (0, px), (0, -px))])
        hull = pts[ConvexHull(pts).vertices]
        out = out - grow(polygon([tuple(q) for q in hull]), 0.15)
    return out


def stop_pad(p: GripperParams):
    """Throat block that holds the closed jaw at ``stop_angle``."""
    at, x1 = p.aperture_top, stop_front(p)
    pad = polygon([(x1 - 6, at - 5), (x1, at - 5), (x1, at + 1.5), (x1 - 6, at + 1.5)])
    pad = pad - Rot(Z=float(np.degrees(stop_angle(p)))) * jaw_outer(p)
    return pad - circle(0, 0, p.jaw_hub_radius + p.sweep_clearance)


def detent_notches(p: GripperParams):
    bx, by = detent_bump_centre(p)
    s0, s1 = stroke(p)
    return [circle(bx + s, by, 1.5 + 0.1) for s in (s0, s1)]


def edges_at(shape, z, keep=lambda e: True):
    return [e for e in shape.edges().filter_by_position(Axis.Z, z - 0.01, z + 0.01) if keep(e)]


@lru_cache(maxsize=4)
def lower_jaw(p: GripperParams):
    """Layer-1 part of the lower jaw, standing on the floor ahead of the throat
    face, with its exposed top edges rounded. The fillets run into the
    full-height head at the throat face."""
    back = jaw_joint_x(p)
    face = outline(p) & lower_jaw_zone(p)
    jaw = prism(face, 0, p.l1_top)
    not_back = lambda e: max(v.X for v in e.vertices()) > back + 0.05
    return fillet(edges_at(jaw, p.l1_top, not_back), p.jaw_edge_fillet)


@lru_cache(maxsize=4)
def frame(p: GripperParams):
    l1, full = regions(p)
    floor = prism(outline(p), -p.floor, 0)
    floor = fillet(edges_at(floor, -p.floor), p.floor_fillet)
    # Every block stands exactly on the floor's top face and the lower jaw
    # meets the head exactly at the throat face: OCCT fuses touching faces
    # reliably, but not overlaps whose side walls coincide.
    body = floor + prism(l1, 0, p.l1_top) + prism(full, 0, p.gap)
    body = body + lower_jaw(p)
    body = body + cylinder(0, 0, p.pivot_pin_radius, 0, p.gap)
    for notch in detent_notches(p):
        body = body - prism(notch, 0, p.gap + 0.1)
    for x, y in bolt_sites(p):
        body = body - cylinder(x, y, M3_INSERT_PILOT_RADIUS, p.gap - M3_INSERT_PILOT_DEPTH, p.gap + 0.1)
    lx, ly = lanyard_site(p)
    body = body - cylinder(lx, ly, p.lanyard_radius, -p.floor - 1, p.gap + 1)
    return body.clean()


def lanyard_site(p: GripperParams):
    return (p.handle_rear + 10.0, (p.handle_top + p.handle_bottom) / 2 - 1.0)


@lru_cache(maxsize=4)
def lid(p: GripperParams):
    z0, z1 = p.gap, p.gap + p.lid
    plate = prism(lid_outline(p), z0, z1)
    plate = fillet(plate.edges().filter_by_position(Axis.Z, z1 - 0.01, z1 + 0.01), p.lid_fillet)
    plate = chamfer(plate.edges().filter_by_position(Axis.Z, z0 - 0.01, z0 + 0.01), p.seam_chamfer)
    for x, y in bolt_sites(p):
        plate = plate - cylinder(x, y, M3_CLEARANCE_RADIUS, z0 - 1, z1 + 1)
        plate = plate - cylinder(x, y, M3_COUNTERBORE_RADIUS, z1 - p.counterbore_depth, z1 + 1)
    lx, ly = lanyard_site(p)
    plate = plate - cylinder(lx, ly, p.lanyard_radius, z0 - 1, z1 + 1)
    return plate.clean()
