"""Render the two lace-ready slit parts and their installed preview."""

import sys
from pathlib import Path

from build123d import Pos

PROJECT = Path(__file__).resolve().parent
TOOLS = PROJECT.parents[1] / "tools"
for path in (PROJECT, TOOLS):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from bag_net import bag_bottom, bag_wall


def main():
    print_layout = Assembly((
        Component("slit-wall", "slit-wall", bag_wall()),
        Component("slit-bottom", "slit-bottom", Pos(181, 0, 0) * bag_bottom()),
    ))
    assembly_view(PROJECT / "views" / "bag_print_layout.py", print_layout,
                  camera=(0, 0, 700), look_at=(0, 0, 0),
                  title="One-plate candidate: lace-ready wall and gathered bottom",
                  palette={"slit-wall": "#4fa5bc",
                           "slit-bottom": "#68bfd0"},
                  width=1700, height=1300)

    from slit_assembly_preview import render as render_installed
    render_installed()


if __name__ == "__main__":
    main()
