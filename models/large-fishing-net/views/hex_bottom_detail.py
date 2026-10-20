"""Large top view of the actual bottom STL geometry and seam band."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from hex_net import bottom


def render():
    return assembly_view(
        __file__, Assembly((Component("bottom", "net-hex-bottom", bottom()),)),
        camera=(0, 0, 500), look_at=(0, 0, 0),
        title="Twelve-sided bottom mesh with continuous 1.2 mm seam edge",
        palette={"net-hex-bottom": "#56adc4"}, width=1400, height=1400)


if __name__ == "__main__":
    render()
