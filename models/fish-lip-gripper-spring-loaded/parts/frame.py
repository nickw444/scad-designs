"""Frame (floor and walls, with the fixed lower jaw) and cover.

The body's outline is the handle, the head and the lower jaw. The floor
covers all of it; the cover covers the handle and head only, so the lower
jaw (outside the fish's mouth, under its chin) is the floor plus the
mechanism layer. In the mechanism layer the frame's walls are the outline
minus the swept envelopes of the lever and the band.

In the head the lever's riser sweeps a tall band, so the head is mostly the
floor and cover plates, tied together round the edges.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from build123d import Axis, Rot, fillet

from fasteners import M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS, M3_INSERT_PILOT_RADIUS, M3_INSERT_PILOT_DEPTH
from kinematics import frame_post
from params import GripperParams
from parts.lever import grip_wave, handle_bottom, wave_span
from shapes import circle, cylinder, grow, polygon, prism, trim_tiny


def front_radius(p: GripperParams) -> float:
    """Head front and the loop's back wall: one arc about the pivot. Every
    lever point keeps its distance from the pivot, so an arc about it is
    parallel to the motion everywhere: nothing can shear across it."""
    return p.throat_x


def _arc(r, a0, a1):
    """Arc about the pivot from angle ``a0`` to ``a1`` (either direction), as a
    three-point arc in path order: a negative-sweep CenterArc comes out as a
    reversed edge that OCCT's fillets then refuse."""
    from build123d import ThreePointArc
    return ThreePointArc(_on(r, a0), _on(r, (a0 + a1) / 2), _on(r, a1))


def _deg(y, r):
    return float(np.degrees(np.arcsin(y / r)))


def _on(r, a):
    return (r * np.cos(np.radians(a)), r * np.sin(np.radians(a)))


def _tangent_arc(p0, t0, p1):
    """Arc from ``p0`` (leaving along unit ``t0``) to ``p1``; a line if straight."""
    from build123d import Line, ThreePointArc
    v = p1 - p0
    cross = t0[0] * v[1] - t0[1] * v[0]
    if abs(cross) < 1e-6 * np.linalg.norm(v):
        return Line(tuple(p0), tuple(p1))
    n = np.array([-t0[1], t0[0]])
    r = float(v @ v) / (2 * float(n @ v))             # signed radius
    c = p0 + n * r
    a0 = np.arctan2(*(p0 - c)[::-1])
    a1 = np.arctan2(*(p1 - c)[::-1])
    sweep = (a1 - a0) % (2 * np.pi)
    if r < 0:
        sweep -= 2 * np.pi
    am = a0 + sweep / 2
    mid = c + abs(r) * np.array([np.cos(am), np.sin(am)])
    return ThreePointArc(tuple(p0), tuple(mid), tuple(p1))


def _biarc(p0, t0, p1, t1):
    """Two tangent arcs from (p0, t0) to (p1, t1): G1 at both ends."""
    v = p1 - p0
    tt = t0 + t1
    denom = 2 * (1 - float(t0 @ t1))
    if denom < 1e-9:
        d = float(v @ v) / (4 * float(v @ t1))
    else:
        vt = float(v @ tt)
        d = (-vt + np.sqrt(vt * vt + denom * float(v @ v))) / denom
    pm = (p0 + p1 + d * (t0 - t1)) / 2
    first = _tangent_arc(p0, t0, pm)
    # The second arc leaves pm along the first arc's end tangent.
    tm = first.tangent_at(1)
    second = _tangent_arc(pm, np.array([tm.X, tm.Y]), p1)
    return [first, second]


