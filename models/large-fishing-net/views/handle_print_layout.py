"""The rigid handle pieces in their support-free print orientation."""

import sys
from pathlib import Path

from build123d import Align, Box, Pos

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from design import (BUILD_LIMIT, handle_end_extension, handle_extension,
                    handle_socket, print_oriented)


def render():
    pieces = []
    for index, (name, make) in enumerate((
            ("handle-socket", handle_socket),
            ("handle-extension", handle_extension),
            ("handle-end-extension", handle_end_extension))):
        offset = 275 * index
        plate = Pos(offset, 0, -0.5) * Box(
            BUILD_LIMIT, BUILD_LIMIT, 0.5,
            align=(Align.MIN, Align.MIN, Align.MIN))
        pieces.append(Component(f"plate-{index}", "build-plate", plate))
        pieces.append(Component(name, name,
                                Pos(offset, 0, 0)
                                * print_oriented(name, make())))
    return assembly_view(
        __file__, Assembly(tuple(pieces)), camera=(403, 127, 1200),
        look_at=(403, 127, 0),
        title="Each handle part prints separately at 45 degrees on a 255 mm plate",
        palette={"handle-socket": "#d59254",
                 "handle-extension": "#bd7840",
                 "handle-end-extension": "#a96735",
                 "build-plate": "#e2e7ed"},
        width=1900, height=850)


if __name__ == "__main__":
    render()
