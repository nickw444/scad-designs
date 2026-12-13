"""Construction helpers.

Axisymmetric parts are built in a local frame whose +Z is the spindle axis
(which is also their print direction: bed at the lowest Z). ``axial`` places
such a part on a station axis in the assembly frame (+X). Plate profiles are
2D faces in (Y, Z) extruded along +X with ``yz_prism``.
"""
from __future__ import annotations

from math import cos, pi, radians, sin, sqrt
from typing import Iterable, Sequence

import numpy as np
from build123d import (Align, Box, Circle, Cylinder, Face, Helix, Location, Plane, Polygon, Pos, Rot,
                       Wire, extrude, sweep)

CENTRE = (Align.CENTER, Align.CENTER, Align.MIN)


def polygon(points: Sequence[Sequence[float]]) -> Face:
    return Face(Wire.make_polygon([(float(x), float(y)) for x, y in points], close=True))


def hexagon(af: float, *, flat_y: bool = True) -> Face:
    """Regular hexagon, ``af`` across flats. ``flat_y`` puts a flat normal to
    local +Y (so a flat is on the bed when the prism lies along X)."""
    r = af / sqrt(3)
    start = 0.0 if flat_y else 30.0
    return polygon([(r * cos(radians(start + 60 * i)), r * sin(radians(start + 60 * i)))
                    for i in range(6)])


def regular(n: int, r: float, start_deg: float = 0.0) -> Face:
    return polygon([(r * cos(radians(start_deg + 360 * i / n)), r * sin(radians(start_deg + 360 * i / n)))
                    for i in range(n)])


def prism(face, z0: float, z1: float):
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0)


def cyl(r: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=CENTRE)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=CENTRE)


def yz_face(points) -> Face:
    """Face from (Y, Z) points, lying in the plane X = 0."""
    return Plane.YZ * polygon(points)


def yz_circle(y: float, z: float, r: float) -> Face:
    return Plane.YZ * (Pos(y, z) * Circle(r))


def yz_prism(face, x0: float, x1: float):
    """Extrude a face lying in X = 0 (from ``yz_face``) from x0 to x1."""
    return Pos(x0, 0, 0) * extrude(face, amount=x1 - x0)


def cyl_x(r: float, x0: float, x1: float, y: float, z: float):
    return Pos(x0, y, z) * Rot(Y=90) * Cylinder(r, x1 - x0, align=CENTRE)


def axial(shape, y: float, z: float, x0: float = 0.0, spin: float = 0.0):
    """Place a local-frame axisymmetric part (axis +Z, local z = 0 at its
    origin) on the station axis at (y, z), its local z = 0 at assembly X = x0,
    turned ``spin`` degrees about the axis."""
    return Pos(x0, y, z) * Rot(Y=90) * Rot(Z=spin) * shape


def _single(shape, expect: float | None = None, tol: float = 0.03) -> bool:
    """True when ``shape`` is one solid (and, if given, near ``expect`` mm³)."""
    if shape is None:
        return False
    solids = shape.solids()
    if len(solids) != 1:
        return False
    return expect is None or abs(solids[0].volume - expect) <= tol * expect


JITTER = (0.0, 0.013, -0.017, 0.029, -0.041, 0.057)


def _ridge_area(major_r, depth, crest, half_root, half_crest, overlap):
    minor_r = major_r - depth
    return overlap * 2 * half_root + depth * (half_root + half_crest)


def thread(major_r: float, pitch: float, z0: float, z1: float, depth: float, *,
           crest: float = 0.4, overlap: float = 0.4, widen: float = 0.0):
    """Right-hand 90°-included (45° flank) truncated V thread ridge on a core
    of radius ``major_r - depth`` from z0 to z1. Flanks at 45° print without
    support on either an external or internal thread. ``widen`` grows the
    ridge axially on each side (used to cut clearance into a nut).

    OCCT occasionally drops a helical sweep when trimming it; the trim is
    retried with micro-shifted planes until one solid of the expected volume
    comes back."""
    from math import hypot, pi
    minor_r = major_r - depth
    half_root = depth + crest / 2 - 0.02 + widen
    half_crest = crest / 2 + widen
    if 2 * half_root > pitch - 0.1:
        raise ValueError(f'thread depth {depth} too deep for pitch {pitch} with 45° flanks')
    length = z1 - z0
    helix = Helix(pitch, length + 2 * pitch, minor_r - overlap)
    pts = [(minor_r - overlap, -half_root), (minor_r, -half_root), (major_r, -half_crest),
           (major_r, half_crest), (minor_r, half_root), (minor_r - overlap, half_root)]
    ridge = sweep(Plane.XZ * Polygon(*pts, align=None), path=helix, is_frenet=True)
    ridge = Pos(0, 0, z0 - pitch) * ridge
    area = _ridge_area(major_r, depth, crest, half_root, half_crest, overlap)
    r_mean = minor_r - overlap / 2 + depth / 3
    expect = area * 2 * pi * r_mean * length / pitch
    for j in JITTER:
        trim = box(-4 * major_r, 4 * major_r, -4 * major_r, 4 * major_r, z0 + j, z1 - j)
        out = ridge & trim
        if _single(out, expect, 0.08):
            return out
    raise RuntimeError('thread trim failed for every jitter')


