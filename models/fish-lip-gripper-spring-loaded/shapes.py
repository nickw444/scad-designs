"""Planar (XY) build123d helpers. Every part is a stack of extruded 2D faces."""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from math import cos, radians, sin

import numpy as np
from build123d import (Circle, Face, Pos, Rot, Sketch,
                       Solid, Wire, extrude, fillet, make_hull, offset)


def polygon(points: Sequence[Sequence[float]]) -> Face:
    """Planar face, always counter-clockwise (normal +Z): faces of opposite
    orientation do not fuse, and extrude the wrong way."""
    pts = [(float(x), float(y)) for x, y in points]
    signed = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    if signed < 0:
        pts = pts[::-1]
    return Face(Wire.make_polygon(pts, close=True))


def circle(x: float, y: float, r: float) -> Sketch:
    return Pos(x, y) * Circle(r)


def rounded(face, corners: Iterable[tuple[tuple[float, float], float]], tol: float = 0.05):
    """Fillet selected vertices of a 2D face, each by its own radius.

    ``corners`` is ``((x, y), radius)``; a vertex within ``tol`` of the point
    is rounded.
    """
    shape = face
    for (x, y), r in corners:
        verts = [v for v in shape.vertices()
                 if abs(v.X - x) < tol and abs(v.Y - y) < tol]
        if not verts:
            raise ValueError(f'no vertex at ({x}, {y}) to fillet')
        shape = fillet(verts, r)
    return shape


def rounded_polygon(points, radii) -> Face:
    """Polygon with a per-vertex fillet radius (0 leaves the corner sharp)."""
    face = polygon(points)
    corners = [(tuple(p), r) for p, r in zip(points, radii) if r > 0]
    return rounded(face, corners) if corners else face


def stadium_path(points: np.ndarray, radius: float, *, step: float = 0.25):
    """Union of hulls of consecutive circles along a polyline (a swept disc).

    Consecutive points closer than ``step`` are merged; a path that folds back
    on itself is handled because each segment is hulled independently. Keep
    ``step`` small: chords across a sharp fold cut the slot short.
    """
    keep = [points[0]]
    for pt in points[1:]:
        if np.linalg.norm(pt - keep[-1]) >= step:
            keep.append(pt)
    if np.linalg.norm(points[-1] - keep[-1]) > 1e-6:
        keep.append(points[-1])
    pieces = [circle(*keep[0], radius)]
    for a, b in zip(keep[:-1], keep[1:]):
        pieces.append(make_hull((circle(*a, radius).edges() + circle(*b, radius).edges())))
    # Discs at the turning points of the distance from the origin (the pivot):
    # where a yoke slot folds back on itself the decimated chords miss the
    # innermost point by up to ``step``.
    r = np.linalg.norm(points, axis=1)
    for i in np.where(np.diff(np.sign(np.diff(r))) != 0)[0] + 1:
        pieces.append(circle(*points[i], radius))
    out = pieces[0]
    for piece in pieces[1:]:
        out = out + piece
    return out


def hull_of(*faces):
    edges = []
    for f in faces:
        edges += f.edges()
    return make_hull(edges)


def grow(face, amount: float):
    """Outward (positive) or inward (negative) 2D offset with round corners."""
    return offset(face, amount)


def place(face, angle_deg: float = 0.0, dx: float = 0.0, dy: float = 0.0):
    """Rotate about the origin (pivot A), then translate."""
    return Pos(dx, dy) * Rot(Z=angle_deg) * face


def prism(face, z0: float, z1: float) -> Solid:
    """Extrude a planar XY face between absolute heights."""
    return Pos(0, 0, z0) * extrude(face, z1 - z0, dir=(0, 0, 1))


def cylinder(x: float, y: float, r: float, z0: float, z1: float) -> Solid:
    return prism(circle(x, y, r), z0, z1)


def union_all(items):
    items = list(items)
    out = items[0]
    for item in items[1:]:
        out = out + item
    return out


def arc_points(cx, cy, r, a0_deg, a1_deg, n=24):
    return [(cx + r * cos(radians(a)), cy + r * sin(radians(a)))
            for a in np.linspace(a0_deg, a1_deg, n)]


def area(shape) -> float:
    return sum(f.area for f in shape.faces()) if shape is not None else 0.0


def _corner_angle(face, vertex) -> float | None:
    """Turning angle (degrees) between the two boundary edges meeting at a vertex."""
    p = np.array([vertex.X, vertex.Y])
    tangents = []
    for edge in face.edges():
        a, b = edge.position_at(0), edge.position_at(1)
        if np.hypot(a.X - p[0], a.Y - p[1]) < 1e-6:
            t = edge.tangent_at(0)
            tangents.append(np.array([t.X, t.Y]))
        elif np.hypot(b.X - p[0], b.Y - p[1]) < 1e-6:
            t = edge.tangent_at(1)
            tangents.append(np.array([t.X, t.Y]))
    if len(tangents) != 2:
        return None
    c = abs(float(np.dot(tangents[0], tangents[1])))
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))))


def soften(face, radius: float, *, keep=(), tol: float = 0.3, min_turn: float = 3.0,
           min_radius: float | None = None):
    """Round every sharp corner of a planar face by ``radius`` (halving it where
    the neighbouring edges are too short), except corners near ``keep`` points.

    Deliberately square corners (stops, mating faces) go in ``keep``. Corners
    that cannot take even a quarter of the radius are left as they are.
    """
    out = face
    done = []
    while True:
        target = None
        for v in out.vertices():
            q = (v.X, v.Y)
            if any(np.hypot(q[0] - k[0], q[1] - k[1]) < tol for k in list(keep) + done):
                continue
            ang = _corner_angle(out, v)
            if ang is not None and ang > min_turn:
                target = v
                break
        if target is None:
            return out
        done.append((target.X, target.Y))
        r = radius
        # Corners that cannot take ``min_radius`` stay sharp: a small round in
        # plan under a larger edge fillet makes a surface OCCT cannot mesh.
        floor_r = radius / 4 if min_radius is None else min_radius
        while r >= floor_r:
            try:
                out = fillet([target], r)
                break
            except Exception:  # noqa: BLE001  OCCT raises several types here
                r /= 2


def rounded_prism(face, z0, z1, *, bottom=0.0, top=0.0):
    """Prism of a face's outer boundary with filleted bottom/top edges.

    A piece whose fillet OCCT cannot build is left square (and reported)."""
    from build123d import Axis
    out = None
    for f in face.faces():
        solid = prism(Face(f.outer_wire()), z0, z1)
        for z, r in ((z0, bottom), (z1, top)):
            if r <= 0:
                continue
            try:
                solid = fillet(solid.edges().filter_by_position(Axis.Z, z - 0.01, z + 0.01), r)
            except ValueError:
                print(f'  note: {r} mm fillet skipped on a {f.area:.0f} mm² piece at z={z:.2f}')
        out = solid if out is None else out + solid
    return out


def trim_tiny(face, min_len: float = 0.05, r: float = 0.3):
    """Cut a small disc out of a part's face over every edge shorter than
    ``min_len`` (booleans of swept tools leave such micro-edges, which break
    OCCT fillets). It only removes material, so clearances can only grow."""
    for c in [e.center() for e in face.edges() if e.length < min_len]:
        face = face - circle(c.X, c.Y, r)
    return face


def grow_union(parts, amount: float):
    """Offset each simple part, then union: the offset of a union equals the
    union of the offsets, and offsetting simple faces is reliable where
    offsetting their (valid but intricate) union can silently fail."""
    out = None
    for part in parts:
        g = grow(part, amount) if amount else part
        out = g if out is None else out + g
    return out
