"""Twelve tapered TPU honeycomb panels and a matching twelve-sided bottom.

Hexagonal openings are clipped inside a continuous seam band. The clipped
cells remain closed, including where the honeycomb meets a straight seam.
"""

from math import cos, pi, sin, sqrt

from build123d import Align, Compound, Cylinder, Face, Pos, Rot, Wire, extrude
from pear_frame import perimeter


HEX_RADIUS = 12.5
STRAND = 1.2
THICKNESS = 1.2
EDGE_RIB = STRAND
BOTTOM_DIAMETER = 200.0
BOTTOM_SIDE = BOTTOM_DIAMETER / 2
PANEL_COUNT = 12
WALL_BOTTOM_Y = -115.0
WALL_TOP_Y = 115.0
WALL_BOTTOM_WIDTH = 2 * BOTTOM_SIDE * sin(pi / PANEL_COUNT)
FRAME_ATTACH_MARGIN = 35.0
WALL_TOP_WIDTH = (perimeter() - 2 * FRAME_ATTACH_MARGIN) / PANEL_COUNT
FRAME_EYES = 4
TOP_EYE_POSITIONS = tuple((i - (FRAME_EYES - 1) / 2) *
                          WALL_TOP_WIDTH / FRAME_EYES
                          for i in range(FRAME_EYES))
PAIR_GAP = 5.0
PAIR_SPACING = (WALL_BOTTOM_WIDTH + WALL_TOP_WIDTH) / 2 + PAIR_GAP
EYE_RADIUS = 3.8
EYE_BORE = 1.25
EYE_OFFSET = 0.8


def polygon_wire(points):
    return Wire.make_polygon([(float(x), float(y), 0) for x, y in points])


def wall_half_width(y):
    fraction = (y - WALL_BOTTOM_Y) / (WALL_TOP_Y - WALL_BOTTOM_Y)
    return (WALL_BOTTOM_WIDTH + fraction *
            (WALL_TOP_WIDTH - WALL_BOTTOM_WIDTH)) / 2


def wall_outline():
    return [(-WALL_BOTTOM_WIDTH / 2, WALL_BOTTOM_Y),
            (WALL_BOTTOM_WIDTH / 2, WALL_BOTTOM_Y),
            (WALL_TOP_WIDTH / 2, WALL_TOP_Y),
            (-WALL_TOP_WIDTH / 2, WALL_TOP_Y)]


def bottom_outline():
    return [(BOTTOM_SIDE * cos(i * 2 * pi / PANEL_COUNT),
             BOTTOM_SIDE * sin(i * 2 * pi / PANEL_COUNT))
            for i in range(PANEL_COUNT)]


def hole_centres():
    step_x = sqrt(3) * HEX_RADIUS
    step_y = 1.5 * HEX_RADIUS
    for row in range(-10, 11):
        y = row * step_y
        for column in range(-10, 11):
            x = (column + 0.5 * (row % 2)) * step_x
            yield x, y


def hex_hole(x, y):
    radius = HEX_RADIUS - STRAND / sqrt(3)
    return [(x + radius * cos(pi / 6 + k * pi / 3),
             y + radius * sin(pi / 6 + k * pi / 3))
            for k in range(6)]


def _clip_to_inset(polygon, outline, inset):
    """Clip a CCW polygon to every inward-shifted edge of a convex outline."""
    result = polygon
    for a, b in zip(outline, outline[1:] + outline[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        threshold = inset * sqrt(dx * dx + dy * dy)

        def distance(p):
            return dx * (p[1] - a[1]) - dy * (p[0] - a[0]) - threshold

        clipped = []
        for p, q in zip(result, result[1:] + result[:1]):
            dp, dq = distance(p), distance(q)
            if dp >= -1e-8:
                clipped.append(p)
            if (dp < -1e-8 and dq > 1e-8 or
                    dp > 1e-8 and dq < -1e-8):
                t = dp / (dp - dq)
                clipped.append((p[0] + t * (q[0] - p[0]),
                                p[1] + t * (q[1] - p[1])))
        result = clipped
        if len(result) < 3:
            return []
    return result


def _area(points):
    return abs(sum(a[0] * b[1] - b[0] * a[1]
                   for a, b in zip(points, points[1:] + points[:1]))) / 2


def mesh_paths(outline):
    """Return the closed exterior and every complete or clipped hole."""
    holes = []
    for x, y in hole_centres():
        clipped = _clip_to_inset(hex_hole(x, y), outline, EDGE_RIB)
        if len(clipped) >= 3 and _area(clipped) >= 12:
            holes.append(clipped)
    return outline, holes


def mesh_sheet(outline):
    boundary, holes = mesh_paths(outline)
    face = Face.make_surface(polygon_wire(boundary),
                             interior_wires=[polygon_wire(h) for h in holes])
    return extrude(face, amount=THICKNESS, dir=(0, 0, 1))


def wall_eye_positions():
    return tuple((x, WALL_TOP_Y + EYE_OFFSET) for x in TOP_EYE_POSITIONS)


def eye_positions():
    return wall_eye_positions(), ()


def add_eyes(sheet, points):
    align = (Align.CENTER, Align.CENTER, Align.MIN)
    pads = [Pos(x, y) * Cylinder(EYE_RADIUS, THICKNESS, align=align)
            for x, y in points]
    solid = sheet.fuse(*pads)
    bores = [Pos(x, y, -0.1) * Cylinder(
        EYE_BORE, THICKNESS + 0.2, align=align) for x, y in points]
    return solid.cut(*bores)


def wall():
    return add_eyes(mesh_sheet(wall_outline()), wall_eye_positions())


def bottom():
    return mesh_sheet(bottom_outline())


def wall_pair():
    """Two separate walls nested head-to-tail, centred on a 255 mm plate."""
    # Put the narrow lower-left corner beside the X1C's front-left purge
    # exclusion, keeping all printed material clear of that 18 x 28 mm zone.
    left = Pos(-PAIR_SPACING / 2, 0, 0) * Rot(Z=180) * wall()
    right = Pos(PAIR_SPACING / 2, 0, 0) * wall()
    pair = Rot(Z=90) * Compound(children=[left, right])
    box = pair.bounding_box()
    return Pos(127.5 - (box.min.X + box.max.X) / 2,
               127.5 - (box.min.Y + box.max.Y) / 2, 0) * pair
