"""Sectioned 60 mm friction taper at its nominal extended position."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from build123d import Align, Box, Compound, Pos
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from telescopic import TRAVEL, tube


def _cut(shape):
    window = Pos(-50, 0, 170) * Box(
        100, 50, 90, align=(Align.MIN, Align.MIN, Align.MIN))
    return Compound(children=list(shape.intersect(window)))


def render():
    pair = Assembly((
        Component("outer-taper", "outer-taper", _cut(tube(0))),
        Component("inner-taper", "inner-taper",
                  _cut(Pos(0, 0, TRAVEL) * tube(1))),
    ))
    return assembly_view(
        __file__, pair, camera=(115, -145, 115),
        look_at=(0, 0, 211),
        title="60 mm taper contact at nominal full extension",
        palette={"outer-taper": "#ad7041", "inner-taper": "#d7a66e"},
        width=1400, height=1000)


if __name__ == "__main__":
    render()
