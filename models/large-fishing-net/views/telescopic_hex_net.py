"""Full hex bag with the alternative handle shown at full extension."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from hex_net import PANEL_COUNT
from pear_frame import SEGMENTS
from telescopic_assembly import make_assembly
from views.assembled_hex_net import lacing, mesh_bottom, wall_panel


def render():
    frame = make_assembly()
    walls = tuple(Component(f"hex-wall-{i+1}", "net-hex-wall", wall_panel(i))
                  for i in range(PANEL_COUNT))
    bottom = Component("hex-bottom", "net-hex-bottom", mesh_bottom())
    ties = Component("hex-lacing", "lacing", lacing())
    assembly = Assembly(frame.components + walls + (bottom, ties))
    return assembly_view(
        __file__, assembly, camera=(690, -700, 760),
        look_at=(0, -430, -50),
        title="Complete hex landing net · telescopic handle extended",
        palette={**{f"frame-pear-{i:02d}": "#25344a" for i in range(SEGMENTS)},
                 "telescopic-socket": "#d59254",
                 "telescopic-stage-0": "#ad7041",
                 "telescopic-stage-1": "#c78953",
                 "telescopic-stage-2": "#d7a66e",
                 "net-hex-wall": "#4fa5bc",
                 "net-hex-bottom": "#68bfd0",
                 "lacing": "#f2a65e"},
        width=1800, height=1100)


if __name__ == "__main__":
    render()
