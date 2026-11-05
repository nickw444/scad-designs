"""Installed placement of the vent parts, hardware and a door dummy.

Parts are built in assembly coordinates (see ``params.py``), so installing
them is the identity; ``explode`` separates them along Z for views only.
"""
from __future__ import annotations

from build123d import Pos

import paths  # noqa: F401
from cad_assembly import Assembly, Component
from cad_geometry import cylinder, rounded_prism
from fasteners import (M3_HEAD_HEIGHT, M3_HEAD_RADIUS, M3_INSERT_LENGTH,
                       M3_INSERT_PILOT_RADIUS, M3_THREAD_RADIUS)
from params import VentParams
from parts import LOUVRE, part_builders

DOOR_MARGIN = 70.0


def door_dummy(p: VentParams, margin: float = DOOR_MARGIN):
    fw, fh = p.flange
    slab = rounded_prism(fw + 2 * margin, fh + 2 * margin, 0.5, 0, p.door_thickness)
    return slab - rounded_prism(p.cutout_width, p.cutout_height,
                                p.cutout_corner_radius, -1, p.door_thickness + 1)


def bolt(p: VentParams, x: float, y: float):
    """M3 cap bolt seated on the trim (or in its counterbore), pointing toward the room."""
    head_bottom = p.trim_face_z - p.bolt_counterbore_depth
    head_top = head_bottom + M3_HEAD_HEIGHT
    return (cylinder(x, y, M3_HEAD_RADIUS, head_bottom, head_top) +
            cylinder(x, y, M3_THREAD_RADIUS,
                     head_bottom - p.bolt_length, head_bottom + 0.01))


def insert(p: VentParams, x: float, y: float):
    """Heat-set insert, drawn at pilot diameter, flush with the boss top."""
    return (cylinder(x, y, M3_INSERT_PILOT_RADIUS, p.boss_top_z - M3_INSERT_LENGTH,
                     p.boss_top_z) -
            cylinder(x, y, M3_THREAD_RADIUS, p.boss_top_z - M3_INSERT_LENGTH - 1,
                     p.boss_top_z + 1))


def make_assembly(p: VentParams | None = None, *, explode: float = 0.0,
                  door: bool = False, hardware: bool = True,
                  door_margin: float = DOOR_MARGIN) -> Assembly:
    p = p or VentParams()
    items = []
    for name, (family, make) in part_builders(p).items():
        dz = -explode if family == LOUVRE else explode
        items.append(Component(name, family, Pos(0, 0, dz) * make()))
    if hardware:
        for i, (x, y) in enumerate(p.bolt_positions):
            items.append(Component(f'bolt-{i}', 'bolt',
                                   Pos(0, 0, 2 * explode) * bolt(p, x, y)))
            if p.fixing == 'insert':
                items.append(Component(f'insert-{i}', 'insert',
                                       Pos(0, 0, -explode + 0.4 * explode) * insert(p, x, y)))
    if door:
        items.append(Component('door', 'door', door_dummy(p, door_margin)))
    return Assembly(tuple(items))
