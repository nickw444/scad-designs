"""Pear landing-net frame with hex and legacy compact slit TPU bag options."""

from __future__ import annotations

from math import atan2, cos, pi, sin, sqrt

import numpy as np
from build123d import Align, Box, Cylinder, Edge, Face, Pos, Rot, Wire, chamfer, extrude, loft
from hex_net import (bottom as hex_bottom, wall as hex_wall,
                     wall_pair as hex_wall_pair)
from bag_net import bag_bottom, bag_wall
from pear_frame import SEGMENTS as PEAR_SEGMENTS, segment as pear_segment
from socket_clamp import frame_clamp
from fasteners import (M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS,
                       M3_INSERT_PILOT_DEPTH, M3_INSERT_PILOT_RADIUS)


# Centreline of one quadrant, top midpoint to right midpoint. The inside
# diameter is 300 mm and each quadrant prints flat on the X1C plate.
MOUTH_CLEAR = 300.0
FRAME_WIDTH = 14.0
FRAME_HEIGHT = 10.0
FRAME_TOP_BEVEL = 1.2
CENTER = MOUTH_CLEAR / 2 + FRAME_WIDTH / 2
QUADRANT_PATH = tuple((CENTER * sin(i * pi / 48),
                       CENTER * cos(i * pi / 48)) for i in range(25))
LAP_LENGTH = 30.0
LAP_WIDTH = 9.0
LAP_FLOOR = 5.0
FIT = 0.10
HANDLE_KEY_LENGTH = 65.0
HANDLE_KEY_FIT = 0.15
HANDLE_FASTENER_OFFSET = 40.0
BUILD_LIMIT = 255.0  # usable square assumed by this project; check slicer exclusions


def _mitered_outline(path, width):
    """A constant-width 2D strip outline with exact miters at bends."""
    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    vectors = []
    normals = []
    for a, b in zip(path[:-1], path[1:]):
        delta = np.array(b, dtype=float) - np.array(a, dtype=float)
        unit = delta / np.linalg.norm(delta)
        vectors.append(unit)
        normals.append(np.array((-unit[1], unit[0])))

    def side(sign):
        points = [np.array(path[0]) + sign * normals[0] * width / 2]
        for i in range(1, len(path) - 1):
            vertex = np.array(path[i])
            a = vertex + sign * normals[i - 1] * width / 2
            b = vertex + sign * normals[i] * width / 2
            advance = cross(b - a, vectors[i]) / cross(vectors[i - 1], vectors[i])
            points.append(a + advance * vectors[i - 1])
        points.append(np.array(path[-1]) + sign * normals[-1] * width / 2)
        return points

    outline = side(-1) + list(reversed(side(1)))
    return [tuple(point) for point in outline]


def _mitered_strip(path, width):
    """Flat-bottomed rim with a 1.2 mm bevel on its two upper long edges."""
    profiles = []
    for z, span in ((0, width), (FRAME_HEIGHT - FRAME_TOP_BEVEL, width),
                    (FRAME_HEIGHT, width - 2 * FRAME_TOP_BEVEL)):
        wire = Wire.make_polygon([(x, y, z)
                                  for x, y in _mitered_outline(path, span)])
        profiles.append(Face(wire))
    return loft(profiles, ruled=True)


def _soften_plan_corners(part):
    """Ease the upright polygon corners without disturbing the rim's bevel."""
    upright = [edge for edge in part.edges()
               if edge.bounding_box().size.Z > FRAME_HEIGHT - FRAME_TOP_BEVEL - 0.01
               and edge.bounding_box().size.X < 1e-5
               and edge.bounding_box().size.Y < 1e-5]
    return chamfer(upright, length=1.0)


def _rim_lap_path(length, quarter_turns=0):
    """Follow the frame facets from the right seam for an exact lap length."""
    source = list(reversed(QUADRANT_PATH))
    path = [source[0]]
    travelled = 0.0
    for a, b in zip(source[:-1], source[1:]):
        segment = sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)
        if travelled + segment >= length:
            fraction = (length - travelled) / segment
            path.append((a[0] + fraction * (b[0] - a[0]),
                         a[1] + fraction * (b[1] - a[1])))
            break
        path.append(b)
        travelled += segment
    else:
        raise ValueError("lap exceeds the rim quadrant")
    for _ in range(quarter_turns):
        path = [(-y, x) for x, y in path]
    return path


def _rim_lap(length, quarter_turns, width, height, z):
    outline = _mitered_outline(_rim_lap_path(length, quarter_turns), width)
    section = Face(Wire.make_polygon([(x, y, 0) for x, y in outline]))
    return Pos(0, 0, z) * extrude(section, amount=height)