def _fuzzy_cut_volume(a, b, tol: float) -> float:
    """Volume of a - b by OCCT's fuzzy boolean (build123d only exposes the
    fuzzy value on fuse)."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    op = BRepAlgoAPI_Cut()
    op.SetFuzzyValue(tol)
    res = a._bool_op((a,), (b,), op)
    return 0.0 if res is None else sum(s.volume for s in res.solids())


def robust_fuse(a, b):
    """Fuse two solids where one is a helical sweep (a thread ridge).

    OCCT's exact booleans can misclassify a helical surface: they may return
    one perfectly valid solid that has silently dropped ``b`` (a thread
    vanishing from a nut), and the exact intersection can be wrong in the same
    way. So the reference is the fuzzy cut (b - a): the union must equal
    a + (b - a) to 0.5% of b. The exact fuse is tried first, then fuzzy ones."""
    out_vol = _fuzzy_cut_volume(b, a, 1e-4)
    expect = a.volume + out_vol

    def good(out):
        return (_single(out) and out.is_valid
                and abs(out.solids()[0].volume - expect) <= 0.005 * b.volume + 1e-6)

    out = a.fuse(b)
    if good(out):
        return out
    for tol in (1e-4, 3e-4, 1e-3):
        out = a.fuse(b, tol=tol)
        if _single(out) and not out.is_valid:
            out = out.fix()
        if good(out):
            return out
    raise RuntimeError(f'fuse failed or dropped a solid (expected {expect:.1f} mm3)')


def external_thread(major_r, pitch, z0, z1, depth, **kw):
    ridge = thread(major_r, pitch, z0, z1, depth, **kw)
    return robust_fuse(cyl(major_r - depth, z0, z1), ridge)


def internal_thread_cutter(major_r, pitch, z0, z1, depth, clearance):
    """Solid to subtract from a nut blank: the mating thread grown by
    ``clearance`` radially, plus axial widening so the 45° flanks also clear
    by about ``clearance`` normal to the flank."""
    widen = clearance * (sqrt(2) - 1)
    return (cyl(major_r - depth + clearance, z0, z1)
            + thread(major_r + clearance, pitch, z0, z1, depth, widen=widen))


def lead_in(r_hole: float, z: float, size: float, up: bool = True):
    """45° countersink cone at a hole mouth (z = face), ``size`` deep."""
    from build123d import Cone
    if up:
        return Pos(0, 0, z - size) * Cone(r_hole, r_hole + size, size, align=CENTRE)
    return Pos(0, 0, z) * Cone(r_hole + size, r_hole, size, align=CENTRE)


def arc_points(cy, cz, r, a0, a1, n=24):
    return [(cy + r * cos(radians(a)), cz + r * sin(radians(a))) for a in np.linspace(a0, a1, n)]


def bed_chamfer(r: float, size: float, z: float = 0.0):
    """Cutter for a 45° chamfer on the outer bottom edge of a cylinder of
    radius r whose bottom face is at z (elephant-foot relief)."""
    from build123d import Cone
    return cyl(r + 1, z - 0.01, z + size) - Pos(0, 0, z - 0.01) * Cone(r - size, r + 0.01, size + 0.02, align=CENTRE)


def top_chamfer(r: float, z: float, size: float):
    """Cutter for a 45° chamfer on the outer top edge (top face at z)."""
    from build123d import Cone
    return cyl(r + 1, z - size, z + 0.01) - Pos(0, 0, z - size - 0.01) * Cone(r + 0.01, r - size, size + 0.02, align=CENTRE)


def internal_thread(major_r: float, pitch: float, z0: float, z1: float, depth: float, clearance: float,
                    *, crest: float = 0.4, overlap: float = 0.6):
    """Inward ridge that mates with ``external_thread(major_r, pitch, ...)``
    built with the same z0 phase reference (``z_ref``) and leaves about
    ``clearance`` all round (radially and normal to the 45° flanks).

    Fuse it with a nut blank whose bore radius is ``major_r + clearance``.
    Built as a union (like the external thread) rather than by subtracting a
    cutter: OCCT meshes the result reliably.
    """
    widen = clearance * (sqrt(2) - 1)
    r_root = major_r + clearance
    r_crest = major_r - depth + clearance
    root_hw = pitch / 2 - crest / 2 - widen
    crest_hw = root_hw - depth
    if crest_hw < 0.1:
        raise ValueError('internal thread crest too thin; reduce depth or raise pitch')
    length = z1 - z0
    helix = Helix(pitch, length + 2 * pitch, r_root + overlap)
    pts = [(r_root + overlap, -root_hw), (r_root, -root_hw), (r_crest, -crest_hw),
           (r_crest, crest_hw), (r_root, root_hw), (r_root + overlap, root_hw)]
    ridge = sweep(Plane.XZ * Polygon(*pts, align=None), path=helix, is_frenet=True)
    return ridge, pitch


def internal_ridge(major_r, pitch, z_ref, z0, z1, depth, clearance):
    """Internal ridge, in phase with an external thread whose ridge helix
    started at ``z_ref`` (the z0 passed to ``external_thread``), trimmed to
    [z0, z1]."""
    import math
    k = math.floor((z0 - z_ref) / pitch) - 1
    start = z_ref + k * pitch
    ridge, _ = internal_thread(major_r, pitch, start, z1, depth, clearance)
    ridge = Pos(0, 0, start - pitch + pitch / 2) * ridge
    # Inset 0.05 mm from the nut's faces: coincident trims break the fuse.
    for j in JITTER:
        trim = box(-4 * major_r, 4 * major_r, -4 * major_r, 4 * major_r, z0 + 0.05 + abs(j), z1 - 0.05 - abs(j))
        out = ridge & trim
        if _single(out):
            return out
    raise RuntimeError('internal ridge trim failed for every jitter')