def smooth_spline(points, start, end, step: float = 6.0):
    """A smooth curve through ``points`` (start and end tangents as given,
    interior tangents along the chord of the neighbours), returned as a chain
    of tangent arcs: OCCT fillets along arcs reliably, but fails ("twisted
    surface", "walking failure") along long B-splines of varying curvature.
    The curve is a spline sampled every ``step`` mm and re-joined by biarcs,
    G1 at every joint and within a fraction of a millimetre of the spline."""
    from build123d import Spline
    pts = [np.asarray(q, float) for q in points]
    tans = [np.asarray(start, float)]
    for i in range(1, len(pts) - 1):
        d = pts[i + 1] - pts[i - 1]
        tans.append(d / np.linalg.norm(d))
    tans.append(np.asarray(end, float))
    curve = Spline(*[tuple(q) for q in pts], tangents=[tuple(v / np.linalg.norm(v)) for v in tans])
    n = max(2, int(np.ceil(curve.length / step)))
    samples = []
    for i in range(n + 1):
        u = i / n
        q, tg = curve.position_at(u), curve.tangent_at(u)
        samples.append((np.array([q.X, q.Y]), np.array([tg.X, tg.Y]) / np.hypot(tg.X, tg.Y)))
    samples[0] = (pts[0], tans[0] / np.linalg.norm(tans[0]))
    samples[-1] = (pts[-1], tans[-1] / np.linalg.norm(tans[-1]))
    edges = []
    for (a, ta), (b, tb) in zip(samples, samples[1:]):
        edges += _biarc(a, ta, b, tb)
    return edges


def _tangent(a, ccw=True):
    t = np.array([-np.sin(np.radians(a)), np.cos(np.radians(a))])
    return tuple(t if ccw else -t)


@lru_cache(maxsize=4)
def outline(p: GripperParams):
    """Plan of the whole body (floor outline), one flowing curve.

    Counter-clockwise: up the head front (an arc about the pivot), over the
    domed head and the handle's palm swell to the rounded butt (one spline),
    round the heel (an arc about the pivot, where the trigger leaves), along
    the straight underside the trigger closes against, down the head's back
    (another arc about the pivot, clear of the finger hook), along the
    underside sweeping into the lower jaw, round its nose and back over the
    ridge and the grip wave to the throat."""
    from build123d import Face, Line, Wire
    rf, rb, rh = front_radius(p), p.head_back_radius, p.heel_radius
    ab, hb = p.aperture_bottom, handle_bottom(p)
    tip, rt = p.jaw_tip_x + 1.5, p.aperture_bottom + p.lower_ridge
    a_s, a_top = _deg(ab, rf), p.head_front_angle
    wa, wb = wave_span(p.lower_wave_start, p.lower_waves, p.ridge_pitch)
    a_heel0, a_heel1 = -150.0, _deg(hb, rh)
    a_back0, a_back1 = _deg(hb, rb), p.head_back_angle
    top = [_on(rf, a_top), (p.head_dome_x, p.head_top), (p.head_dome_x - 18, p.head_top - 3.5),
           (58.0, p.handle_top + 2.5), (30.0, p.handle_top + 1.0), (4.0, p.handle_top + 1.0),
           (-12.0, p.handle_top - 2.5), (p.butt_x + 1.0, 24.0), (p.butt_x + 3.5, 5.0), _on(rh, a_heel0)]
    under_end = (tip - 7.0, p.lower_tip_bottom)
    nose_low = (tip, p.lower_tip_bottom + 2.0)
    under = [_on(rb, a_back1), (p.head_back_radius + 7.0, p.head_bottom),
             (p.throat_x - 3.0, p.head_bottom + 1.5), (p.throat_x + 20.0, p.lower_jaw_bottom + 0.5),
             under_end]
    d_nose = np.subtract(nose_low, under_end)
    edges = [
        _arc(rf, a_s, a_top),
        *smooth_spline(top, _tangent(a_top), _tangent(a_heel0)),
        _arc(rh, a_heel0, a_heel1),
        Line(_on(rh, a_heel1), _on(rb, a_back0)),
        _arc(rb, a_back0, a_back1),
    ]
    edges += [
        *smooth_spline(under, _tangent(a_back1, ccw=False), d_nose),
        Line(under_end, nose_low), Line(nose_low, (tip, rt)), Line((tip, rt), (p.hook_back_x, rt)),
        Line((p.hook_back_x, rt), (p.hook_back_x, ab)), Line((p.hook_back_x, ab), (wb, ab)),
        # Raised by the wave's depth over its span, then the wave is cut in.
        Line((wb, ab), (wb, ab + p.ridge_height)), Line((wb, ab + p.ridge_height), (wa, ab + p.ridge_height)),
        Line((wa, ab + p.ridge_height), (wa, ab)), Line((wa, ab), _on(rf, a_s)),
    ]
    face = Face(Wire(edges))
    from shapes import rounded
    face = rounded(face, [(_on(rh, a_heel1), 3.0), (_on(rb, a_back0), 4.0), (nose_low, 3.0),
                          ((tip, rt), 3.0), ((p.hook_back_x, rt), 3.0)])
    # The throat's floor corner and the ridge's inside corner stay sharp: they
    # split the otherwise all-tangent outline into two fillet chains (OCCT
    # cannot fillet it as one closed chain of splines and arcs).
    return face - grip_wave(wa, p.lower_waves, ab, depth=p.ridge_height,
                            wavelength=p.ridge_pitch, material_below=True)


