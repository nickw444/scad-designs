"""Top view of the actual analytic hex mesh solids used for STL export."""

import sys
from pathlib import Path

from build123d import Pos

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from hex_net import bottom, wall


def render():
    parts = Assembly((
        Component("wall", "net-hex-wall", wall()),
        Component("bottom", "net-hex-bottom", Pos(175, 0, 0) * bottom()),
    ))
    return assembly_view(
        __file__, parts, camera=(85, 0, 800), look_at=(85, 0, 0),
        title="Twelve identical tapered TPU panels and matching twelve-sided bottom",
        palette={"net-hex-wall": "#4fa5bc", "net-hex-bottom": "#68bfd0"},
        width=1800, height=1050)


if __name__ == "__main__":
    render()
