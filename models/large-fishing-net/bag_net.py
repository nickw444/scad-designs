"""Lace-ready slit wall and compact bottom for the existing 300 mm rim."""

from build123d import Align, Cylinder, Pos

from slot_net import (FULL_COLUMNS, FULL_PERIODS, PITCH_Y, THICKNESS,
                      RELAXED_SLIT, TIGHT_SLIT, full_sheet, pitch_x,
                      slot_sheet)


BOTTOM_COLUMNS = 32
BOTTOM_PERIODS = 7
ANCHOR_RADIUS = 2.4
LACE_RADIUS = 1.2  # 2.4 mm opening for 1.75 mm TPU filament
EDGE_INSET = 3.0
PLATE_GAP = 5.0


def wall_anchor_points():
    """Rim, bottom and vertical-seam lacing points, all inside the print."""
    width = FULL_COLUMNS * pitch_x(TIGHT_SLIT)
    height = FULL_PERIODS * PITCH_Y
    top = [(column * pitch_x(TIGHT_SLIT), EDGE_INSET)
           for column in range(2, FULL_COLUMNS, 4)]
    bottom = [(column * pitch_x(TIGHT_SLIT), height - EDGE_INSET)
              for column in range(2, FULL_COLUMNS, 4)]
    seam = [(x, row * PITCH_Y / 2)
            for x in (EDGE_INSET, width - EDGE_INSET)
            for row in range(1, 2 * FULL_PERIODS)]
    return tuple(top + bottom + seam)


def bottom_anchor_points():
    """Every outer edge receives closely spaced lacing points."""
    width = BOTTOM_COLUMNS * pitch_x(RELAXED_SLIT)
    height = BOTTOM_PERIODS * PITCH_Y
    ends = [(column * pitch_x(RELAXED_SLIT), y)
            for y in (EDGE_INSET, height - EDGE_INSET)
            for column in range(2, BOTTOM_COLUMNS, 4)]
    sides = [(x, row * PITCH_Y / 2)
             for x in (EDGE_INSET, width - EDGE_INSET)
             for row in range(1, 2 * BOTTOM_PERIODS)]
    return tuple(ends + sides)


def reinforced(sheet, points):
    """Local pads turn the edge ribs into through-hole lacing anchors."""
    align = (Align.CENTER, Align.CENTER, Align.MIN)
    pads = [Pos(x, y) * Cylinder(ANCHOR_RADIUS, THICKNESS, align=align)
            for x, y in points]
    bores = [Pos(x, y, -0.1) * Cylinder(LACE_RADIUS, THICKNESS + 0.2,
                                      align=align)
             for x, y in points]
    return sheet.fuse(*pads).cut(*bores)


def bag_wall():
    return reinforced(full_sheet(), wall_anchor_points())


def bag_bottom():
    return reinforced(slot_sheet(BOTTOM_COLUMNS, BOTTOM_PERIODS,
                                 RELAXED_SLIT),
                      bottom_anchor_points())
