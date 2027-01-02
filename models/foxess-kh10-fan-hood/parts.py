"""Printable one-piece hood, modelled in installed coordinates (see params.py)."""
from build123d import Box, Cylinder, Plane, Polygon, Pos, Rot, extrude, loft

import paths  # noqa: F401
from params import *


def box(x0, x1, d0, d1, z0, z1):
    return Pos((x0 + x1) / 2, -(d0 + d1) / 2, (z0 + z1) / 2) * Box(x1 - x0, d1 - d0, z1 - z0)


def vert(x, d, r, z0, z1):
    return Pos(x, -d, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def side_profile(points, x0, x1):
    """Extrude a (d, z) polygon along X."""
    return Pos(x0, 0, 0) * extrude(Plane.YZ * Polygon(*[(-d, z) for d, z in points], align=None),
                                   amount=x1 - x0, dir=(1, 0, 0))


def plan(points, z0, z1):
    """Extrude an (x, d) polygon upwards."""
    return Pos(0, 0, z0) * extrude(Plane.XY * Polygon(*[(x, -d) for x, d in points], align=None),
                                   amount=z1 - z0, dir=(0, 0, 1))


def hood():
    W = END + WALL
    outer = roof_outer()
    envelope = side_profile(outer + [(LIP[0], -SKIRT), (BACK, -SKIRT)], -W, W)

    s = side_profile(outer + inset(outer, WALL)[::-1], -W, W)
    s += box(-W, W, BACK, BACK + WALL, -SKIRT, HEIGHT) & envelope
    s += side_profile([(BACK, FIT), (1.5, FIT), (1.5, 3), (BACK, 7.5)], -W, W)       # seat over the fans
    s += side_profile([(118.5, FIT), (SILL_FRONT, FIT), (SILL_FRONT, 2.5),
                       (121, SILL_H), (118.5, SILL_H)], -W, W)
    d0, d1 = LOUVRE_D
    for z in LOUVRE_Z:
        s += side_profile([(d0, z), (d1, z - LOUVRE_DROP), (d1, z - LOUVRE_DROP - LOUVRE_T),
                           (d0, z - LOUVRE_T)], -W, W)
    # ribs carry the blade and sill, and leave the roof at 45 degrees so they print
    rib = [(118.5 - HEIGHT, HEIGHT + FIT), (118.5, FIT), (SILL_D, FIT), (SILL_D, 3), (d1, 10), (d1, HEIGHT)]
    for x in RIB_X:
        s += side_profile(rib, x - RIB_T / 2, x + RIB_T / 2) & envelope
    s -= side_profile([(120.5, 0), (120.5, 3), (121, 3), (124, 0)], -END, END)       # cover groove
    s += ridge(1) + ridge(-1)
    end = [(BACK, HEIGHT), (d1, HEIGHT), (d1, 10), (SILL_D, -4), (SILL_D, -SKIRT), (BACK, -SKIRT)]
    n0, n1, h = CABLE_NOTCH
    d, z, r = TIE_HOLE
    for m in (-1, 1):
        s += side_profile(end, *sorted((m * END, m * W))) & envelope
        # rear corner tab, and a front one ramping out of the end wall
        s += plan([(m * (END - TAB), BACK + 1), (m * (END - TAB), TAB), (m * (END + 1), TAB),
                   (m * (END + 1), BACK + 1)], -SKIRT, TAB_TOP)
        t = HOOD_TAB_D          # sits under the fan, behind the cover's screw tab
        s += plan([(m * (END + 1), t - 2 * TAB), (m * (END - TAB), t - TAB + 1), (m * (END - TAB), t),
                   (m * (END + 1), t)], -SKIRT, TAB_TOP)
        s -= side_profile([(n0 - 1, -SKIRT - 1), (n0 + h, -SKIRT + h), (n1 - h, -SKIRT + h), (n1 + 1, -SKIRT - 1)],
                          *sorted((m * (END - 0.01), m * (W + 1))))
        s -= Pos(m * (END + 1), -d, z) * Rot(0, 90, 0) * Cylinder(r, 10)
    s += box(-TAB, TAB, BACK + 1, TAB, -SKIRT, TAB_TOP)                               # centre rear tab
    for c in (-FAN_X, FAN_X):
        for a in (-1, 1):
            s -= vert(c + a * FAN_HOLE / 2, (FAN - FAN_HOLE) / 2, SCREW_R, -SKIRT - 1, TAB_TOP + 1)
    return s


def ridge(m):
    """Half of the roof V; its rear face rises at 45 degrees, so it prints unsupported."""
    faces = []
    for i in range(9):
        x = (END + WALL) * i / 8
        d = RIDGE_D[0] + (RIDGE_D[1] - RIDGE_D[0]) * i / 8
        front, z = d + RIDGE_H + RIDGE_T, roof_z(d) + RIDGE_H
        pts = [(d - 0.8, roof_z(d) - 0.8), (d + RIDGE_H, z), (front, z), (front, roof_z(front) - 1)]
        faces.append(Plane(origin=(m * x, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
                     * Polygon(*[(-a, b) for a, b in pts], align=None))
    return loft(faces, ruled=True)


def cover():
    """Closes the front of the fans, clamped by the four front fan screws."""
    w = END - COVER_FIT
    s = box(-w, w, *COVER_D, -SKIRT, COVER_TOP)
    s += side_profile([(120.8, -1), (120.8, TONGUE_H), (120.9, TONGUE_H), (COVER_D[1], 0.5), (COVER_D[1], -1)], -w, w)
    for x0, x1 in ((-w, TAB - END), (-TAB, TAB), (END - TAB, w)):
        s += box(x0, x1, FAN - TAB, COVER_D[0] + 1, -SKIRT, TAB_TOP)
    for c in (-FAN_X, FAN_X):
        for a in (-1, 1):
            s -= vert(c + a * FAN_HOLE / 2, (FAN + FAN_HOLE) / 2, SCREW_R, -SKIRT - 1, TAB_TOP + 1)
    return s


# name: (builder, quantity, installed -> print pose; the hood stands on its back wall)
PARTS = {
    'hood': (hood, 1, Rot(-90, 0, 0)),
    'front-cover': (cover, 1, Rot(90, 0, 0)),      # front face on the bed
}


def print_pose(name, shape):
    s = PARTS[name][2] * shape
    b = s.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * s
