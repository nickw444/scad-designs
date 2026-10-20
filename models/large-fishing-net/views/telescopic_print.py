"""One-plate layout of the upright handle and flat socket."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from build123d import Pos
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from telescopic import handle, socket


def render():
    parts = Assembly((
        Component("nested-handle", "telescopic-handle", handle()),
        Component("upright-socket", "telescopic-socket",
                  Pos(78, 0, 0) * socket()),
    ))
    return assembly_view(
        __file__, parts, camera=(250, -300, 280),
        look_at=(40, 0, 120),
        title="One plate · upright nested handle and flat-printed socket",
        palette={"telescopic-handle": "#bd8656",
                 "telescopic-socket": "#d9a877"},
        width=1400, height=1300)


if __name__ == "__main__":
    render()
