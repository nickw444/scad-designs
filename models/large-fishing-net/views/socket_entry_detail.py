"""Look into the two parallel frame sockets from the rim side."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from design import handle_socket


def render():
    return assembly_view(
        __file__, Assembly((Component("socket", "handle-socket",
                                       handle_socket()),)),
        camera=(105, 340, 145), look_at=(0, 160, 20),
        title="Two separate rectangular frame channels with bridged roofs",
        palette={"handle-socket": "#d59254"},
        width=1200, height=950)


if __name__ == "__main__":
    render()
