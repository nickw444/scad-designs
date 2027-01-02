"""Printable parts, all built in the assembly frame described in params.py."""
from math import asin, atan2, cos, degrees, hypot, radians, sin, tan

from build123d import (Axis, Box, Cone, Cylinder, GeomType, Helix, Part, Plane, Polygon, Pos, Rot, chamfer,
                       extrude, fillet, mirror, sweep)

from params import *

EPS = 0.1


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def plate(x0, x1, y0, y1, z0, z1, r):
    return fillet(box(x0, x1, y0, y1, z0, z1).edges().filter_by(Axis.Z), r)


def rod_z(x, y, r, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def rod_x(r, x0, x1):
    return Pos((x0 + x1) / 2, 0, 0) * Rot(Y=90) * Cylinder(r, x1 - x0)


def prism_x(yz, x0, x1):
    """Extrude a (y, z) outline from x0 to x1."""
    side = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(side * Polygon(*yz, align=None), amount=x1 - x0, dir=(1, 0, 0))


def prism_y(xz, y0, y1):
    """Extrude an (x, z) outline from y0 to y1."""
    side = Plane(origin=(0, y0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(side * Polygon(*xz, align=None), amount=y1 - y0, dir=(0, 1, 0))


def lip_wall(slot, wall):
    """(inward, up) outline of a wall whose lip hooks over a device's face."""
    return [(-wall, -EPS), (0, -EPS), (0, slot), (LIP, slot), (LIP, slot + 0.9),
            (LIP - 1.3, slot + 2.2), (1 - wall, slot + 2.2), (-wall, slot + 1.2)]


def rod_y(x, r, y0, y1):
    """Cylinder along Y at the height of the thumb screws."""
    return Pos(x, (y0 + y1) / 2, SCREW_Z) * Rot(X=90) * Cylinder(r, y1 - y0)


def cone_y(x, r0, r1, y0, y1):
    return Pos(x, (y0 + y1) / 2, SCREW_Z) * Rot(X=-90) * Cone(r0, r1, y1 - y0)


def thread(x, r0, w0, r1, w1, y0, y1, phase=0.0):
    """Helical ridge or groove, w0 wide at radius r0 and w1 wide at r1.

    Its angle depends only on y, plus phase in turns, so mating threads line up.
    """
    assert max(w0, w1) < THREAD_PITCH       # overlapping turns make unreliable solids
    helix = Helix(THREAD_PITCH, y1 - y0, r0)
    profile = Plane(origin=helix @ 0, x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Polygon(
        (0, -w0 / 2), (r1 - r0, -w1 / 2), (r1 - r0, w1 / 2), (0, w0 / 2), align=None)
    return (Pos(x, y0, SCREW_Z) * Rot(X=-90) * Rot(Z=360 * (y0 / THREAD_PITCH + phase))
            * sweep(profile, path=helix, is_frenet=True))


def thumb_screw(side=1):
    """Knob, plain shank that carries the gate, and thread. Both sides are the same."""
    x = side * SCREW_X
    knob = rod_y(x, KNOB_R, GATE_REAR - KNOB_T, GATE_REAR)
    knob = chamfer(knob.edges().filter_by(GeomType.CIRCLE), 1)
    for i in range(8):
        a = radians(45 * i)
        knob -= Pos(x + (KNOB_R + 1.7) * cos(a), GATE_REAR, SCREW_Z + (KNOB_R + 1.7) * sin(a)) * Rot(
            X=90) * Cylinder(3, 60)
    # The mount's ridge is 0.5 wide at its tip and widens at 45 degrees; this one, half a
    # turn away, fills the space between its turns.
    root, crest = THREAD_ROOT - 0.1, THREAD_CREST
    width = THREAD_PITCH - 0.5 + 0.2
    ridge = thread(x, root, width, crest, width - 2 * (crest - root), SHANK_END - 1,
                   SCREW_TIP + 2, phase=0.5)
    tip = SCREW_TIP - 1.5
    ridge &= (rod_y(x, crest + 1, SHANK_END - 3, tip)
              + cone_y(x, crest, crest - 1.5, tip, SCREW_TIP))
    core = rod_y(x, THREAD_ROOT, SHANK_END - 1, SCREW_TIP - 0.2) + cone_y(
        x, THREAD_ROOT, THREAD_ROOT - 0.2, SCREW_TIP - 0.2, SCREW_TIP)
    return knob + rod_y(x, SHANK_R, GATE_REAR - 1, SHANK_END) + core + ridge


def screw_hole(x):
    """Threaded hole in the mount, with a lead-in cone."""
    y0, y1 = FACE_Y + 3.5, SCREW_TIP - 1
    root, outer = THREAD_ROOT + THREAD_FIT, THREAD_CREST + THREAD_FIT + 0.1
    ridge = thread(x, root, 0.5, outer, 0.5 + 2 * (outer - root), y0, y1)
    # The mount prints upside down: no ridge on the hole's roof, where it would hang in air.
    ridge -= prism_y([(x, SCREW_Z), (x - 9, SCREW_Z - 9), (x + 9, SCREW_Z - 9)], y0 - 4, y1 + 4)
    bore = rod_y(x, THREAD_CREST + THREAD_FIT, FACE_Y - 1, SCREW_TIP + 1.5)
    return bore - ridge + cone_y(x, SHANK_R + 0.6, THREAD_CREST, FACE_Y - EPS, FACE_Y + 1.5)


def bar_mount():
    """Two bar hooks joined by the deck, each with a threaded block for the gate."""
    deck_z = TOP_Z - DECK_T
    body = plate(-DECK_HALF_X, DECK_HALF_X, DECK_Y0, DECK_Y1, deck_z, TOP_Z, 4)
    for y0, y1 in ((58, 114), (130, 179)):
        body -= plate(-18, 18, y0, y1, deck_z - 1, TOP_Z + 1, 6)
    hook = [(HOOK_BACK, TOP_Z), (HOOK_BACK, HOOK_BOTTOM), (-BORE_R - 2, HOOK_BOTTOM),
            (-BORE_R, HOOK_BOTTOM + 2), (-BORE_R, 0), (0, 0), (0, LIP_Z), (LIP_Y, LIP_Z),
            (LIP_Y + deck_z - LIP_Z, deck_z), (62, deck_z), (62, TOP_Z)]
    for side in (-1, 1):
        body += prism_x(hook, side * HOOK_X - HOOK_W / 2, side * HOOK_X + HOOK_W / 2)

    for x in (-SCREW_X, SCREW_X):
        block = box(x - BLOCK_R, x + BLOCK_R, FACE_Y, HOOK_BACK + 4, SCREW_Z - BLOCK_R, TOP_Z)
        block = chamfer(block.edges().filter_by(Axis.Y).sort_by(Axis.Z)[:2], 3)
        # The rising gate meets this lip with its hole in line with the thread.
        stop = box(x - 7, x + 7, FACE_Y - STOP_T, FACE_Y + 1, SCREW_Z + EYE_R + 0.2, TOP_Z)
        body += block + stop
    for x in (-SCREW_X, SCREW_X):
        body -= screw_hole(x)

    body -= rod_x(BORE_R, -60, 60)
    for x in (-DECK_BOLT_X, DECK_BOLT_X):
        for y in (FIRST_Y + v + reach for v in DECK_BOLT_V for reach in REACHES):
            body -= rod_z(x, y, TAP_R, TOP_Z - 8.8, TOP_Z + 1)
    return body


def gate_lean(pad):
    """Angle between the mount and the stem when the gate's pad touches, degrees.

    The pad's front edge (-reach, pad) must lie STEM_HALF_H below the stem's
    centreline: reach*sin(a) - pad*cos(a) = h.
    """
    reach = -FACE_Y
    return degrees(asin(STEM_HALF_H / hypot(reach, pad)) + atan2(pad, reach))


def stem_gate(pad, swing=0.0):
    """Rigid bar under the stem, hung on both thumb screws.

    swing drops the right end in degrees, turning on the left screw.
    """
    outer, inner, floor = SCREW_X + EYE_R, SCREW_X - EYE_R, pad - BAR_H
    body = box(-outer, outer, GATE_REAR, FACE_Y, floor, SCREW_Z)
    body = fillet(body.edges().filter_by(Axis.Y).sort_by(Axis.Z)[:2], 5)
    # The pad slopes to lie flat against the stem.
    slope = tan(radians(gate_lean(pad)))
    window = prism_x([(FACE_Y + 1, pad - slope), (GATE_REAR - 1, pad + slope * (GATE_T + 1)),
                      (GATE_REAR - 1, 60), (FACE_Y + 1, 60)], -inner, inner)
    body -= window
    for x in (-SCREW_X, SCREW_X):       # round, so no corner swings into the stem
        body += rod_y(x, EYE_R, GATE_REAR, FACE_Y)
        body -= rod_y(x, HOLE_R, GATE_REAR - 1, FACE_Y + 1)
    return Pos(-SCREW_X, 0, SCREW_Z) * Rot(Y=swing) * Pos(SCREW_X, 0, -SCREW_Z) * body


def plate_xz(x0, x1, z0, z1, y0, y1, r):
    return fillet(box(x0, x1, y0, y1, z0, z1).edges().filter_by(Axis.Y), r)


def bolt_hole(x, y):
    """Clearance and counterbore through the cradle plate, head under the tablet."""
    return (rod_z(x, y, CLEAR_R, -PLATE_T - 1, 1)
            + rod_z(x, y, CBORE_R, PLATE_BOLT - 8.0 - PLATE_T, 1))


def deck_holes():
    """Left, centred and right mount positions, in tablet coordinates."""
    return [(shift + x, v) for shift in (-TABLET_SHIFT, 0, TABLET_SHIFT)
            for x in (-DECK_BOLT_X, DECK_BOLT_X) for v in DECK_BOLT_V]


def port_holes(side):
    return [(side * x, y) for x in PORT_X for y in PORT_Y]


def tray(shape, side=PHONE_SIDE):
    """Place a shape from tablet coordinates (centred X, lower edge, back face)."""
    return Pos(-side * TABLET_SHIFT, TABLET_Y, TABLET_Z) * shape


def hook_bar(open_by=0.0):
    """Rigid middle of the top catch: two hooks and one pull tab."""
    top = TABLET[1] + HOOK_FIT
    bar = box(-LEAF_X0, LEAF_X0, 164.5, top + 3.5, -PLATE_T, 0)
    bar += plate(-14, 14, 166, top + 11, -PLATE_T, 0, 3)
    s = TABLET_SLOT
    hook = [(top + 3.5, -EPS), (top, -EPS), (top, s), (top - LIP, s),
            (top - LIP, s + 0.7), (top + 1.2, s + 4.1), (top + 3.5, s + 4.1)]
    for x in (-28, 28):
        bar += prism_x(hook, x - 8, x + 8)
    return Pos(0, open_by, 0) * bar


def tablet_cradle():
    """Flat frame with lower corner pockets and a sprung catch along the top."""
    w = CRADLE_HALF_X
    body = plate(-w, w, -FOOT_WALL, 162, -PLATE_T, 0, 5)
    for x0, x1, y0, y1 in ((-64, -34, 22, 62), (-8, 8, 22, 62), (34, 64, 22, 62),
                           (-82, -8, 84, 150), (8, 82, 84, 150)):
        body -= plate(x0, x1, y0, y1, -PLATE_T - 1, 1, 5)
    for x, y in deck_holes() + port_holes(-1) + port_holes(1):
        body -= bolt_hole(x, y)
    body -= box(-9, 9, -FOOT_WALL - 1, 1.5, -PLATE_T - 1, 1)     # USB plug body

    inner = TABLET[0] / 2 + SIDE_FIT
    foot = lip_wall(TABLET_SLOT, FOOT_WALL)
    for side in (-1, 1):
        body += prism_x(foot, *sorted((side * 52, side * w)))
        body += box(*sorted((side * inner, side * w)), -FOOT_WALL, 40, -PLATE_T, 6)
        # Anchors and leaves of the top catch.
        body += box(*sorted((side * LEAF_X1, side * w)), 155, 174, -PLATE_T, 0)
        body += box(*sorted((side * (LEAF_X0 - 1), side * (LEAF_X1 + 1))),
                    167, 167 + LEAF_T, -PLATE_T, 0)
    return body + hook_bar()


def phone_cradle(side=PHONE_SIDE):
    """Drop-in phone pocket with an arm for the accessory port, tablet coordinates."""
    top, bottom = -PLATE_T, -PLATE_T - ARM_T
    outer = PHONE_HALF + PHONE_WALL
    body = plate(PHONE_X - outer, PHONE_X + outer, PHONE_Y - PHONE_WALL,
                 PHONE_Y + PHONE_PLATE_TOP, bottom, top, 4)
    body += plate(86, PHONE_X - outer + 12, 40, 100, bottom, top, 4)
    body -= plate(PHONE_X - 24, PHONE_X + 24, PHONE_Y + 18, PHONE_Y + 76,
                  bottom - 1, top + 1, 6)
    for x, y in port_holes(1):
        body -= rod_z(x, y, TAP_R, bottom - 1, top + 1)

    # Plain walls with a small lead-in; the tilt keeps the phone against the plate.
    h = PHONE_WALL_H
    wall = [(-PHONE_WALL, -EPS), (0, -EPS), (0, h - 1), (-1, h), (-PHONE_WALL, h)]
    # Camera Control is on the phone's right, whichever side the cradle hangs.
    lips = ((-side, PHONE_LIP_LEFT), (side, PHONE_LIP_RIGHT))
    walls = Part()
    for sign, length in lips:
        face = PHONE_X + sign * PHONE_HALF
        outline = [(face - sign * u, top + z) for u, z in wall]
        walls += prism_y(outline, PHONE_Y - PHONE_WALL, PHONE_Y + length)
        walls += prism_x([(PHONE_Y + u, top + z) for u, z in wall],
                        *sorted((PHONE_X + sign * 22, PHONE_X + sign * outer)))
    # Trimmed to the plate's rounded corners, so the walls never overhang it.
    body += walls & plate(PHONE_X - outer, PHONE_X + outer, PHONE_Y - PHONE_WALL,
                          PHONE_Y + PHONE_PLATE_TOP, top - EPS, top + 40, 4)
    # USB-C plug and cable leave through the open middle of the foot.
    body -= box(PHONE_X - 9, PHONE_X + 9, PHONE_Y - 10, PHONE_Y + 3, bottom - 1, top + 1)
    return body if side > 0 else mirror(body, about=Plane.YZ)
