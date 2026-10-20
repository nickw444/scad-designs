"""Front view of the nominal frame assembly."""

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
        __file__, make_assembly(), camera=(0, -90, 800),
        look_at=(0, -80, 0), title="Segmented pear-shaped landing-net frame",
        palette={**{f"frame-pear-{i:02d}": "#25344a" for i in range(SEGMENTS)},
                 "handle-socket": "#d59254",
                 "handle-extension": "#bd7840",
                 "handle-end-extension": "#a96735"},
        width=1400, height=1400)


if __name__ == "__main__":
    render()
