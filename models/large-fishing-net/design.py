"""Pear landing-net frame, fixed handle, and hex TPU bag."""

from __future__ import annotations

from math import sqrt

from build123d import Edge, Face, Pos, Rot, Wire, extrude
from hex_net import (bottom as hex_bottom, wall as hex_wall,
                     wall_pair as hex_wall_pair)
from pear_frame import SEGMENTS as PEAR_SEGMENTS, segment as pear_segment
from socket_clamp import frame_clamp
from fasteners import (M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS,
                       M3_INSERT_PILOT_DEPTH, M3_INSERT_PILOT_RADIUS)


HANDLE_KEY_LENGTH = 65.0
HANDLE_KEY_FIT = 0.15
HANDLE_FASTENER_OFFSET = 40.0
BUILD_LIMIT = 255.0  # check slicer exclusions before printing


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
    # The head uses bridged channels and underside cap-head seats.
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
            "handle-end-extension", "net-hex-wall", "net-hex-wall-pair",
            "net-hex-bottom"]


def make_part(name: str):
    if name.startswith("frame-pear-"):
        index = int(name.rsplit("-", 1)[1])
        return pear_segment(index)
    if name == "handle-socket":
        return handle_socket()
    if name == "handle-extension":
        return handle_extension()
    if name == "handle-end-extension":
        return handle_end_extension()
    if name == "net-hex-wall":
        return hex_wall()
    if name == "net-hex-wall-pair":
        return hex_wall_pair()
    if name == "net-hex-bottom":
        return hex_bottom()
    raise KeyError(name)
