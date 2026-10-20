"""Close view of the two parallel rim stems and keyed extension."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from build123d import Align, Cylinder, Pos

from assembly import make_assembly
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from fasteners import M3_HEAD_RADIUS, M3_HEAD_HEIGHT, M3_BOLT_LENGTH
from pear_frame import SEGMENTS


def render():
    full = make_assembly()
    pieces = [part for part in full.components
              if part.name in ("frame-pear-00", f"frame-pear-{SEGMENTS-1:02d}",
                               "handle-socket", "handle-end-extension-0")]
    for index, x in enumerate((-10, 10)):
        screw = (Pos(x, -192, -4) * Cylinder(
            1.45, M3_BOLT_LENGTH,
            align=(Align.CENTER, Align.CENTER, Align.MIN)))
        screw += (Pos(x, -192, -4 - M3_HEAD_HEIGHT) * Cylinder(
            M3_HEAD_RADIUS, M3_HEAD_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN)))
        pieces.append(Component(f"rim-bolt-{index}", "rim-bolt", screw))
    detail = Assembly(tuple(pieces))
    return assembly_view(
        __file__, detail, camera=(210, -440, 235),
        look_at=(0, -230, 0),
        title="Deeper rim stems secured by glue and two M3 bolts",
        palette={"frame-pear-00": "#25344a",
                 f"frame-pear-{SEGMENTS-1:02d}": "#25344a",
                 "handle-socket": "#d59254",
                 "handle-extension": "#bd7840",
                 "handle-end-extension": "#a96735",
                 "rim-bolt": "#8c99a7"},
        width=1400, height=1100)


if __name__ == "__main__":
    render()
