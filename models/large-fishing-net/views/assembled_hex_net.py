"""Illustrative assembly of twelve TPU walls under a pear-shaped rim."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import trimesh

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from assembly import make_assembly
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from hex_net import (BOTTOM_SIDE, EDGE_RIB, EYE_BORE, EYE_OFFSET,
                     EYE_RADIUS, PANEL_COUNT, STRAND,
                     TOP_EYE_POSITIONS, WALL_BOTTOM_Y, WALL_TOP_Y,
                     bottom_outline, eye_positions, mesh_paths,
                     wall_half_width, wall_outline, FRAME_ATTACH_MARGIN,
                     WALL_TOP_WIDTH)
from pear_frame import SEGMENTS, point_at
from views.preview_mesh import PreviewMesh, tube


def wall_point(x, y, sector):
    fraction = (WALL_TOP_Y - y) / (WALL_TOP_Y - WALL_BOTTOM_Y)
    u = x / wall_half_width(y)
    path_distance = (FRAME_ATTACH_MARGIN + sector * WALL_TOP_WIDTH +
                     (u + 1) * WALL_TOP_WIDTH / 2)
    top = np.asarray(point_at(path_distance))
    start = -pi / 2 + sector * 2 * pi / PANEL_COUNT
    end = start + 2 * pi / PANEL_COUNT
    a = np.asarray((BOTTOM_SIDE * cos(start), 80 + BOTTOM_SIDE * sin(start)))
    b = np.asarray((BOTTOM_SIDE * cos(end), 80 + BOTTOM_SIDE * sin(end)))
    base = a + (u + 1) / 2 * (b - a)
    xy = (1 - fraction) * top + fraction * base
    return np.array((xy[0], xy[1], -10 - 235 * fraction))


def _eye_ring(x, y):
    radius = (EYE_RADIUS + EYE_BORE) / 2
    return [(x + radius * cos(a), y + radius * sin(a))
            for a in np.linspace(0, 2 * pi, 25)]


def wall_panel(sector):
    boundary, holes = mesh_paths(wall_outline())
    def mapped_tube(path, radius):
        return tube(np.asarray([wall_point(x, y, sector)
                                for x, y in path + path[:1]]),
                    radius=radius, sides=5)
    pieces = [mapped_tube(boundary, EDGE_RIB / 2)]
    pieces += [mapped_tube(path, STRAND / 2) for path in holes]
    pieces += [mapped_tube(_eye_ring(x, y), (EYE_RADIUS - EYE_BORE) / 2)
               for x, y in eye_positions()[0]]
    for x in TOP_EYE_POSITIONS:
        anchor = wall_point(x, WALL_TOP_Y + EYE_OFFSET, sector)
        direction = anchor[:2] / np.linalg.norm(anchor[:2])
        cord = np.asarray((anchor, anchor + np.array((2 * direction[0],
                                                     2 * direction[1], 8)),
                           anchor + np.array((7 * direction[0],
                                              7 * direction[1], 17))))
        pieces.append(tube(cord, radius=0.8, sides=5))
    return PreviewMesh(trimesh.util.concatenate(pieces))


def mesh_bottom():
    boundary, holes = mesh_paths(bottom_outline())
    pieces = []
    for path, radius in [(boundary, EDGE_RIB / 2)] + [
            (hole, STRAND / 2) for hole in holes]:
        closed = path + path[:1]
        points = np.asarray([(x, y + 80, -245) for x, y in closed])
        pieces.append(tube(points, radius=radius, sides=5))
    return PreviewMesh(trimesh.util.concatenate(pieces))


def lacing():
    pieces = []
    for sector in range(PANEL_COUNT):
        ys = np.linspace(WALL_TOP_Y, WALL_BOTTOM_Y, 25)
        points = np.asarray([wall_point(wall_half_width(y), y, sector)
                             for y in ys])
        pieces.append(tube(points, radius=0.8, sides=5))
    outline = bottom_outline()
    points = np.asarray([(x, y + 80, -245) for x, y in outline + outline[:1]])
    pieces.append(tube(points, radius=0.8, sides=5))
    return PreviewMesh(trimesh.util.concatenate(pieces))


def render():
    frame = make_assembly(extension_count=1)
    walls = tuple(Component(f"hex-wall-{i+1}", "net-hex-wall", wall_panel(i))
                  for i in range(PANEL_COUNT))
    bottom = Component("hex-bottom", "net-hex-bottom", mesh_bottom())
    ties = Component("hex-lacing", "lacing", lacing())
    assembly = Assembly(frame.components + walls + (bottom, ties))
    return assembly_view(
        __file__, assembly, camera=(450, -530, 610),
        look_at=(0, -175, -80),
        title="Twelve TPU mesh panels below the segmented pear frame",
        palette={**{f"frame-pear-{i:02d}": "#25344a" for i in range(SEGMENTS)},
                 "handle-socket": "#d59254",
                 "handle-extension": "#bd7840",
                 "handle-end-extension": "#a96735",
                 "net-hex-wall": "#4fa5bc",
                 "net-hex-bottom": "#68bfd0", "lacing": "#f2a65e"},
        width=1600, height=1300)


if __name__ == "__main__":
    render()
