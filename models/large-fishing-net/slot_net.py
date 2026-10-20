"""Experimental expanding net printed as straight, staggered vertical slits."""

from math import cos, hypot, pi, sin, sqrt

from build123d import Face, Pos, Wire, extrude


STRAND = 1.0
THICKNESS = 1.0
TIGHT_SLIT = 0.6
RELAXED_SLIT = 1.0
PITCH_Y = 33.0
BRIDGE = 1.2
FULL_COLUMNS = 110
FULL_PERIODS = 7
# The rim is 300 mm clear plus 14 mm of frame width at its centreline.
TARGET_OPEN_PITCH = pi * 314.0 / FULL_COLUMNS
BUILD_LIMIT = 255.0


def pitch_x(slit_width):
    return STRAND + slit_width


def slot_profile(cx, start, end, width):
    """A narrow vertical slot with polygonal semicircular end caps."""
    r = width / 2
    left = [(cx + r * cos(a), start + r + r * sin(a))
            for a in (pi, 5*pi/4, 3*pi/2, 7*pi/4, 2*pi)]
    right = [(cx + r * cos(a), end - r + r * sin(a))
             for a in (0, pi/4, pi/2, 3*pi/4, pi)]
    return left + right


def outline(columns, periods, width):
    """Comb the upper and lower edges so no solid rail locks the expansion."""
    px = pitch_x(width)
    height = periods * PITCH_Y
    xmin, xmax = -px / 2, (columns - 0.5) * px
    points = [(xmin, 0)]
    r = width / 2
    for column in range(1, columns, 2):
        x = column * px
        end = PITCH_Y / 2 - BRIDGE / 2
        points.extend(((x-r, 0), (x-r, end-r)))
        points.extend((x + r*cos(a), end-r + r*sin(a))
                      for a in (3*pi/4, pi/2, pi/4, 0))
        points.append((x+r, 0))
    points.extend(((xmax, 0), (xmax, height)))
    for column in range(columns-1 if columns % 2 == 0 else columns-2,
                        0, -2):
        x = column * px
        start = height - PITCH_Y / 2 + BRIDGE / 2
        points.extend(((x+r, height), (x+r, start+r)))
        points.extend((x+r*cos(a), start+r + r*sin(a))
                      for a in (-pi/4, -pi/2, -3*pi/4, -pi))
        points.append((x-r, height))
    points.append((xmin, height))
    return points


def slot_intervals(column, periods):
    phase = PITCH_Y / 2 if column % 2 else 0
    for row in range(-1, periods+1):
        start = row * PITCH_Y + BRIDGE / 2 + phase
        end = start + PITCH_Y - BRIDGE
        if start > 0 and end < periods * PITCH_Y:
            yield start, end


def wire(points):
    return Wire.make_polygon([(float(x), float(y), 0) for x, y in points])


def slot_sheet(columns, periods, slit_width=TIGHT_SLIT):
    px = pitch_x(slit_width)
    holes = [wire(slot_profile(column * px, start, end, slit_width))
             for column in range(columns)
             for start, end in slot_intervals(column, periods)]
    face = Face.make_surface(wire(outline(columns, periods, slit_width)),
                             interior_wires=holes)
    return extrude(face, amount=THICKNESS, dir=(0, 0, 1))


def full_sheet():
    # Smaller face builders avoid OCC's costly all-holes-at-once operation.
    block_columns = 10
    blocks = [Pos(first * pitch_x(TIGHT_SLIT), 0, 0) *
              slot_sheet(min(block_columns, FULL_COLUMNS - first),
                         FULL_PERIODS)
              for first in range(0, FULL_COLUMNS, block_columns)]
    return blocks[0].fuse(*blocks[1:])


def ideal_open_period():
    """Estimated node spacing after expansion; material response is untested."""
    half = PITCH_Y / 2
    return sqrt(hypot(half, pitch_x(TIGHT_SLIT))**2 - TARGET_OPEN_PITCH**2)
