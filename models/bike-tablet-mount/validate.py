"""Check fits, retention, removal, loads and printability."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import json
from math import cos, pi, radians, sin
import os

from build123d import Box, Pos, Rot
import trimesh

from assembly import (bolts, gate_lean, gate_tilt, handlebar, make, phone, stem, tablet)
from build import PARTS
from params import *
from parts import bar_mount, hook_bar, phone_cradle, box, stem_gate, tablet_cradle, thumb_screw, tray
from cad_printability import analyse

E_PETG = 2000.0                 # MPa, printed, conservative
G = 9.81


def require(ok, message):
    if not ok:
        raise ValueError(message)


def overlap(a, b):
    common = a & b
    return 0.0 if common is None else getattr(common, 'volume', 0.0) or 0.0


def clear(a, b, message, limit=0.05):
    volume = overlap(a, b)
    require(volume <= limit, f'{message}: {volume:.2f} mm3 overlap')


def blocked(a, b, message):
    require(overlap(a, b) > 1.0, message)


def check_interference():
    for side in (-1, 1):
        parts = make(side).components
        for a, b in combinations(parts, 2):
            if 'M3 bolt' in (a.part_name, b.part_name) or {a.name, b.name} == {'bar', 'stem'}:
                continue
            clear(a.shape, b.shape, f'phone side {side}: {a.name} / {b.name}')


def check_bolts():
    """Heads and shanks sit free above; only the threads bite into the lower part."""
    mount, cradle = bar_mount(), tray(tablet_cradle())
    phone_part, screen = tray(phone_cradle()), tray(tablet())
    for i, screw in enumerate(bolts()):
        clear(screw, cradle, f'bolt {i} in its clearance hole')
        clear(screw, screen, f'bolt {i} head under the tablet')
        bite = overlap(screw, mount if i < 4 else phone_part)
        length = bite / (pi * (THREAD_R**2 - TAP_R**2))
        require(length >= 7.5, f'bolt {i}: only {length:.1f} mm of thread')
    # Every other position: full thread, and the cradles clear the mount.
    for reach in REACHES:
        shift = Pos(Y=reach - REACH)
        clear(shift * cradle, mount, f'cradle at +{reach:.0f}')
        clear(shift * phone_part, mount, f'phone cradle at +{reach:.0f}')
        for i, screw in enumerate(bolts()[:4]):
            length = overlap(shift * screw, mount) / (pi * (THREAD_R**2 - TAP_R**2))
            require(length >= 7.5, f'bolt {i} at +{reach:.0f}: only {length:.1f} mm of thread')


def unscrewed(turns, side=1):
    return (Pos(side * SCREW_X, -turns * THREAD_PITCH, SCREW_Z) * Rot(Y=-360 * turns)
            * Pos(-side * SCREW_X, 0, -SCREW_Z) * thumb_screw(side))


def check_screws():
    """Screws turn freely through the gate, hold once tight, and clear the stem."""
    mount, gate, pad = bar_mount(), stem_gate(GATE_PADS['mid']), GATE_PADS['mid']
    for side in (-1, 1):
        for turns in (0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 6, 7):
            screw = unscrewed(turns, side)
            for name, other in (('mount', mount), ('gate', gate), ('stem', stem(gate_lean(pad)))):
                clear(screw, other, f'screw {side} backed off {turns} turns: {name}')
        for turns in (0, 1, 2):         # still captive two turns loose
            blocked(mount, Pos(Y=-1) * unscrewed(turns, side), f'thread must hold {turns} turns loose')
        # The knob must reach the gate before the shank or tip bottoms in the mount.
        clear(mount, unscrewed(-0.2, side), 'screw must have travel left to clamp')
        blocked(gate, unscrewed(-0.2, side), 'knob must clamp the gate')


def check_gate():
    """Each gate seats flat under the stem and hangs on both screws."""
    mount, screws, angles = bar_mount(), [thumb_screw(s) for s in (-1, 1)], {}
    for size, pad in GATE_PADS.items():
        what, gate, lean = f'{size} gate', stem_gate(pad), gate_lean(pad)
        clear(mount, gate, what)
        clear(gate, stem(lean), f'{what} touching the stem')
        clear(mount, stem(lean), f'{what}: mount against the stem')
        blocked(gate, stem(lean - 0.5), f'{what}: stem must stop the front dropping')
        blocked(mount, Pos(Y=0.1) * gate, f'{what}: must clamp against the mount')
        for screw in screws:
            clear(gate, screw, f'{what} on its screws')
            blocked(screw, Pos(Z=-0.5) * gate, f'{what}: screws must carry the gate')
        angles[size] = round(gate_tilt(pad), 1)
    return angles


def check_gate_motion():
    """Raise the front and swing the gate up on the left screw, loosened a quarter turn."""
    mount, bar, hinge = bar_mount(), handlebar(), unscrewed(0.25, -1)
    for size, pad in GATE_PADS.items():
        raised = stem(gate_lean(pad) + 5)
        for swing in (90, 75, 60, 50, 40, 30, 25, 20, 15, 12, 9, 6, 3, 0):
            gate = Pos(Y=-0.4) * stem_gate(pad, swing)
            for name, other in (('mount', mount), ('stem', raised), ('hinge screw', hinge)):
                clear(gate, other, f'{size} gate at {swing} degrees: {name}')
        blocked(mount, Pos(Y=-0.4) * stem_gate(pad, -1), f'{size}: lip must stop the gate in line')
        for lift in (0, 5, 15, 30, 50):
            hanging = Pos(Z=lift) * stem_gate(pad, 90)
            for part in (hanging, Pos(Z=lift) * hinge):
                clear(part, bar, f'{size} gate lifting {lift} mm past the bar')
                clear(part, raised, f'{size} gate lifting {lift} mm past the stem')


def check_bar():
    mount, bar = bar_mount(), handlebar()
    for lift in (0, 5, 15, 30, 50):
        clear(Pos(Z=lift) * mount, bar, f'hooks lifting {lift} mm')
        clear(Pos(Z=lift) * mount, stem(20), f'mount passing the stem at {lift} mm')
    for y in (-1, 1):
        blocked(Pos(Y=y) * mount, bar, 'hooks must locate the bar')
    blocked(Pos(Z=-1) * mount, bar, 'hooks must rest on the bar')
    # Weight pulls the hooks toward the rider and down; the short lip must resist it.
    for tilt in (18, 30, 43):
        pull = Pos(0, -sin(radians(tilt)), -cos(radians(tilt)))
        blocked(pull * mount, bar, f'hooks must sit on the bar at {tilt} degrees')


def check_cable():
    """Brake housing space: in front of the bar, and under the arms and cradles."""
    fixed = make(devices=False, bike=False)
    in_front = box(-60, 60, BAR_D / 2 + 0.3, 60, -40, LIP_Z - 0.1)
    ahead = box(-60, 60, LIP_Y + 10.1, 60, -40, TOP_Z - DECK_T - 0.1)
    faceplate = box(-STEM_GAP / 2 + 0.1, STEM_GAP / 2 - 0.1, 20, DECK_Y0 - 0.1, -40, TOP_Z - 0.1)
    for part in fixed.components:
        for zone in (in_front, ahead, faceplate):
            clear(part.shape, zone, f'{part.name} in the brake cable space')


def check_tablet():
    cradle, slab = tablet_cradle(), tablet()
    for move in ((1.5, 0, 0), (-1.5, 0, 0), (0, 1, 0), (0, -0.5, 0), (0, 0, 1), (0, 0, -0.5)):
        blocked(cradle, Pos(*move) * slab, f'cradle must hold the tablet against {move}')
    # Even bounced hard against the open catch, the foot lips still overlap.
    require(HOOK_FIT < LIP - 1, 'foot lips must stay engaged at the catch')
    # Entry: catch pulled back, foot under the lips, then swing down.
    bar_zone = Pos(0, 175, 0) * Box(2 * LEAF_X0 + 1, 30, 60)
    opened = (cradle - bar_zone) + hook_bar(HOOK_TRAVEL)
    for angle in (0, 1, 2, 4, 6, 8):
        # Tilting rolls the front edge back, so the tablet rides up off the foot.
        rise = TABLET[2] * sin(radians(angle)) + 0.02
        clear(opened, Pos(Y=rise) * Rot(X=angle) * slab, f'tablet swing at {angle} degrees', 1.0)


def check_phone():
    for side in (-1, 1):
        cradle, body = phone_cradle(side), phone(side)
        clear(cradle, body, 'phone in its pocket')
        for move in ((2, 0, 0), (-2, 0, 0), (0, -0.5, 0), (0, 0, -0.5)):
            blocked(cradle, Pos(*move) * body, f'cradle must hold the phone against {move}')
        clear(cradle, Pos(Z=3) * body, 'phone lifting off the plate')
        for lift in (10, 40, 80):
            clear(cradle, Pos(Y=lift) * body, f'phone lifting out by {lift} mm')


def loads():
    density = 1.27e-6           # kg/mm3 PETG, solid: an upper bound
    pad, position = GATE_PADS['mid'], GATE_Y
    tilt = radians(gate_tilt(pad))
    items = [(bar_mount(), None), (tray(tablet_cradle()), None), (tray(phone_cradle()), None),
             (tray(tablet()), TABLET_MASS), (tray(phone()), PHONE_MASS)]
    mass = pitch = roll = 0.0
    for shape, known in items:
        m, c = known or shape.volume * density, shape.center()
        mass += m
        pitch += m * G * (c.Y * cos(tilt) - c.Z * sin(tilt)) / 1000
        roll += m * G * c.X / 1000
    # Worst case: the furthest position.
    pitch += mass * G * (REACHES[-1] - REACH) * cos(tilt) / 1000
    require(pitch > 0.3, 'weight must hold the gate against the stem')
    # A firm 20 N press at the tablet's top edge, on top of the weight.
    pressed = pitch + 20 * (FIRST_Y + REACHES[-1] + TABLET[1]) / 1000
    crown = 2 * HOOK_W * (TOP_Z - BORE_R)**2 / 6
    # Each side takes half. If the screws work a turn loose, their roots carry it in bending.
    half = 500 * pressed / position
    screw_stress = half * (GATE_T / 2 + THREAD_PITCH) / (pi * THREAD_ROOT**3 / 4)
    require(screw_stress < 10, f'screw stress {screw_stress:.1f} MPa across its layers')
    stress = 1000 * pressed / crown
    # Droop at the tablet's top edge from the arm bending between the bar and the
    # cradle's lower bolts, treated as one section with the full moment along it.
    rails = 2 * (DECK_HALF_X - 18)
    arm = FIRST_Y + REACHES[-1] + DECK_BOLT_V[0]
    slope = 1000 * arm / (E_PETG * rails * DECK_T**3 / 12)
    droop = [m * slope * (FIRST_Y + REACHES[-1] + TABLET[1]) for m in (pitch, pressed)]
    stress = max(stress, 1000 * pressed / (rails * DECK_T**2 / 6))
    require(stress < 20, f'bending stress {stress:.1f} MPa')

    span = LEAF_X1 - LEAF_X0
    catch_force = 2 * E_PETG * PLATE_T * LEAF_T**3 * HOOK_TRAVEL / span**3
    catch_strain = 3 * LEAF_T * HOOK_TRAVEL / span**2
    require(catch_strain < 0.01, 'spring strain too high')
    # The stem presses mid-span; the two screws carry the ends.
    span = 2 * SCREW_X
    bar_stress = 1000 * pressed / position * span / 4 / (GATE_T * BAR_H**2 / 6)
    require(bar_stress < 20, f'crossbar stress {bar_stress:.1f} MPa')
    return {'mass_kg': round(mass, 2), 'tilt_deg': round(gate_tilt(pad), 1),
            'pitch_moment_Nm': round(pitch, 2), 'side_imbalance_Nm': round(roll, 3),
            'gate_force_N': round(1000 * pitch / position, 1),
            'gate_force_pressed_N': round(1000 * pressed / position, 1),
            'mount_stress_pressed_MPa': round(stress, 1),
            'droop_mm': round(droop[0], 1), 'droop_pressed_mm': round(droop[1], 1),
            'screw_stress_loose_MPa': round(screw_stress, 1),
            'crossbar_stress_pressed_MPa': round(bar_stress, 1),
            'catch_release_N': round(catch_force, 1),
            'catch_strain_pct': round(100 * catch_strain, 2)}


def check_mesh(name):
    mesh = trimesh.load_mesh(BUILD / f'{name}.stl', process=True)
    require(mesh.is_volume and mesh.body_count == 1, f'{name}: not one watertight solid')
    require(abs(mesh.bounds[0, 2]) < 0.001 and max(mesh.extents[:2]) <= BED, f'{name}: bed fit')
    r = analyse(mesh)
    result = {'size_mm': mesh.extents.round(1).tolist(), 'islands': len(r.islands),
              'bridge_mm': round(r.max_bridge_mm, 1),
              'cantilever_mm': round(r.max_cantilever_mm, 1)}
    detail = {k: r.summary()[k][:3] for k in ('island_detail', 'worst_bridges', 'worst_cantilevers')}
    require(not r.islands and r.max_bridge_mm <= 8 and r.max_cantilever_mm <= 2.5,
            f'{name}: needs support: {result} {detail}')
    return result


CHECKS = (check_interference, check_bolts, check_screws, check_gate, check_gate_motion, check_bar,
          check_cable, check_tablet, check_phone, loads)


def main():
    """Checks are independent, so run them side by side and report every failure."""
    failures, results = [], {}
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        jobs = {f.__name__: pool.submit(f) for f in CHECKS}
        jobs |= {name: pool.submit(check_mesh, name) for name in PARTS}
        for name, job in jobs.items():
            try:
                results[name] = job.result()
                print(f'ok    {name} {results[name] or ""}')
            except Exception as error:
                failures.append(name)
                print(f'FAIL  {name}: {error}')
    if failures:
        raise SystemExit(f'{len(failures)} checks failed: {", ".join(failures)}')
    report = {'loads': results['loads'], 'tilt_deg': results['check_gate'],
              'prints': {name: results[name] for name in PARTS}}
    out = BUILD / 'reports'
    out.mkdir(exist_ok=True)
    (out / 'assembly-check.json').write_text(json.dumps(report, indent=2) + '\n')
    print('All checks passed')


if __name__ == '__main__':
    main()
