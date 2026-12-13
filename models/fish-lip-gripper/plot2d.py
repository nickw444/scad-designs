"""Matplotlib drawing of planar build123d faces (side-view figures and debugging)."""
from __future__ import annotations

import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath


def wire_points(wire, tol: float = 0.2) -> np.ndarray:
    pts = []
    for edge in wire.order_edges():
        n = max(2, int(edge.length / tol) + 1)
        seg = [edge.position_at(t) for t in np.linspace(0, 1, n)]
        pts.extend((v.X, v.Y) for v in seg)
    return np.array(pts)


def face_path(face) -> MplPath:
    verts, codes = [], []
    for wire in [face.outer_wire(), *face.inner_wires()]:
        pts = wire_points(wire)
        verts.extend(pts.tolist())
        verts.append(pts[0].tolist())
        codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(pts) - 1) + [MplPath.CLOSEPOLY])
    return MplPath(verts, codes)


def draw(ax, shape, *, fc='none', ec='k', alpha=1.0, lw=0.8, zorder=1, label=None):
    first = True
    for face in shape.faces():
        ax.add_patch(PathPatch(face_path(face), fc=fc, ec=ec, alpha=alpha, lw=lw,
                               zorder=zorder, label=label if first else None))
        first = False
