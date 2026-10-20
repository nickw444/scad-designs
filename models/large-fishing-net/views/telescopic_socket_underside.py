"""Inspect the shared frame clamp's bed-facing screw entrances."""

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
        camera=(145, 190, -115), look_at=(0, 78, 9),
        title="Telescopic socket underside · M3 entrances on the print face",
        palette={"telescopic-socket": "#d59254"},
        width=1400, height=1000)


if __name__ == "__main__":
    render()