def lower_jaw_zone(p: GripperParams):
    """Outside the front arc and below the loop roof: floor + mechanism only."""
    box = polygon([(0, -80), (240, -80), (240, p.aperture_top), (0, p.aperture_top)])
    return box - circle(0, 0, joint_radius(p))


def joint_radius(p: GripperParams) -> float:
    """Where the lower jaw (no cover) meets the head: just outside the front
    arc, so the cut never lands on a joint of the outline's arcs."""
    return front_radius(p) + 0.5


@lru_cache(maxsize=4)
def cover_outline(p: GripperParams):
    """Handle and head: everything inside the front arc (cut on the arc itself,
    so the throat's corner gets no jog)."""
    box = polygon([(0, -80), (240, -80), (240, p.aperture_top), (0, p.aperture_top)])
    face = outline(p) - (box - circle(0, 0, front_radius(p)))
    return sorted(face.faces(), key=lambda f: f.area, reverse=True)[0]


def bolt_sites(p: GripperParams):
    """Cover fixings: the pivot pin, the band's frame post, and posts in the
    handle and head clear of the lever's sweep."""
    fx, fy = frame_post(p)
    return [(0.0, 0.0), (float(fx), float(fy)), (74.0, p.handle_top - 4.0), (100.0, p.head_bottom + 6.5)]


def lanyard_site(p: GripperParams):
    """Behind the pivot, under the band's sweep."""
    return (p.butt_x + 7.0, 7.0)


def opened(region, r: float, px: float = 0.1):
    """Remove slivers and necks narrower than 2r from a planar region (found
    on a raster by a morphological opening; each thin cluster's slightly grown
    convex hull is cut from the exact geometry)."""
    from scipy import ndimage
    from scipy.spatial import ConvexHull
    from raster import mask
    box = region.bounding_box()
    xs, ys, m = mask(region, box.min.X - 1, box.max.X + 1, box.min.Y - 1, box.max.Y + 1, px)
    k = max(1, int(round(r / px)) - 1)
    yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
    core = ndimage.binary_opening(m, xx * xx + yy * yy <= k * k)
    # Pixels within 2 px of the core are raster fringe along a boundary, not a
    # sliver; without this a long, slightly jagged wall loses its whole length.
    thin = m & ~ndimage.binary_dilation(core, iterations=2)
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


def pinch_zone(p: GripperParams):
    """Head front a lip could reach: the slot between the floor and cover
    plates where the upper jaw comes out of the head."""
    rf = front_radius(p)
    ring = circle(0, 0, rf + 1.0) - circle(0, 0, rf - 8.0)
    return ring & polygon([(0, p.aperture_bottom), (240, p.aperture_bottom), (240, 80), (0, 80)])


def pinch_relief(p: GripperParams):
    """Frame wall within ``pinch_gap`` of the lever's sweep at the head front,
    removed so the upper jaw cannot nip a lip against the throat wall (closing)
    or the head's top wall (opening)."""
    from sweeps import lever_world
    return lever_world(p, p.pinch_gap) & pinch_zone(p)


