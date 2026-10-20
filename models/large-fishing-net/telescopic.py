"""Print-in-place telescopic handle with 60 mm friction tapers and shared socket."""

from __future__ import annotations
from math import cos, pi, sin
from build123d import (Align, Axis, Box, Compound, Cylinder, Face, Plane, Pos,
                       Wire, extrude, loft, revolve)
from socket_clamp import base_section, frame_clamp

HEIGHT = 250.0
WALL = 1.8
RADII = (19.90, 16.45, 13.00)
STAGE_COUNT = len(RADII)
PRINT_GAP = 0.55
LOWER_KEEPER_GAP = 0.55
TAPER_DROP = 0.46
TAPER_LENGTH = 60.0
TAPER_SLOPE = TAPER_DROP / TAPER_LENGTH
TAPER_START = 174.0
TAPER_END = TAPER_START + TAPER_LENGTH
CHILD_TAPER_START = 8.0
CHILD_TAPER_END = CHILD_TAPER_START + TAPER_LENGTH
TRAVEL = TAPER_START - CHILD_TAPER_START
COUPON_SOURCE_START = 104.0
COUPON_HEIGHT = HEIGHT - COUPON_SOURCE_START
SOCKET_PLUG_RADIUS = 11.05
SOCKET_RECEIVER_RADIUS = SOCKET_PLUG_RADIUS + 0.15
SOCKET_PLUG_OFFSET = 14 - SOCKET_PLUG_RADIUS * cos(pi / 8)


def _turned(profile):
    face = Face(Wire.make_polygon([(r, 0, z) for r, z in profile]))
    return revolve(face, axis=Axis.Z)


def taper_radii(index):
    """Matching outer taper radii for moving shell index."""
    parent_bore = RADII[index - 1] - WALL
    return parent_bore - PRINT_GAP, parent_bore - PRINT_GAP - TAPER_DROP


def tube(index: int):
    """One captive, coaxial shell in its common 250 mm print position."""
    radius = RADII[index]
    bore = radius - WALL
    if index < STAGE_COUNT - 1:
        next_radius = RADII[index + 1]
        root = bore - PRINT_GAP
        mouth = root - TAPER_SLOPE * (HEIGHT - TAPER_START)
        lower_aperture = next_radius + LOWER_KEEPER_GAP
        # Continue the same cone to the open mouth. The extra 16 mm beyond
        # nominal contact allows the shell to seat despite print variation.
        # The lower keeper lip and narrow mouth retain the root flare.
        inside = [(lower_aperture, 0), (lower_aperture, 4),
                  (bore, 5.25), (bore, TAPER_START - 1.2),
                  (root, TAPER_START), (mouth, HEIGHT)]
    else:
        inside = [(0, 0), (0, HEIGHT)]
    outside = [(radius, HEIGHT)]
    if index > 0:
        root, tip = taper_radii(index)
        # The lower flare rises 2 mm for 1.1 mm outward run (29 degrees).
        outside += [(radius, CHILD_TAPER_END + 1.2),
                    (tip, CHILD_TAPER_END),
                    (root, CHILD_TAPER_START),
                    (radius, CHILD_TAPER_START - 2),
                    (radius, 0)]
    else:
        outside += [(radius, 6), (radius + 1.5, 4.5),
                    (radius + 1.5, 0)]
    part = _turned(inside + outside)
    if index == STAGE_COUNT - 1:
        receiver_start = HEIGHT - 59
        part -= Pos(0, 0, -0.1) * Cylinder(
            bore, receiver_start - 0.8,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        transition = loft([
            Face(Wire.make_circle(bore, Plane(origin=(0, 0, receiver_start - 2)))),
            _xy_face(_regular_octagon(SOCKET_RECEIVER_RADIUS, 0), receiver_start),
        ], ruled=True)
        part -= transition
        part -= extrude(
            _xy_face(_regular_octagon(SOCKET_RECEIVER_RADIUS, 0), receiver_start - 0.1),
            amount=HEIGHT - receiver_start + 0.2)
    return part


def handle():
    return Compound(children=[tube(i) for i in range(STAGE_COUNT)])


def taper_coupon():
    """146 mm nested sample with the same print gap and full taper travel."""
    cutter = Box(80, 80, COUPON_HEIGHT,
                 align=(Align.CENTER, Align.CENTER, Align.MIN))
    parent = (Pos(0, 0, -COUPON_SOURCE_START) *
              tube(0).intersect(Pos(0, 0, COUPON_SOURCE_START) * cutter)[0])
    child = tube(1).intersect(cutter)[0]
    bore = RADII[0] - WALL
    aperture = RADII[1] + LOWER_KEEPER_GAP
    keeper = _turned([(aperture, 0), (aperture, 4),
                      (bore, 5.25), (bore, 0)])
    parent = parent + keeper
    return Compound(children=[parent, child])


def _xy_face(points, z):
    return Face(Wire.make_polygon([(x, y, z) for x, y in points]))


def _octagon(width, depth, corner):
    x, y = width / 2, depth / 2
    return [(-x + corner, -y), (x - corner, -y), (x, -y + corner),
            (x, y - corner), (x - corner, y), (-x + corner, y),
            (-x, y - corner), (-x, -y + corner)]


def _regular_octagon(radius, centre_y):
    return [(radius * cos(pi / 8 + i * pi / 4),
             centre_y + radius * sin(pi / 8 + i * pi / 4))
            for i in range(8)]


def _xz_face(points, y):
    return Face(Wire.make_polygon([(x, y, z) for x, z in points]))


def socket():
    """Shared frame clamp joined to a bed-parallel octagonal tube plug."""
    # Express the plug and neck in the same flat X/Z coordinates as the
    # common clamp.  The plug profile retains its fit in the innermost tube.
    plug_outline = [(x, 14-y) for x, y in
                    _regular_octagon(SOCKET_PLUG_RADIUS, SOCKET_PLUG_OFFSET)]
    neck_outline = [(x, 14-y-1.5) for x, y in _octagon(25, 25, 5)]
    plug = extrude(_xz_face(plug_outline, 0), amount=50, dir=(0, 1, 0))
    shoulder = loft([_xz_face(plug_outline, 50),
                     _xz_face(neck_outline, 60),
                     _xz_face(base_section(), 63)], ruled=True)
    # The 49 mm common clamp places its M3 centres at Y=90, matching the
    # existing frame stems.  They have 5 mm end clearance in the channels.
    return Pos(0, 63, 0) * frame_clamp(
        Pos(0, -63, 0) * (plug + shoulder))
