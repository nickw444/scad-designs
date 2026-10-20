"""Check straight-slot sheets and the kinematic expansion estimate."""

from math import hypot, pi
from bag_net import (BOTTOM_COLUMNS, PLATE_GAP,
                     bottom_anchor_points, wall_anchor_points)
from slot_net import (BUILD_LIMIT, BRIDGE, FULL_COLUMNS, FULL_PERIODS,
                      PITCH_Y, RELAXED_SLIT,
                      STRAND, TARGET_OPEN_PITCH, THICKNESS, TIGHT_SLIT,
                      ideal_open_period, slot_intervals)


def check(parts):
    for name in ("slot-bag-wall", "slot-bag-bottom"):
        part = parts[name]
        assert part.is_valid and len(part.solids()) == 1, name
        size = part.bounding_box().size
        assert max(size.X, size.Y, size.Z) < BUILD_LIMIT, name
        assert abs(size.Z - THICKNESS) < 0.01, name
    wall_size = parts["slot-bag-wall"].bounding_box().size
    assert abs(wall_size.X - FULL_COLUMNS * (STRAND + TIGHT_SLIT)) < 0.3
    assert abs(wall_size.Y - FULL_PERIODS * PITCH_Y) < 0.01
    assert wall_size.X < 180 and wall_size.Y < 235
    bottom_size = parts["slot-bag-bottom"].bounding_box().size
    assert wall_size.X + PLATE_GAP + bottom_size.X < 255
    assert max(wall_size.Y, bottom_size.Y) < 235
    assert abs(bottom_size.X - BOTTOM_COLUMNS * (STRAND + RELAXED_SLIT)) < 0.5
    assert len(wall_anchor_points()) == 80
    assert len(bottom_anchor_points()) == 42
    assert TIGHT_SLIT < RELAXED_SLIT and BRIDGE > STRAND
    assert sum(len(list(slot_intervals(c, FULL_PERIODS)))
               for c in range(FULL_COLUMNS)) == 715
    # This is a geometric possibility, not a prediction of TPU stiffness.
    opened_y = ideal_open_period()
    assert abs(hypot(TARGET_OPEN_PITCH, opened_y) -
               hypot(STRAND + TIGHT_SLIT, PITCH_Y / 2)) < 1e-9
    assert abs(FULL_COLUMNS * TARGET_OPEN_PITCH - 314 * pi) < 1e-8
    assert 190 < 2 * FULL_PERIODS * opened_y < 205
    print("Validated slit bag geometry, one-plate layout, and rim expansion estimate.")
