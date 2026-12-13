"""Annotated assembly-guide images (views/guide/step-NN-*.png).

Each step shows the parts fitted in earlier steps in grey, the parts fitted
in this step in their colours (exploded back along the path they go in on),
red arrows for the direction of travel, and numbered callouts. Every
position comes from the same assembly the validator checks.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import paths  # noqa: E402,F401
from build123d import Plane, Pos, Rot, Solid, Vector  # noqa: E402
from assembly import SHOP_SPOOLS, make_assembly, rotor_components  # noqa: E402
from cad_assembly import Assembly, Component  # noqa: E402
from cad_render_shaded import render_assembly  # noqa: E402
from fasteners import (M3_HEAD_HEIGHT, M3_HEAD_RADIUS, M3_INSERT_BODY_RADIUS,  # noqa: E402
                       M3_INSERT_LENGTH, M3_THREAD_RADIUS)
from params import SpoolerParams  # noqa: E402
from parts import PARTS, QUANTITY, print_pose  # noqa: E402
from parts.stand import anchor_site, arm, bolt_sites, clamp_axis, jaw_bottom  # noqa: E402
from shapes import box, cyl  # noqa: E402
from views.common import PALETTE  # noqa: E402

OUT = Path(__file__).resolve().parent
GHOST = 'fitted-earlier'
ARROW = 'direction'
COLOURS = dict(PALETTE, **{GHOST: '#c9ced6', ARROW: '#1b2a49', 'bed': '#eef0f3'})
SIZE = dict(width=1800, height=1300)
FRONT = dict(camera=(300, -470, 240))      # 3/4 view from the spool side
REAR = dict(camera=(-300, -470, 240))      # 3/4 view from the drive side


# ---------------------------------------------------------------------------
def arrow(start, end, r=1.8, head=7.0):
    s, e = Vector(*start), Vector(*end)
    d = e - s
    u = d.normalized()
    shaft = Solid.make_cylinder(r, d.length - head, Plane(origin=s, z_dir=u))
    tip = Solid.make_cone(r * 2.6, 0.0, head, Plane(origin=s + u * (d.length - head), z_dir=u))
    return shaft.fuse(tip)


class Scene:
    def __init__(self):
        self.items: list[Component] = []
        self.n = 0

    def ghost(self, *comps):
        for c in comps:
            self.items.append(Component(f'g-{c.name}', GHOST, c.shape))

    def add(self, c: Component, dx=0.0, dy=0.0, dz=0.0, part=None):
        self.items.append(Component(c.name, part or c.part_name, Pos(dx, dy, dz) * c.shape))

    def shape(self, name, part, shape):
        self.items.append(Component(name, part, shape))

    def arrow(self, start, end, **kw):
        self.n += 1
        self.items.append(Component(f'arrow-{self.n}', ARROW, arrow(start, end, **kw)))

    def explode(self, c: Component, dx: float, show_arrow=True, lift=6.0, part=None, z=None):
        """Move a part back along X by dx (its insertion path) and draw an
        arrow above it from where it is shown to where it goes."""
        self.add(c, dx=dx, part=part)
        if not show_arrow:
            return
        b = c.shape.bounding_box()
        y = b.center().Y
        z = b.max.Z + lift if z is None else z
        if dx > 0:
            self.arrow((b.max.X + dx, y, z), (b.max.X + 2, y, z), r=2.0, head=8)
        else:
            self.arrow((b.min.X + dx, y, z), (b.min.X - 2, y, z), r=2.0, head=8)

    def render(self, slug, number, title, subtitle, camera, look_at, notes):
        out = OUT / f'step-{number:02d}-{slug}.png'
        render_assembly(Assembly(tuple(self.items)), out, camera=camera, look_at=look_at, title=title,
                        subtitle=subtitle, badge=str(number), annotations=notes, palette=COLOURS,
                        legend_exclude=(ARROW,), **SIZE)
        print(out)
        return out


def note(point, text, dx=90, dy=-70):
    return {'point': point, 'text': text, 'offset': (dx, dy)}


def get(asm, name):
    return next(c for c in asm.components if c.name == name)


def bolt_x(x_seat, y, z, length, direction=-1):
    """An M3 cap head along X (head on the +X side when direction is -1)."""
    from assembly import bolt
    return bolt(x_seat, y, z, length, direction)


# ---------------------------------------------------------------------------
def step_parts(p):
    """Kit of parts in print orientation, with quantities, and the hardware."""
    sc = Scene()
    layout = [
        ('rear-plate', -260, 140), ('front-plate', -60, 140), ('spindle', -150, -10),
        ('sleeve', 70, 150), ('drum-ring', 140, 150), ('cap-nut', 205, 150), ('collar', 260, 150),
        ('dial-cam', 70, 70), ('dial-knob', 130, 70), ('thumb-knob', 190, 70), ('clamp-nut', 250, 70),
        ('clamp-screw', 120, -10), ('crank-arm', 230, -10),
        ('cone', -250, -110), ('spool-core', -120, -110), ('spool-cap', -10, -110),
        ('cam-sleeve', -250, -230), ('guide-rail', -100, -230), ('guide-bracket', 40, -230),
        ('guide-slider', 160, -230),
    ]
    notes = []
    for name, x, y in layout:
        shape = print_pose(name, PARTS[name](p))
        if name in ('rear-plate', 'front-plate'):
            shape = Rot(Z=90) * shape
        b = shape.bounding_box()
        shape = Pos(x - b.center().X, y - b.center().Y, 0) * shape
        sc.shape(name, name, shape)
        b = shape.bounding_box()
        qty = QUANTITY[name]
        label = name.replace('-', ' ') + (f' x{qty}' if qty > 1 else '')
        if name in ('spool-core', 'spool-cap'):
            label += ' (per spool)'
        if name.startswith('guide') or name == 'cam-sleeve':
            label += ' (level wind)'
        notes.append(note((b.center().X, b.max.Y, b.max.Z), label, dx=-10, dy=-34))
    # Hardware, laid out bottom right.
    hx, hy = 110, -110
    for i in range(8):
        sc.shape(f'm3x20-{i}', 'bolt', Pos(hx + 9 * i, hy, 0) * (cyl(M3_HEAD_RADIUS, 20, 23) + cyl(M3_THREAD_RADIUS, 0, 20)))
    for i in range(3):
        sc.shape(f'm3x10-{i}', 'bolt', Pos(hx + 84 + 7 * i, hy, 0) * (cyl(M3_HEAD_RADIUS, 10, 13) + cyl(M3_THREAD_RADIUS, 0, 10)))
    sc.shape('insert', 'insert', Pos(hx + 108, hy, 0) * (cyl(M3_INSERT_BODY_RADIUS, 0, M3_INSERT_LENGTH)
                                                         - cyl(1.5, -0.1, M3_INSERT_LENGTH + 0.1)))
    notes += [note((hx + 31, hy, 23), 'M3 x 20 cap head x8', dx=-60, dy=-60),
              note((hx + 91, hy, 13), 'M3 x 10 x3', dx=20, dy=-95),
              note((hx + 108, hy, M3_INSERT_LENGTH), 'M3 heat-set insert x1', dx=-40, dy=60)]
    return sc.render('parts', 0, 'What you need',
                     '20 printed parts (PETG) + 11 M3 bolts + 1 heat-set insert. Spools: print as many pairs as you like',
                     camera=(0, -380, 900), look_at=(0, 20, 0), notes=notes)


def step_tap(p):
    asm = make_assembly(p, crank=False, table=False)
    sc = Scene()
    sc.add(get(asm, 'rear-plate'))
    xm = (p.x_gap0 + p.x_gap1) / 2
    lift = 30.0
    seats = [(xm + 14.0, y, z) for y, z in bolt_sites(p)]
    ay, az = anchor_site(p)
    seats.append((p.arm_x[0] + 12.2, ay, az))
    for i, (xs, y, z) in enumerate(seats):
        sc.shape(f'tap-{i}', 'bolt', Pos(lift, 0, 0) * bolt_x(xs, y, z, 20.0))
        sc.arrow((xs + 3 + lift + 24, y, z), (xs + 3 + lift + 4, y, z), r=1.3, head=5)
    y1, z1 = bolt_sites(p)[1]
    y4, z4 = bolt_sites(p)[4]
    notes = [note((seats[4][0] + lift + 3, y4, z4), 'M3 x 20 into each pilot (x7):\ndrive in slowly and straight,\nthen back it out', dx=170, dy=-150),
             note((xm, y1, z1 + 4), '2.7 mm self-tapping pilots in\nthe bosses (one is the low boss\nunder the brake-leaf anchor)', dx=-330, dy=170),
             note((p.x_gap0, p.axis[0] - 10, p.axis[1] + 12), 'Inner face: it faces the\nfront plate later', dx=-260, dy=-40)]
    return sc.render('tap-threads', 1, 'Tap the plate threads',
                     'Cut each thread once before anything is stacked, so the bolts go in easily at step 5',
                     look_at=(10, -10, 25), notes=notes, **FRONT)


def step_collar(p):
    sc = Scene()
    collar = PARTS['collar'](p)               # local frame: axis +Z, thumbscrew along +x
    top = p.collar_af / 2
    sc.shape('collar', 'collar', collar)
    zc = p.collar_length / 2
    ins = Pos(top + 14, 0, zc) * Rot(Y=90) * (cyl(M3_INSERT_BODY_RADIUS, 0, M3_INSERT_LENGTH)
                                             - cyl(1.5, -0.1, M3_INSERT_LENGTH + 0.1))
    sc.shape('insert', 'insert', ins)
    sc.arrow((top + 30, 0, zc), (top + 3, 0, zc), r=1.0, head=4)
    # Thumb knob and its bolt, beside the collar: the bolt goes in shank
    # first from the top, and its head is pressed into the knob's pocket.
    ox, oy = 0.0, 45.0
    sc.shape('thumb-knob', 'thumb-knob', Pos(ox, oy, 0) * PARTS['thumb-knob'](p))
    lift = 22.0
    from parts.rotor import thumb_knob_floor
    seat = thumb_knob_floor()
    b = Pos(ox, oy, lift) * (cyl(M3_HEAD_RADIUS, seat, seat + M3_HEAD_HEIGHT) + cyl(M3_THREAD_RADIUS, seat - 20.0, seat))
    sc.shape('m3x20', 'bolt', b)
    sc.arrow((ox + 9, oy, seat + lift + 14), (ox + 9, oy, seat + 6), r=1.0, head=4)
    notes = [note((top + 14 + M3_INSERT_LENGTH, 0, zc), 'Heat-set insert, pressed in flush\nwith a soldering iron (the only\ninsert in the build)', dx=40, dy=-140),
             note((top, 0, zc), 'Collar: the hole in this flat face', dx=-300, dy=-90),
             note((ox, oy, seat + lift + 3), 'M3 x 20 in shank first, then heat-set\nthe head with the soldering iron', dx=70, dy=-60),
             note((ox, oy + 6, 15), 'Pocket is 0.4 mm undersize: the head\'s\nknurl locks into the melted PETG', dx=60, dy=70)]
    return sc.render('collar', 2, 'Collar insert and thumbscrew',
                     'Both are heat-set with the soldering iron. The thumbscrew is undone at every spool change',
                     camera=(220, -300, 140), look_at=(10, 20, 0), notes=notes)


def step_dial(p):
    asm = make_assembly(p, crank=False, table=False, dial=0.0)
    a = arm(p)
    sc = Scene()
    sc.ghost(get(asm, 'rear-plate'))
    sc.add(get(asm, 'dial-cam'), dx=24)
    sc.add(get(asm, 'dial-knob'), dx=-22)
    sc.add(get(asm, 'dial-bolt'), dx=-40)
    sc.arrow((p.x_drum[1] + 30, a.cam_y, a.cam_z + 16), (p.x_drum[1] + 4, a.cam_y, a.cam_z + 16), r=1.4)
    sc.arrow((-45, a.cam_y, a.cam_z - 18), (-18, a.cam_y, a.cam_z - 18), r=1.4)
    notes = [note((p.x_drum[0] + 24, a.cam_y, a.cam_z + 9), 'Dial cam: in from the INSIDE\n(the lobe stays between the plates)', dx=80, dy=60),
             note((-22 - 11, a.cam_y, a.cam_z + 16), 'Dial knob on the hex spigot:\npointer at the groove start,\nlug in the 300° groove', dx=-150, dy=60),
             note((-40 - 11, a.cam_y, a.cam_z), 'M3 x 10 cuts its own thread\nin the cam shaft', dx=-140, dy=190)]
    return sc.render('dial', 3, 'Fit the brake dial',
                     'Seen from the side: the rear plate is edge-on, inside face to the right',
                     camera=(-10, -520, 150), look_at=(0, -60, 95), notes=notes)


def step_drum(p):
    asm = make_assembly(p, crank=False, table=False, dial=0.0)
    sc = Scene()
    sc.ghost(*(get(asm, n) for n in ('rear-plate', 'dial-cam', 'dial-knob', 'dial-bolt')))
    ys, zs = p.axis
    sc.explode(get(asm, 'drum-ring'), 40)
    sc.explode(get(asm, 'clamp-nut'), 40)
    xc, yc = clamp_axis(p)
    notes = [note((p.x_drum[1] + 40, ys, zs - p.drum_r), 'Drum ring over the journal bore;\nits key tab will meet the\nsleeve\'s keyway at step 6', dx=90, dy=60),
             note((p.x_gap1 + 43, yc + 10, jaw_bottom(p) + 9), 'Clamp nut: its key sits IN the closed\npocket (floor and ceiling hold it)', dx=90, dy=40)]
    return sc.render('drum-and-nut', 4, 'Drum ring and clamp nut',
                     'Both just sit in place: the front plate traps them at the next step',
                     look_at=(20, -10, 25), notes=notes, **FRONT)


def step_front(p):
    asm = make_assembly(p, crank=False, table=False, dial=0.0)
    sc = Scene()
    sc.ghost(*(get(asm, n) for n in ('rear-plate', 'dial-cam', 'dial-knob', 'dial-bolt', 'drum-ring', 'clamp-nut')))
    sc.explode(get(asm, 'front-plate'), 45)
    bolts = [c for c in asm.components if c.name.startswith('joint-bolt') or c.name == 'anchor-bolt']
    for i, c in enumerate(bolts):
        sc.explode(c, 95, show_arrow=False)
    a = arm(p)
    ys, zs = p.axis
    y0, z0 = bolt_sites(p)[3]
    notes = [note((p.x_front + 45, (a.root_y + a.tip_y) / 2, a.top), 'The brake leaf (part of this plate)\nsits over the drum ring', dx=60, dy=-120),
             note((p.x_front + 95, y0, z0), '7 x M3 x 20 into the threads you cut:\nsnug, not hard (PETG strips first)', dx=60, dy=40),
             note((p.x_front + 45, ys, zs - 20), 'Check: the leaf moves freely and\nthe dial turns 0-300° and stops', dx=-440, dy=120)]
    return sc.render('front-plate', 5, 'Close up the stand',
                     'Front plate on, leaf over the drum, seven bolts through into the rear plate',
                     look_at=(50, -10, 25), notes=notes, **FRONT)


def _stand(asm):
    names = ['rear-plate', 'front-plate', 'clamp-nut', 'drum-ring', 'dial-cam', 'dial-knob', 'dial-bolt', 'anchor-bolt']
    return [get(asm, n) for n in names] + [c for c in asm.components if c.name.startswith('joint-bolt')]


def step_sleeve(p):
    asm = make_assembly(p, crank=False, table=False)
    sc = Scene()
    sc.ghost(*_stand(asm))
    ys, zs = p.axis
    sc.explode(get(asm, 'sleeve'), 70, lift=14)
    notes = [note((p.x_backstop + 70 - 30, ys, zs + p.journal_r), 'Turn the sleeve so its keyway lines up\nwith the drum ring\'s tab, then push it\nthrough both plates and the drum', dx=160, dy=-40),
             note((p.x_backstop + 70, ys, zs - p.flange_r), 'This flange is the spool backstop', dx=60, dy=70)]
    return sc.render('sleeve', 6, 'Sleeve: the bearing journal',
                     'It runs in round bores in both plates (0.3 mm clearance) and carries the drum ring',
                     look_at=(60, -40, 50), notes=notes, **FRONT)


def step_spindle(p):
    asm = make_assembly(p, crank=False, table=False)
    sc = Scene()
    sc.ghost(*_stand(asm), get(asm, 'sleeve'))
    ys, zs = p.axis
    dx = -130
    sc.explode(get(asm, 'spindle'), dx, lift=10)
    notes = [note((p.x_sleeve_end, ys, zs + p.journal_r), 'Into the sleeve\'s threaded tail,\nlong end first, from the drive side', dx=60, dy=-150),
             note((p.x_lug_rear + dx, ys - p.lug_span / 2, zs), 'Drive lugs stop in the slot\nacross the sleeve\'s tail', dx=-40, dy=120),
             note((p.x_stub_end + dx, ys, zs - 4), 'Drive stub (8 mm hex) stays\nbehind the stand', dx=-120, dy=-90)]
    return sc.render('spindle', 7, 'Spindle in from the back',
                     'Long end first through the sleeve; turn it until the lugs drop into the tail slot',
                     look_at=(-20, -40, 50), notes=notes, **REAR)


def step_capnut(p):
    asm = make_assembly(p, crank=False, table=False)
    sc = Scene()
    sc.ghost(*_stand(asm), get(asm, 'sleeve'), get(asm, 'spindle'))
    ys, zs = p.axis
    sc.explode(get(asm, 'cap-nut'), -35)
    notes = [note((p.x_cap_rear - 35, ys, zs - p.cap_r), 'Cap nut onto the sleeve\'s threaded tail,\nhand-tight until it seats on the sleeve end', dx=-120, dy=90),
             note((p.x_stub_end, ys, zs), 'Spin check: the stub turns freely,\nwith about 0.4 mm of end float', dx=-80, dy=-140)]
    return sc.render('cap-nut', 8, 'Cap nut: captures the spindle',
                     'The rotor is now complete: spindle, sleeve, drum and cap nut turn together',
                     look_at=(0, -40, 50), notes=notes, **REAR)


def step_clamp(p):
    asm = make_assembly(p, crank=False, table=True, load='printed')
    sc = Scene()
    sc.ghost(*_stand(asm), get(asm, 'sleeve'), get(asm, 'spindle'), get(asm, 'cap-nut'))
    sc.add(get(asm, 'table'))
    sc.add(get(asm, 'clamp-screw'), dz=-40)
    xc, yc = clamp_axis(p)
    sc.arrow((xc, yc + 26, jaw_bottom(p) - 60), (xc, yc + 26, jaw_bottom(p) - 10))
    notes = [note((xc, yc, jaw_bottom(p) - 45), 'Clamp screw up through the nut:\nhand-tight on the table underside', dx=90, dy=40),
             note((0, 0, 0), 'Hook the stand over a table edge\n10-45 mm thick; the spindle hangs\nbeyond the edge', dx=-470, dy=-120)]
    return sc.render('clamp', 9, 'Clamp it to a table edge',
                     'Beyond the edge, a drill handle hangs down freely and big spools clear the table',
                     camera=(500, -320, 160), look_at=(30, 0, 0), notes=notes)


def _rotor(asm):
    return [get(asm, n) for n in ('sleeve', 'spindle', 'cap-nut')]


def step_printed_spool(p):
    asm = make_assembly(p, crank=True, table=False, load='printed', theta=0.0)
    sc = Scene()
    sc.ghost(*_stand(asm), *_rotor(asm))
    ys, zs = p.axis
    R = p.spool_flange_d / 2
    sc.explode(get(asm, 'spool-core'), 40, z=zs + R + 8)
    sc.explode(get(asm, 'spool-cap'), 75, z=zs + R + 20)
    sc.explode(get(asm, 'collar'), 105, z=zs + R + 32)
    for n in ('thumb-knob', 'thumbscrew'):
        sc.explode(get(asm, n), 105, show_arrow=False)
    sc.explode(get(asm, 'crank-arm'), -40)
    R = p.spool_flange_d / 2
    notes = [note((p.x_backstop + 75 + p.spool_flange_t + p.spool_width, ys, zs + R), 'Screw the cap onto the barrel\n(two turns). Tie or tape the line\nthrough the flange hole first', dx=40, dy=-140),
             note((p.x_backstop + 40, ys, zs - R), 'Spool core slides onto the hex,\nflange against the backstop', dx=-250, dy=110),
             note((p.x_backstop + 145, ys, zs - 30), 'Collar: push it up to the spool,\ntighten the thumbscrew on a flat', dx=40, dy=90),
             note((p.x_cap_rear - 35, ys, zs + p.crank_radius), 'Crank on the 8 mm hex stub\n(or chuck the stub in a drill)', dx=-300, dy=-90)]
    return sc.render('printed-spool', 10, 'Load a printed spool (stripping a reel)',
                     'Dial at 0 (free spin). Drill: lowest clutch, slow, and stop before the line end',
                     look_at=(60, -40, 50), notes=notes, **FRONT)


def step_shop_spool(p):
    spool = SHOP_SPOOLS['spool-16mm']
    asm = make_assembly(p, crank=False, table=False, load='commercial', commercial=spool, dial=150.0)
    sc = Scene()
    sc.ghost(*_stand(asm), *_rotor(asm))
    ys, zs = p.axis
    R = spool.flange_d / 2
    sc.explode(get(asm, 'cone-rear'), 25, z=zs + R + 8)
    sc.explode(get(asm, 'filler-spool'), 55, z=zs + R + 20)
    sc.explode(get(asm, 'line'), 55, show_arrow=False)
    sc.explode(get(asm, 'cone-front'), 85, z=zs + R + 32)
    sc.explode(get(asm, 'collar'), 110, z=zs + R + 44)
    for n in ('thumb-knob', 'thumbscrew'):
        sc.explode(get(asm, n), 110, show_arrow=False)
    notes = [note((p.x_backstop + 25 + 12, ys, zs + 20), 'Cone, point toward the spool', dx=-280, dy=-130),
             note((p.x_backstop + 140, ys, zs + 20), 'Second cone, point into the bore', dx=60, dy=-150),
             note((p.x_backstop + 190, ys, zs - 30), 'Collar: push FIRMLY, then tighten.\nThe spool is driven by cone friction', dx=40, dy=80),
             note((p.x_backstop + 95, ys, zs - spool.flange_d / 2), 'Bores 11.5-57 mm: two cones.\nBores 9.5-11 mm: no cones,\nthe spool sits on the bare hex', dx=-330, dy=60)]
    return sc.render('shop-spool', 11, 'Or a shop spool (filling a reel)',
                     'The cones wedge into the bore from both sides and centre the spool to about 0.15 mm',
                     look_at=(70, -40, 50), notes=notes, **FRONT)


def step_dial_use(p):
    asm = make_assembly(p, crank=False, table=True, load='commercial', dial=150.0)
    a = arm(p)
    sc = Scene()
    for c in asm.components:
        sc.add(c, part=GHOST if c.part_name not in ('dial-knob', 'dial-cam', 'filler-spool', 'line', 'table') else None)
    notes = [note((-11.2, a.cam_y, a.cam_z), 'Brake dial (rear of the stand):\n0-95°  free spin: stripping with a drill\n~150°  2 N: mono / fluorocarbon\n~220°  5 N: braid\n300°  8 N: heavy braid / lock for face feed', dx=-520, dy=-260),
             note((p.x_backstop + 30, p.axis[0], p.axis[1] + 46), 'Set it by feel: pull the line and turn\nthe dial up until the pull feels right.\nWind 10-20 turns, drop the slack: if the\nline twists, flip the spool', dx=120, dy=-200)]
    return sc.render('drag', 12, 'Set the drag and fill your reel',
                     'Tensions are for a full spool at nominal friction; they rise as the spool empties',
                     camera=(-360, -380, 260), look_at=(10, -20, 40), notes=notes)


def step_level_wind(p):
    from parts.guide import rail_axis
    asm = make_assembly(p, crank=True, table=False, load='printed', guide=True, theta=90.0)
    sc = Scene()
    sc.ghost(*_stand(asm), *_rotor(asm), get(asm, 'spool-core'), get(asm, 'spool-cap'), get(asm, 'crank-arm'))
    ys, zs = p.axis
    ry, rz = rail_axis(p)
    sc.explode(get(asm, 'guide-bracket'), 30, z=rz + 22)
    for c in asm.components:
        if c.name.startswith('guide-bolt'):
            sc.explode(c, 60, show_arrow=False)
    sc.explode(get(asm, 'guide-rail'), -45, z=rz + 30)
    notes = [note((p.x_front + 34, 3.0, 85.0), 'Bracket: 2 x M3 x 10 into the\nbrake-anchor block (pilots are there)', dx=-420, dy=40),
             note((p.x_front - 45, ry, rz + 4), 'Twin-bar rail: slide it in from BEHIND\nthe bracket until its lip stops it', dx=80, dy=60)]
    return sc.render('level-wind', 13, 'Level-wind guide: bracket and rail',
                     'For keeping line on a printed spool. The bars reach out over the spool',
                     look_at=(70, -40, 80), notes=notes, **FRONT)


def step_slider(p):
    """Close-up: cam sleeve 30 mm short of home, slider set on the bar tips
    (release zone). Pushing the cam home carries the slider back, where its
    lips hook under the bars."""
    from parts.guide import bar_ys, cam_length, guide_slider, pin_release, pin_x, rail_axis, x_cam, x_release
    asm = make_assembly(p, crank=False, table=False, load='printed', guide=True, theta=90.0)
    sc = Scene()
    sc.ghost(get(asm, 'spool-core'), get(asm, 'spool-cap'), get(asm, 'spindle'), get(asm, 'guide-bracket'))
    sc.add(get(asm, 'guide-rail'))
    ys, zs = p.axis
    ry, rz = rail_axis(p)
    xp = float(pin_x(p, 90.0))
    d = pin_release(p) - xp
    sc.explode(get(asm, 'cam-sleeve'), d, show_arrow=False)
    xf = x_cam(p) + d + cam_length(p)
    sc.arrow((xf + 4, ys - p.cam_r - 8, zs - 6), (xf + 4 - d, ys - p.cam_r - 8, zs - 6), r=2.0, head=8)
    xr = pin_release(p)
    sc.add(Component('guide-slider', 'guide-slider', guide_slider(p, xr)), dz=30)
    sc.arrow((xr - 8, ry, rz + 62), (xr - 8, ry, rz + 36), r=1.6, head=6)
    by0 = bar_ys(p)[0]
    notes = [note((x_release(p) + 7, by0 - 2.8, rz + 2), 'Release zone: the bar tips are\nshaved on the outside', dx=-330, dy=-60),
             note((xr + 6, by0 - 4, rz + 30 - 2), 'Lips: they hook under the bars\nonce the slider is back off the tips', dx=60, dy=-130),
             note((x_cam(p) + d + cam_length(p) / 2, ys, zs - p.cam_r), '1. Cam sleeve on the hex, 30 mm short;\n2. slider on the tips, cone in the groove;\n3. push the cam sleeve home: it carries\n    the slider back along the bars', dx=40, dy=60),
             note((x_cam(p) - 30, ys, zs + 40), 'Printed spool', dx=-200, dy=60)]
    return sc.render('slider', 14, 'Level-wind guide: cam sleeve and slider',
                     'Thread the line through the eyelet first. To swap spools: collar off, cam sleeve forward 30 mm, lift the slider off the tips',
                     camera=(320, -420, 260), look_at=(95, -45, 90), notes=notes)


STEPS = [step_parts, step_tap, step_collar, step_dial, step_drum, step_front, step_sleeve, step_spindle,
         step_capnut, step_clamp, step_printed_spool, step_shop_spool, step_dial_use, step_level_wind, step_slider]


def render(only=None):
    p = SpoolerParams()
    for i, fn in enumerate(STEPS):
        if only is None or i in only:
            fn(p)


if __name__ == '__main__':
    render([int(a) for a in sys.argv[1:]] or None)
