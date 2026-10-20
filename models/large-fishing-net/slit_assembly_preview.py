"""Idealized expanded placement of the printed slit parts on the rigid rim.

The meshes visualize assembly topology and target depth, not a TPU simulation.
"""

import sys
from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np
import trimesh

PROJECT = Path(__file__).resolve().parent
for path in (PROJECT, PROJECT / 'views', PROJECT.parents[1] / 'tools'):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from assembly import make_assembly
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from preview_mesh import PreviewMesh, tube
from bag_net import BOTTOM_COLUMNS, wall_anchor_points
from slot_net import FULL_COLUMNS, FULL_PERIODS

RIM_RADIUS = 157.0
BOTTOM_RADIUS = 100.0
WALL_DEPTH = 199.0
BOTTOM_SAG = 55.0
TOP_Z = -10.0


def lattice_edges(columns, rows):
    """Diamond-edge graph with staggered nodes; wrap the wall separately."""
    for row in range(rows + 1):
        for column in range(columns):
            if (row + column) % 2:
                continue
            for next_row in (row - 1, row + 1):
                if 0 <= next_row <= rows:
                    yield (column, row), (column + 1, next_row)


def wall_point(column, row):
    fraction = row / (2 * FULL_PERIODS)
    radius = RIM_RADIUS + (BOTTOM_RADIUS - RIM_RADIUS) * fraction
    angle = 2 * pi * (column % FULL_COLUMNS) / FULL_COLUMNS
    return np.array((radius * cos(angle), radius * sin(angle),
                     TOP_Z - WALL_DEPTH * fraction), dtype=float)


def bottom_point(column, row):
    u = 2 * column / BOTTOM_COLUMNS - 1
    v = 2 * row / (2 * FULL_PERIODS) - 1
    x = BOTTOM_RADIUS * u * sqrt(max(0.0, 1 - v * v / 2))
    y = BOTTOM_RADIUS * v * sqrt(max(0.0, 1 - u * u / 2))
    rho2 = min(1.0, (x*x + y*y) / BOTTOM_RADIUS**2)
    z = TOP_Z - WALL_DEPTH - BOTTOM_SAG * (1 - rho2)
    return np.array((x, y, z), dtype=float)


def mesh_component(columns, point, name):
    pieces = [tube(np.asarray((point(*a), point(*b))),
                   radius=0.55, sides=5)
              for a, b in lattice_edges(columns, 2 * FULL_PERIODS)]
    return Component(name, name, PreviewMesh(trimesh.util.concatenate(pieces)))


def assembly_lacing():
    pieces = []
    for x, y in wall_anchor_points()[:27]:
        column = round(x / 1.6)
        angle = 2 * pi * column / FULL_COLUMNS
        radial = np.array((cos(angle), sin(angle), 0.0))
        path = np.asarray([radial * r + np.array((0, 0, z))
                           for r, z in ((157, -10), (150, -2), (151, 6),
                                        (157, 11), (164, 9))])
        pieces.append(tube(path, radius=0.8, sides=5))
    for radius, z in ((RIM_RADIUS, TOP_Z),
                      (BOTTOM_RADIUS, TOP_Z - WALL_DEPTH)):
        angles = np.linspace(0, 2*pi, 157)
        path = np.column_stack((radius * np.cos(angles),
                                radius * np.sin(angles),
                                np.full_like(angles, z)))
        pieces.append(tube(path, radius=0.8, sides=5))
    seam = np.asarray([wall_point(0, row)
                       for row in range(2 * FULL_PERIODS + 1)])
    pieces.append(tube(seam, radius=0.8, sides=5))
    return Component('lacing', 'lacing',
                     PreviewMesh(trimesh.util.concatenate(pieces)))


def render():
    rigid = make_assembly(extension_count=1)
    wall = mesh_component(FULL_COLUMNS, wall_point, 'slit-wall')
    bottom = mesh_component(BOTTOM_COLUMNS, bottom_point, 'slit-bottom')
    ties = assembly_lacing()
    assembly = Assembly(rigid.components + (wall, bottom, ties))
    return assembly_view(
        PROJECT / 'views' / 'installed_slit_net.py', assembly,
        camera=(450, -530, 610), look_at=(0, -175, -80),
        title='Slit TPU bag and modular handle on the 300 mm rim',
        palette={'frame-quadrant': '#25344a',
                 'frame-lower-left': '#25344a',
                 'frame-lower-right': '#25344a',
                 'handle-socket': '#d59254',
                 'handle-extension': '#bd7840',
                 'handle-end-extension': '#a96735',
                 'slit-wall': '#4fa5bc', 'slit-bottom': '#68bfd0',
                 'lacing': '#f2a65e'},
        width=1600, height=1300)


if __name__ == '__main__':
    render()
