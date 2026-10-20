"""Placed frame parts in the repository's common build123d Assembly container."""

from __future__ import annotations

import sys
from pathlib import Path

from build123d import Pos
from design import handle_end_extension, handle_extension, handle_socket
from pear_frame import SEGMENTS, segment

TOOLS = Path(__file__).resolve().parents[2] / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
from cad_assembly import Assembly, Component


def make_assembly(explode: float = 0.0, extension_count: int = 1):
    parts = []
    for index in range(SEGMENTS):
        name = f"frame-pear-{index:02d}"
        parts.append(Component(name=name, part_name=name,
                               shape=Pos(0, explode * (index - (SEGMENTS - 1) / 2), 0)
                               * segment(index)))
    socket = Pos(0, -360 - explode, -8) * handle_socket()
    parts.append(Component(
        name="handle-socket", part_name="handle-socket", shape=socket))
    for index in range(extension_count):
        terminal = index == extension_count - 1
        part_name = "handle-end-extension" if terminal else "handle-extension"
        make = handle_end_extension if terminal else handle_extension
        section = (Pos(0, -725 - 255 * index - explode * (index + 2), -8)
                   * make())
        parts.append(Component(name=f"{part_name}-{index}",
                               part_name=part_name, shape=section))
    return Assembly(tuple(parts))
