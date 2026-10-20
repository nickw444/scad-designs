"""Extended alternative handle on the pear-shaped segmented net rim."""

from __future__ import annotations

import sys
from pathlib import Path

from build123d import Pos, Rot

from pear_frame import SEGMENTS, segment
from telescopic import (HEIGHT, SOCKET_PLUG_OFFSET, STAGE_COUNT,
                        TRAVEL, socket, tube)

TOOLS = Path(__file__).resolve().parents[2] / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
from cad_assembly import Assembly, Component


# The socket is already flat with its long axis along Y.  Its fork centres
# on the existing frame at Z=5, while the bed-contacting octagonal plug sits
# slightly below the fork's centre plane so it too prints flat.
SOCKET_Y = -282.0
INNER_ORIGIN_Y = SOCKET_Y + 50 - HEIGHT
PRINT_TO_ASSEMBLY = Rot(X=-90)
TUBE_AXIS_Z = 6 - SOCKET_PLUG_OFFSET


def make_assembly(include_frame=True):
    pieces = []
    if include_frame:
        for index in range(SEGMENTS):
            name = f"frame-pear-{index:02d}"
            pieces.append(Component(name, name, segment(index)))
    pieces.append(Component(
        "telescopic-socket", "telescopic-socket",
        Pos(0, SOCKET_Y, -8) * socket()))
    for index in range(STAGE_COUNT):
        y = INNER_ORIGIN_Y - (STAGE_COUNT - 1 - index) * TRAVEL
        pieces.append(Component(
            f"telescopic-stage-{index}", f"telescopic-stage-{index}",
            Pos(0, y, TUBE_AXIS_Z) * PRINT_TO_ASSEMBLY * tube(index)))
    return Assembly(tuple(pieces))
