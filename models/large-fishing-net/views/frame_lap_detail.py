"""Exploded close view of a pear-rim curved in-plane insertion joint."""

import sys
from pathlib import Path

from build123d import Align, Box, Pos

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from pear_frame import LAP_FIT, LAP_LENGTH, point_at, segment, segment_breaks


def render():
    x, y = point_at(segment_breaks()[1])
    window = Pos(x - 55, y - 55, -1) * Box(
        110, 110, 12, align=(Align.MIN, Align.MIN, Align.MIN))
    male = segment(0) & window
    female = Pos(0, 15, 0) * (segment(1) & window)
    detail = Assembly((Component("male", "male", male),
                       Component("female", "female", female)))
    return assembly_view(
        __file__, detail, camera=(x + 130, y + 140, 130),
        look_at=(x, y + 7, 5),
        title=f"{LAP_LENGTH:.0f} mm pear-rim insertion · {LAP_FIT:.2f} mm side fit",
        palette={"male": "#25344a", "female": "#7289a4"},
        width=1300, height=950)


if __name__ == "__main__":
    render()