def quadrant():
    """Print two upper arcs; the male start fits the next part's female end."""
    path = QUADRANT_PATH
    part = _mitered_strip(path, FRAME_WIDTH)
    part = _soften_plan_corners(part)
    # Clip the faceted arc exactly at the two radial seam planes.
    part &= Box(200, 200, FRAME_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN))

    # Upper half-lap tongue projects beyond the top-side midpoint.
    part += _rim_lap(LAP_LENGTH, 1, LAP_WIDTH,
                     FRAME_HEIGHT - LAP_FLOOR - FIT, LAP_FLOOR + FIT)
    # Matching top-open pocket at the right-side midpoint.
    part -= _rim_lap(LAP_LENGTH + 0.2, 0, LAP_WIDTH + 2 * FIT,
                     FRAME_HEIGHT - LAP_FLOOR + 0.2, LAP_FLOOR)

    return part


def quadrant_placed(index: int):
    return Rot(Z=90 * index) * quadrant()


def lower_quadrant(side: int):
    """Lower rim arc turning into one of two parallel socket stems."""
    if side not in (-1, 1):
        raise ValueError("side must be -1 (left) or 1 (right)")
    end_angle = atan2(sqrt(CENTER**2 - 25**2), 25)
    arc = [(CENTER * cos(end_angle * i / 22),
            -CENTER * sin(end_angle * i / 22)) for i in range(23)]
    right_path = arc + [(20, -157), (14, -162), (10, -171), (10, -200)]
    path = [(side * x, y) for x, y in right_path]
    part = _mitered_strip(path, FRAME_WIDTH)
    part = _soften_plan_corners(part)
    part &= Pos(-200, -200, 0) * Box(
        400, 200, FRAME_HEIGHT, align=(Align.MIN, Align.MIN, Align.MIN))
    if side == 1:
        # Male lap at the right midpoint mates with the upper quadrant.
        part += _rim_lap(LAP_LENGTH, 0, LAP_WIDTH,
                         FRAME_HEIGHT - LAP_FLOOR - FIT, LAP_FLOOR + FIT)
    else:
        # Female lap at the left midpoint receives the upper tongue.
        part -= _rim_lap(LAP_LENGTH + 0.2, 2, LAP_WIDTH + 2 * FIT,
                         FRAME_HEIGHT - LAP_FLOOR + 0.2, LAP_FLOOR)
    # Inserts enter the underside so the common clamp's bolt bores can open
    # against the build plate.  A 1 mm roof remains above each 9 mm pilot.
    insert_pocket = (Pos(side * 10, -192, -0.1)
                     * Cylinder(M3_INSERT_PILOT_RADIUS,
                                M3_INSERT_PILOT_DEPTH + 0.1,
                                align=(Align.CENTER, Align.CENTER, Align.MIN)))
    part -= insert_pocket
    return part


def _axial_prism(profile, start, length):
    """Extrude an X/Z section along the handle's bed-parallel Y axis."""
    wire = Wire.make_polygon([(x, start, z) for x, z in profile])
    return extrude(Face(wire), amount=length, dir=(0, 1, 0))


def _octagon(radius, centre_z):
    """Regular octagon with a flat print-bed face and 45-degree corners."""
    flat_half = radius * (sqrt(2) - 1)
    return ((-flat_half, centre_z-radius), (flat_half, centre_z-radius),
            (radius, centre_z-flat_half), (radius, centre_z+flat_half),
            (flat_half, centre_z+radius), (-flat_half, centre_z+radius),
            (-radius, centre_z+flat_half), (-radius, centre_z-flat_half))


def _key_section(radius, bottom=0.0):
    """Bed-contacting key with a fully self-supporting 45-degree roof."""
    corner = 5.0
    return ((-radius+corner, bottom), (radius-corner, bottom),
            (radius, 5), (radius, 13), (0, 13+radius),
            (-radius, 13), (-radius, 5))


def _cross_bore(radius, x, y, z, depth, inward=False):
    """Side-access bore with a round seat and a self-supporting 45° roof."""
    shoulder = radius / sqrt(2)
    left = (x, y - shoulder, z + shoulder)
    bottom = (x, y, z - radius)
    right = (x, y + shoulder, z + shoulder)
    peak = (x, y, z + 2 * shoulder)
    outline = Wire([
        Edge.make_three_point_arc(left, bottom, right),
        Edge.make_line(right, peak),
        Edge.make_line(peak, left),
    ])
    return extrude(Face(outline), amount=depth,
                   dir=(-1, 0, 0) if inward else (1, 0, 0))


def _receiver_fastener_holes(y=HANDLE_FASTENER_OFFSET):
    # A button-head screw passes the shaft wall and reaches the insert in the key.
    return (_cross_bore(M3_CLEARANCE_RADIUS, 7.5, y, 10.3, 5.5)
            + _cross_bore(M3_COUNTERBORE_RADIUS, 9.5, y, 10.3, 3.5))


def _key_insert_pocket(y):
    # Sonos-sized Ø4.0 mm insert pilot and 9 mm depth.  The teardrop roof
    # supports this side-facing bore without filling the insert's round seat.
    return _cross_bore(M3_INSERT_PILOT_RADIUS, 7.6, y, 10.3,
                       M3_INSERT_PILOT_DEPTH, inward=True)


