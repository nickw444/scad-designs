"""Exploded view of the matching octagonal plug and inner-tube receiver."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from build123d import Align, Box, Compound, Pos, Rot
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from telescopic import SOCKET_PLUG_OFFSET, STAGE_COUNT, socket, tube


def _clip(shape, origin, size):
    cut = Pos(*origin) * Box(*size, align=(Align.MIN, Align.MIN, Align.MIN))
    return Compound(children=list(shape.intersect(cut)))


def render():
    receiver = _clip(tube(STAGE_COUNT - 1), (-30, -30, 180), (60, 60, 70))
    plug = _clip(socket(), (-30, -0.1, -0.1), (60, 50.1, 35))
    plug = Pos(34, 14 - SOCKET_PLUG_OFFSET, 260) * Rot(X=90) * plug
    detail = Assembly((
        Component("inner-tube", "inner-tube", receiver),
        Component("octagonal-plug", "octagonal-plug", plug),
    ))
    return assembly_view(
        __file__, detail, camera=(145, -150, 380),
        look_at=(15, 0, 250),
        title="Octagonal socket and matching inner-tube receiver",
        palette={"inner-tube": "#d7a66e", "octagonal-plug": "#d59254"},
        width=1400, height=1000)


if __name__ == "__main__":
    render()
