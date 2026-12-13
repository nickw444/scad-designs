"""Rasterised wall-thickness / inscribed-circle queries on planar faces."""
from __future__ import annotations

import numpy as np
from scipy import ndimage

from matplotlib.path import Path as MplPath

from plot2d import wire_points


def wire_path(wire) -> MplPath:
    return MplPath(wire_points(wire))


def mask(shape, x0, x1, y0, y1, px=0.1):
    xs = np.arange(x0, x1, px)
    ys = np.arange(y0, y1, px)
    gx, gy = np.meshgrid(xs, ys)
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    inside = np.zeros(len(pts), bool)
    for face in shape.faces():
        # Outer boundary minus holes (a Path holding both counts holes as
        # inside under matplotlib's winding rule).
        here = wire_path(face.outer_wire()).contains_points(pts)
        for hole in face.inner_wires():
            here &= ~wire_path(hole).contains_points(pts)
        inside |= here
    return xs, ys, inside.reshape(gy.shape)


def inscribed(shape, x0, x1, y0, y1, px=0.1):
    """Distance (mm) from each interior pixel to the nearest boundary."""
    xs, ys, m = mask(shape, x0, x1, y0, y1, px)
    return xs, ys, ndimage.distance_transform_edt(m) * px


def radius_at(shape, x, y, px=0.05, reach=12.0):
    xs, ys, d = inscribed(shape, x - reach, x + reach, y - reach, y + reach, px)
    i = int(round((y - ys[0]) / px)); j = int(round((x - xs[0]) / px))
    return float(d[i, j])
