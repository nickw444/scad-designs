"""Placed components of the gripper at any slider position.

The slider position ``s`` is the cam-pin X; the jaw angle follows from the cam
law. ``s=None`` is the locked (closed) pose. Hardware (M3 x 10 cap heads and
heat-set inserts) is modelled as plain cylinders for views and fit checks.
"""
from __future__ import annotations

import numpy as np
from build123d import Pos, Rot

import paths  # noqa: F401  (adds tools/ to sys.path)
from cad_assembly import Assembly, Component
from fasteners import (M3_BOLT_LENGTH, M3_HEAD_HEIGHT, M3_HEAD_RADIUS,
                       M3_INSERT_BODY_RADIUS, M3_INSERT_LENGTH, M3_THREAD_RADIUS)
from kinematics import hub_angle, physical_angle, stroke
from params import GripperParams
from parts import PARTS
from parts.frame import bolt_sites
from shapes import cylinder


def bolt(p: GripperParams, x: float, y: float):
    top = p.gap + p.lid
    head = cylinder(x, y, M3_HEAD_RADIUS, top - M3_HEAD_HEIGHT, top)
    seat = top - p.counterbore_depth
    shank = cylinder(x, y, M3_THREAD_RADIUS, seat - M3_BOLT_LENGTH, seat)
    return head + shank


def insert(p: GripperParams, x: float, y: float):
    hole = cylinder(x, y, 1.5, p.gap - M3_INSERT_LENGTH - 0.1, p.gap + 0.1)
    return cylinder(x, y, M3_INSERT_BODY_RADIUS, p.gap - M3_INSERT_LENGTH, p.gap) - hole


def hub_pose(p: GripperParams, s: float):
    return Rot(Z=float(np.degrees(hub_angle(s, p))))


def jaw_pose(p: GripperParams, s: float, sprung: float = 0.0):
    """Beak pose: resting (on the hub's catch or the throat stop), plus
    ``sprung`` degrees open against its TPU spring."""
    return Rot(Z=float(np.degrees(physical_angle(s, p))) + sprung)


def make_assembly(p: GripperParams | None = None, *, s: float | None = None,
                  explode: float = 0.0, hardware: bool = True, sprung: float = 0.0) -> Assembly:
    p = p or GripperParams()
    if s is None:
        s = stroke(p)[1]
    e = explode
    items = [
        Component('frame', 'frame', PARTS['frame'](p)),
        Component('thumb-slider', 'thumb-slider',
                  Pos(s, 0, 1.0 * e) * PARTS['thumb-slider'](p)),
        Component('upper-jaw', 'upper-jaw',
                  Pos(0, 0, 1.6 * e) * jaw_pose(p, s, sprung) * PARTS['upper-jaw'](p)),
        Component('jaw-hub', 'jaw-hub', Pos(0, 0, 2.4 * e) * hub_pose(p, s) * PARTS['jaw-hub'](p)),
        Component('jaw-spring', 'jaw-spring',
                  Pos(0, 0, 2.9 * e) * hub_pose(p, s) * PARTS['jaw-spring'](p)),
        Component('lid', 'lid', Pos(0, 0, 3.6 * e) * PARTS['lid'](p)),
    ]
    if hardware:
        for i, (x, y) in enumerate(bolt_sites(p)):
            items.append(Component(f'insert-{i}', 'insert', Pos(0, 0, 0.5 * e) * insert(p, x, y)))
            items.append(Component(f'bolt-{i}', 'bolt', Pos(0, 0, 4.0 * e) * bolt(p, x, y)))
    return Assembly(tuple(items))
