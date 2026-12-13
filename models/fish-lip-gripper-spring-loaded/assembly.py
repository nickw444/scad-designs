"""Placed components at any lever angle (0 closed, + open).

Hardware (M3 x 10 cap heads and heat-set inserts) is modelled as plain
cylinders for views and fit checks. The band is shown stretched over its posts.
"""
from __future__ import annotations

from build123d import Pos, Rot

import paths  # noqa: F401  (adds tools/ to sys.path)
from cad_assembly import Assembly, Component
from fasteners import (M3_BOLT_LENGTH, M3_HEAD_HEIGHT, M3_HEAD_RADIUS,
                       M3_INSERT_BODY_RADIUS, M3_INSERT_LENGTH, M3_THREAD_RADIUS)
from params import GripperParams
from parts import PARTS
from parts.band import band_stretched
from parts.frame import bolt_sites
from shapes import cylinder


def bolt(p: GripperParams, x: float, y: float):
    top = p.top
    head = cylinder(x, y, M3_HEAD_RADIUS, top - M3_HEAD_HEIGHT, top)
    seat = top - p.counterbore_depth
    shank = cylinder(x, y, M3_THREAD_RADIUS, seat - M3_BOLT_LENGTH, seat)
    return head + shank


def insert(p: GripperParams, x: float, y: float):
    hole = cylinder(x, y, 1.5, p.gap - M3_INSERT_LENGTH - 0.1, p.gap + 0.1)
    return cylinder(x, y, M3_INSERT_BODY_RADIUS, p.gap - M3_INSERT_LENGTH, p.gap) - hole


def make_assembly(p: GripperParams | None = None, *, deg: float = 0.0,
                  explode: float = 0.0, hardware: bool = True) -> Assembly:
    p = p or GripperParams()
    e = explode
    items = [
        Component('frame', 'frame', PARTS['frame'](p)),
        Component('lever', 'lever', Pos(0, 0, 1.2 * e) * Rot(Z=deg) * PARTS['lever'](p)),
        Component('band', 'band', Pos(0, 0, 2.2 * e) * band_stretched(p, round(float(deg), 3))),
        Component('cover', 'cover', Pos(0, 0, 3.2 * e) * PARTS['cover'](p)),
    ]
    if hardware:
        for i, (x, y) in enumerate(bolt_sites(p)):
            items.append(Component(f'insert-{i}', 'insert', Pos(0, 0, 0.5 * e) * insert(p, x, y)))
            items.append(Component(f'bolt-{i}', 'bolt', Pos(0, 0, 4.0 * e) * bolt(p, x, y)))
    return Assembly(tuple(items))
