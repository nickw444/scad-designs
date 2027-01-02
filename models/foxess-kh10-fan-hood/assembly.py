"""Installed assembly with simplified fan, mount and inverter stand-ins."""
from build123d import Pos

import paths  # noqa: F401
from cad_assembly import Assembly, Component
from params import *
from parts import box, cover, hood, vert

MOUNT_TOP = -SKIRT
FIN_TOP = MOUNT_TOP - MOUNT_T - MOUNT_SEAT


def fan(x):
    s = box(x - 60, x + 60, 0, FAN, -FAN_T, 0) - vert(x, 60, 58, -FAN_T - 1, 1)
    s += vert(x, 60, FAN_HUB / 2, -FAN_T + 1, 0)
    for a in ((-59, 59, -2, 2), (-2, 2, -59, 59)):
        s += box(x + a[0], x + a[1], 60 + a[2], 60 + a[3], -3, 0)
    return s


def mount(x):
    z = MOUNT_TOP - MOUNT_T
    s = box(x - 60, x + 60, 0, FAN, z, MOUNT_TOP) - vert(x, 60, 58, z - 1, 0)
    for sx in (-1, 1):
        for d in (20, 60):
            s += box(x + sx * 54 - 5.8, x + sx * 54 + 5.8, d, d + 10, z - MOUNT_CLIP, z + 1)
            s -= box(x + sx * 53.77 - 1.35, x + sx * 53.77 + 1.35, d - 1, d + 11, z - 17, z - MOUNT_SEAT)
    return s


def inverter(height):
    t = FIN_TOP
    x0 = -(FIN_COUNT - 1) / 2 * FIN_PITCH - 17.3
    s = box(x0, x0 + 6.5, 5, 95, t - height, t) + box(x0, x0 + 367, 85, 95, t - height, t)
    for n in range(FIN_COUNT):
        x = x0 + 17.3 + n * FIN_PITCH
        s += box(x - FIN_T / 2, x + FIN_T / 2, 5, 95, t - height, t)
    s += box(x0 + 270, x0 + 355, 10, 95, t - height, t + 3.9)
    s += box(x0 - 8, x0 + 373, 95, 189, t - height - 9, t + 4)
    return s + box(x0 - 42, x0 + 408, 189, 213, t - height - 45, t + 44)


def make_assembly(explode=0.0, *, height=435.0, with_inverter=True, slide=0.0):
    """slide pulls the fans out of the front of the hood."""
    items = [Component('inverter', 'inverter', inverter(height))] if with_inverter else []
    for name, s in (('left', -1), ('right', 1)):
        items += [Component(f'mount-{name}', "seewesty's mount (simplified)", Pos(0, 0, explode) * mount(s * FAN_X)),
                  Component(f'fan-{name}', '120 mm fan', Pos(0, -slide, 2 * explode) * fan(s * FAN_X))]
    return Assembly(tuple(items + [Component('hood', 'hood', Pos(0, 0, 2 * explode) * hood()),
                                    Component('front-cover', 'front-cover', Pos(0, -2 * slide, 2 * explode) * cover())]))
