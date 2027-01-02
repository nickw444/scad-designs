"""Installed parts plus dummies of the devices, bar, stem and bolts."""
from build123d import Axis, Pos, Rot, fillet

from params import *
from parts import (bar_mount, box, gate_lean, phone_cradle, plate, port_holes, rod_x, rod_z, stem_gate,
                   tablet_cradle, thumb_screw, tray)
from cad_assembly import Assembly, Component


def gate_tilt(pad):
    """Tablet tilt from horizontal."""
    return STEM_RISE + gate_lean(pad)


def tablet():
    w, h, t = TABLET
    return plate(-w / 2, w / 2, 0, h, 0, t, 8)


def phone(side=PHONE_SIDE):
    w, h, t = CASED
    x, z = side * PHONE_X, -PLATE_T
    body = plate(x - w / 2, x + w / 2, PHONE_Y, PHONE_Y + h, z, z + t, 12)
    camera = plate(x - w / 2 + 1, x + w / 2 - 1, PHONE_Y + CAMERA_START, PHONE_Y + h - 2,
                   z - 4.5, z + 1, 10)
    return body + camera


def handlebar():
    return rod_x(BAR_D / 2, -50, 50) + rod_x(15, -175, -50) + rod_x(15, 50, 175)


def stem(lean):
    """Generic stem and headset spacers, leaning relative to the mount."""
    half = STEM_CLAMP_W / 2
    drum = rod_x(28, -half, half) - rod_x(BAR_D / 2, -30, 30)
    h = STEM_HALF_H
    body = box(-STEM_BODY_W / 2, STEM_BODY_W / 2, -STEM_LENGTH - 18, -20, -h, h)
    body = fillet(body.edges().filter_by(Axis.Y), 12)      # round tube, as photographed
    spacers = rod_z(0, -STEM_LENGTH, 17, -60, -h + 1)
    return drum + Rot(X=-lean) * (body + spacers)


def bolt(x, y):
    seat = PLATE_Z0 + PLATE_BOLT - 8.0
    return rod_z(x, y, HEAD_R, seat, seat + HEAD_H) + rod_z(x, y, THREAD_R, seat - PLATE_BOLT, seat)


def bolts(side=PHONE_SIDE):
    """Four into the bar mount, then four into the phone arm."""
    return ([bolt(x, v + TABLET_Y) for x in (-DECK_BOLT_X, DECK_BOLT_X) for v in DECK_BOLT_V]
            + [bolt(x - side * TABLET_SHIFT, y + TABLET_Y) for x, y in port_holes(side)])


def make(side=PHONE_SIDE, *, pad=GATE_PADS['mid'], devices=True,
         bike=True, swing=0.0, lift=0.0, explode=0.0):
    """swing drops the open gate; lift raises everything off the bar."""
    def move(shape, level=0):
        return Pos(0, 0, lift + level * explode) * shape

    items = [Component('mount', 'bar mount', move(bar_mount())),
             Component('gate', 'stem gate', move(stem_gate(pad, swing))),
             Component('phone-cradle', 'phone cradle', move(tray(phone_cradle(side), side))),
             Component('cradle', 'tablet cradle', move(tray(tablet_cradle(), side), 1))]
    # The right screw is out while the gate is open.
    items += [Component(f'screw-{s}', 'thumb screw', Pos(Y=-explode) * move(thumb_screw(s)))
              for s in ((-1,) if swing else (-1, 1))]
    items += [Component(f'bolt-{i}', 'M3 bolt', move(shape, 2))
              for i, shape in enumerate(bolts(side))]
    if devices:
        items += [Component('tablet', 'tablet', move(tray(tablet(), side))),
                  Component('phone', 'phone', move(tray(phone(side), side)))]
    if bike:
        items += [Component('bar', 'handlebar', handlebar()),
                  Component('stem', 'stem', stem(gate_lean(pad)))]
    return Assembly(tuple(items))
