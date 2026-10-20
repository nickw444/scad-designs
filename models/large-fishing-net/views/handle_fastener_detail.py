"""Exploded view of the longer keyed joint and its side fastener."""

import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, Pos, Rot

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from design import handle_end_extension, handle_socket
from fasteners import (M3_BOLT_LENGTH, M3_HEAD_HEIGHT, M3_HEAD_RADIUS,
                       M3_INSERT_BODY_RADIUS)


def render():
    gap = 14
    socket = handle_socket() & (Pos(-50, -111, -1) * Box(
        100, 72, 40, align=(Align.MIN, Align.MIN, Align.MIN)))
    extension = Pos(0, -365-gap, 0) * handle_end_extension()
    extension &= Pos(-50, -170, -1) * Box(
        100, 100, 40, align=(Align.MIN, Align.MIN, Align.MIN))
    # Hardware is illustrative only; the printable output remains the three
    # handle STLs.  It is separated so both side bores remain visible.
    insert = (Pos(15, -84, 10.3) * Rot(Y=-90)
              * Cylinder(M3_INSERT_BODY_RADIUS, 5.7,
                         align=(Align.CENTER, Align.CENTER, Align.MIN)))
    screw = (Pos(22, -70, 10.3) * Rot(Y=-90)
             * Cylinder(1.45, M3_BOLT_LENGTH,
                        align=(Align.CENTER, Align.CENTER, Align.MIN)))
    screw += (Pos(22, -70, 10.3) * Rot(Y=90)
              * Cylinder(M3_HEAD_RADIUS, M3_HEAD_HEIGHT,
                         align=(Align.CENTER, Align.CENTER, Align.MIN)))
    detail = Assembly((
        Component("socket", "handle-socket", socket),
        Component("extension", "handle-end-extension", extension),
        Component("insert", "insert", insert),
        Component("screw", "screw", screw),
    ))
    return assembly_view(
        __file__, detail, camera=(180, -230, 145), look_at=(0, -105, 10),
        title="65 mm keyed insertion with side M3 insert and screw",
        palette={"handle-socket": "#d59254",
                 "handle-end-extension": "#a96735",
                 "insert": "#d5af45", "screw": "#8c99a7"},
        width=1400, height=1050)


if __name__ == "__main__":
    render()
