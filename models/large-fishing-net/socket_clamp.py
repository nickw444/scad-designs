"""Shared flat-print frame clamp for both handle options.

The clamp's mouth points toward +Y.  Its local Y range is 0..49 mm and its
flat underside is Z=0; each handle adds its own shaft behind this solid.
"""

from math import sqrt

from build123d import Align, Cylinder, Face, Pos, Wire, loft
from fasteners import M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS


CLAMP_HEIGHT = 25.0
HEAD_HEIGHT = 22.0
HEAD_HALF_WIDTH = 20.5
CHANNEL_FLOOR_Z = 7.5
M3_HEAD_SEAT_Z = 4.0  # counterbore opens on the bed-facing underside


def base_section():
    """The 25 mm octagonal section used where a shaft enters the clamp."""
    radius = 12.5
    centre_z = 12.5
    flat_half = radius * (sqrt(2) - 1)
    return ((-flat_half, centre_z-radius),
            (flat_half, centre_z-radius),
            (radius, centre_z-flat_half),
            (radius, centre_z+flat_half),
            (flat_half, centre_z+radius),
            (-flat_half, centre_z+radius),
            (-radius, centre_z+flat_half),
            (-radius, centre_z-flat_half))


def _section(points, y):
    return Face(Wire.make_polygon([(x, y, z) for x, z in points]))


def _channel(x_centre):
    """A 14.4 mm rectangular passage with a flared mouth."""
    sections = []
    for y, half_width in ((14, 7.2), (37, 7.2),
                          (43, 7.6), (49, 8.2), (50, 8.2)):
        outline = ((x_centre-half_width, CHANNEL_FLOOR_Z),
                   (x_centre+half_width, CHANNEL_FLOOR_Z),
                   (x_centre+half_width, 18.5),
                   (x_centre-half_width, 18.5))
        sections.append(_section(outline, y))
    return loft(sections, ruled=True)


def frame_clamp(handle=None):
    """Tapered head and joint cuts, optionally joined to a handle first.

    A regular handle overlaps the back of the head.  Fusing it before the
    channel cuts keeps that overlapping shaft from filling the stem pockets.
    """
    sections = [_section(base_section(), 0)]
    for y, half_width in ((14, HEAD_HALF_WIDTH),
                          (43, HEAD_HALF_WIDTH), (49, HEAD_HALF_WIDTH)):
        outline = ((-half_width+5, 0), (half_width-5, 0),
                   (half_width, 5), (half_width, 18.5),
                   (half_width-(HEAD_HEIGHT-18.5), HEAD_HEIGHT),
                   (-half_width+(HEAD_HEIGHT-18.5), HEAD_HEIGHT),
                   (-half_width, 18.5), (-half_width, 5))
        sections.append(_section(outline, y))
    part = loft(sections, ruled=True)
    if handle is not None:
        part += handle
    for x in (-10, 10):
        part -= _channel(x)
        # Both bores start at the bed-facing side, where build-plate support
        # is available.  The bolt then passes up through the solid floor and
        # engages an insert installed from the underside of the rim stem.
        part -= Pos(x, 27, -0.1) * Cylinder(
            M3_CLEARANCE_RADIUS, CHANNEL_FLOOR_Z + 0.2,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        part -= Pos(x, 27, -0.1) * Cylinder(
            M3_COUNTERBORE_RADIUS, M3_HEAD_SEAT_Z + 0.1,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
    return part