def closing_stop_pad(p: GripperParams):
    """Block under the riser's foot that holds the lever closed (angle 0)."""
    from parts.lever import lever_parts, trigger_top
    x1 = p.trigger_front_x
    y = trigger_top(p, x1) - 13.0
    box = polygon([(x1 + 8.0, y - 4.0), (x1 + 16.0, y - 4.0), (x1 + 16.0, y + 0.5), (x1 + 8.0, y + 0.5)])
    from sweeps import union_faces
    return box - union_faces(lever_parts(p))


def opening_stop_pad(p: GripperParams):
    """Block behind the horn plate that stops the lever at ``stop_angle``."""
    from parts.lever import lever_parts
    from sweeps import union_faces
    pad = polygon([(-14.0, 6.0), (-6.0, 6.0), (-6.0, 13.0), (-14.0, 13.0)])
    return (pad - Rot(Z=p.stop_angle) * union_faces(lever_parts(p))
            - circle(0, 0, p.hub_radius + p.sweep_clearance))


@lru_cache(maxsize=4)
def walls(p: GripperParams):
    """Mechanism-layer walls: the outline minus the lever's and the band's
    swept envelopes, the slivers removed, plus the two stop pads."""
    from sweeps import band_world, lever_world
    moving = lever_world(p, p.sweep_clearance) + band_world(p, p.band_clearance)
    region = outline(p) - moving - pinch_relief(p)
    region = trim_tiny(opened(region, p.min_wall / 2))
    region = region + ((closing_stop_pad(p) + opening_stop_pad(p)) & outline(p))
    fx, fy = frame_post(p)
    region = region + circle(0, 0, p.pivot_pin_radius) + circle(float(fx), float(fy), p.post_radius)
    return region


def edges_at(shape, z, keep=lambda e: True):
    return [e for e in shape.edges().filter_by_position(Axis.Z, z - 0.01, z + 0.01) if keep(e)]


@lru_cache(maxsize=4)
def lower_jaw(p: GripperParams):
    """Mechanism-layer part of the lower jaw ahead of the throat face, its
    exposed top edges rounded; it meets the head at the throat face."""
    # Straight from the outline: the lever never comes into the lower jaw (the
    # pinch check holds it ``tip_gap`` away), so the sweep's clearance must not
    # nibble the ridge under the hook.
    face = outline(p) & lower_jaw_zone(p)
    face = sorted(face.faces(), key=lambda f: f.area, reverse=True)[0]
    jaw = prism(face, 0, p.gap)
    rj = joint_radius(p)
    not_back = lambda e: abs(np.hypot(e.center().X, e.center().Y) - rj) > 0.05
    return fillet(edges_at(jaw, p.gap, not_back), p.jaw_edge_fillet)


@lru_cache(maxsize=4)
def frame(p: GripperParams):
    floor = prism(outline(p), -p.floor, 0)
    floor = fillet(edges_at(floor, -p.floor), p.floor_fillet)
    behind = walls(p) - lower_jaw_zone(p)
    body = floor + prism(behind, 0, p.gap) + lower_jaw(p)
    for x, y in bolt_sites(p):
        body = body - cylinder(x, y, M3_INSERT_PILOT_RADIUS, p.gap - M3_INSERT_PILOT_DEPTH, p.gap + 0.1)
    lx, ly = lanyard_site(p)
    body = body - cylinder(lx, ly, 3.0, -p.floor - 1, p.gap + 1)
    return body.clean()


@lru_cache(maxsize=4)
def cover(p: GripperParams):
    z0, z1 = p.gap, p.top
    plate = prism(cover_outline(p), z0, z1)
    plate = fillet(edges_at(plate, z1), p.cover_fillet)
    for x, y in bolt_sites(p):
        plate = plate - cylinder(x, y, M3_CLEARANCE_RADIUS, z0 - 1, z1 + 1)
        plate = plate - cylinder(x, y, M3_COUNTERBORE_RADIUS, z1 - p.counterbore_depth, z1 + 1)
    lx, ly = lanyard_site(p)
    plate = plate - cylinder(lx, ly, 3.0, z0 - 1, z1 + 1)
    return plate.clean()
