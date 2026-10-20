"""Close view of the flat-print socket, plug, bridges and screw holes."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from telescopic import socket


def render():
    return assembly_view(
        __file__, Assembly((Component("telescopic-socket",
                                      "telescopic-socket", socket()),)),
        camera=(155, 235, 155), look_at=(0, 60, 13),
        title="Flat socket · octagonal plug, bridged channels, underside M3 holes",
        palette={"telescopic-socket": "#d59254"},
        width=1400, height=1000)


if __name__ == "__main__":
    render()