def handle_socket():
    """Flat-printed shaft with two parallel channels clamping the rim stems."""
    # The shaft meets the tapered neck at its 25 mm octagonal end face.
    # Extending it into the shorter head would leave a raised strip on top.
    tube = _axial_prism(_octagon(12.5, 12.5), -110, 251)
    # The head widens only as much as the two flared frame channels require.
    # The shared head uses the same channel, roof and cap-head seats as the
    # telescopic option.
    part = Pos(0, 141, 0) * frame_clamp(Pos(0, -141, 0) * tube)
    # The open underside prints without support; each flat channel roof bridges
    # 14.4 mm through most of the engagement length.
    part -= _axial_prism(_key_section(7.5 + HANDLE_KEY_FIT, -HANDLE_KEY_FIT),
                          -110.1, HANDLE_KEY_LENGTH + 0.2)
    part -= _receiver_fastener_holes(-110 + HANDLE_FASTENER_OFFSET)
    return part


def handle_extension(closed_end: bool = False):
    """Flat-printed 320 mm section with a 65 mm keyed insertion."""
    body_length = 320 - HANDLE_KEY_LENGTH
    body = _axial_prism(_octagon(12.5, 12.5), 0, body_length)
    peg = _axial_prism(_key_section(7.5), body_length, HANDLE_KEY_LENGTH)
    part = body + peg
    part -= _key_insert_pocket(body_length + HANDLE_FASTENER_OFFSET)
    if not closed_end:
        # Intermediate sections receive another section at their free end.
        part -= _axial_prism(_key_section(7.5 + HANDLE_KEY_FIT,
                                          -HANDLE_KEY_FIT),
                              -0.1, HANDLE_KEY_LENGTH + 0.2)
        part -= _receiver_fastener_holes()
    return part


def handle_end_extension():
    """Terminal handle section with a solid, closed free end."""
    return handle_extension(closed_end=True)


def print_oriented(name, part):
    """Place a long handle part diagonally and centrally on a 255 mm bed."""
    if name.startswith("frame-pear-"):
        index = int(name.rsplit("-", 1)[1])
        # Plate angles keep four long arcs inside the X1C footprint and
        # clear of its front-left exclusion area.
        turned = Rot(Z=(261.5, 359, 259.5, 6.5)[index]) * part
        box = turned.bounding_box()
        return Pos((BUILD_LIMIT-box.size.X)/2-box.min.X,
                   (BUILD_LIMIT-box.size.Y)/2-box.min.Y, 0)*turned
    if name == "net-hex-wall":
        # Keep the 241 mm direction across the bed, clear of the front purge
        # path. The short direction then has over 44 mm margin at each end.
        turned = Rot(Z=90) * part
        box = turned.bounding_box()
        return (Pos((BUILD_LIMIT - box.size.X) / 2 - box.min.X,
                    (BUILD_LIMIT - box.size.Y) / 2 - box.min.Y, 0) * turned)
    if name == "net-hex-wall-pair":
        return part
    if name not in ("handle-socket", "handle-extension",
                    "handle-end-extension"):
        return part
    turned = Rot(Z=45) * part
    box = turned.bounding_box()
    return (Pos((BUILD_LIMIT - box.size.X) / 2 - box.min.X,
                (BUILD_LIMIT - box.size.Y) / 2 - box.min.Y, 0) * turned)


def all_part_names():
    return [*(f"frame-pear-{i:02d}" for i in range(PEAR_SEGMENTS)),
            "handle-socket", "handle-extension",
            "handle-end-extension", "telescopic-handle", "telescopic-socket",
            "telescopic-taper-coupon",
            "net-hex-wall", "net-hex-wall-pair", "net-hex-bottom", "slot-bag-wall",
            "slot-bag-bottom"]


def make_part(name: str):
    if name.startswith("frame-pear-"):
        index = int(name.rsplit("-", 1)[1])
        return pear_segment(index)
    if name == "frame-quadrant":
        return quadrant()
    if name == "frame-lower-left":
        return lower_quadrant(-1)
    if name == "frame-lower-right":
        return lower_quadrant(1)
    if name == "handle-socket":
        return handle_socket()
    if name == "handle-extension":
        return handle_extension()
    if name == "handle-end-extension":
        return handle_end_extension()
    if name == "telescopic-handle":
        from telescopic import handle
        return handle()
    if name == "telescopic-socket":
        from telescopic import socket
        return socket()
    if name == "telescopic-taper-coupon":
        from telescopic import taper_coupon
        return taper_coupon()
    if name == "net-hex-wall":
        return hex_wall()
    if name == "net-hex-wall-pair":
        return hex_wall_pair()
    if name == "net-hex-bottom":
        return hex_bottom()
    if name == "slot-bag-wall":
        return bag_wall()
    if name == "slot-bag-bottom":
        return bag_bottom()
    raise KeyError(name)
