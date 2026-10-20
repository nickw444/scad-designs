"""Angled view showing the flat quadrant joints and handle saddle."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from assembly import make_assembly
from cad_view_helpers import assembly_view
from pear_frame import SEGMENTS


def render():
    return assembly_view(
        __file__, make_assembly(), camera=(480, -420, 560),
        look_at=(0, -80, 0), title="Pear frame with parallel-stem socket and modular handle",
        palette={**{f"frame-pear-{i:02d}": "#25344a" for i in range(SEGMENTS)},
                 "handle-socket": "#d59254",
                 "handle-extension": "#bd7840",
                 "handle-end-extension": "#a96735"},
        width=1400, height=1100)


if __name__ == "__main__":
    render()
