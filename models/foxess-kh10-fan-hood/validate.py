"""Interference, rain-angle, printability and airflow-area checks."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from math import atan2, degrees

import trimesh
from build123d import Pos

import paths
from airflow import AMBIENT, FAN_PAIR, MOUNT_GAP, rise, solve
from assembly import make_assembly
from cad_printability import analyse
from params import *
from parts import box
from parts import PARTS

failures = []


def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)
    if not ok:
        failures.append(name)


def print_report(name):
    mesh = trimesh.load(paths.BUILD / f'{name}.stl')
    return mesh.is_watertight, analyse(mesh)


if __name__ == '__main__':
    items = make_assembly(height=60, with_inverter=False).components
    clashes = []
    for a, b in combinations(items, 2):
        p, q = a.shape.bounding_box(), b.shape.bounding_box()
        if all(getattr(p.min, k) < getattr(q.max, k) - .01 and getattr(q.min, k) < getattr(p.max, k) - .01
               for k in 'XYZ'):
            hit = a.shape & b.shape
            v = sum(s.volume for s in hit.solids()) if hit else 0
            if v > 0.05:
                clashes.append(f'{a.name}/{b.name} {v:.1f} mm3')
    check('no parts collide', not clashes, clashes or f'{len(items)} components')

    house = next(c.shape for c in items if c.name == 'hood')
    stuck = 0
    for slide in (5, 30, 70, 115):
        for x in (-FAN_X, FAN_X):
            hit = house & box(x - 60, x + 60, slide, slide + FAN, -FAN_T, 0)
            stuck += sum(s.volume for s in hit.solids()) if hit else 0
    check('fans slide in from the front', stuck < .05, f'{stuck:.2f} mm3 interference')

    # The cover must come straight in from the front, once the fans are home
    lid = next(c.shape for c in items if c.name == 'front-cover')
    rub = 0
    for slide in (1, 5, 12, 25):
        hit = house & (Pos(0, -slide, -TONGUE_H - 0.6) * lid)
        rub += sum(s.volume for s in hit.solids()) if hit else 0
    check('front cover slides in, then lifts into its groove', rub < .05, f'{rub:.2f} mm3 interference')

    foot = [roof_z(RIDGE_D[0] + (RIDGE_D[1] - RIDGE_D[0]) * i / 8) for i in range(9)]
    fall = min(a - b for a, b in zip(foot, foot[1:]))
    length = ((END + WALL) ** 2 + (RIDGE_D[1] - RIDGE_D[0]) ** 2) ** .5
    behind = (sum(RIDGE_D) / 2 + RIDGE_H - BACK) / (LIP[0] - BACK)
    check('roof ridge drains outwards', fall > 0,
          f'falls {foot[0] - foot[-1]:.1f} mm over {length:.0f} mm to each end; catches {behind:.0%} of roof area')

    # A straight ray slips between blades only if flatter than this
    drop = LOUVRE_DROP + LOUVRE_T
    flat = degrees(atan2(LOUVRE_PITCH - drop, LOUVRE_D[1] - LOUVRE_D[0]))
    check('louvre rain angle', flat < 20,
          f'falling rain steeper than {flat:.0f} deg from horizontal has no straight path in')

    # Thermal estimate (airflow.py): hooded fans against a bare heatsink
    for bare in (45.0, 55.0):
        watts = solve(AMBIENT + bare)[0]
        on = rise(watts, gap=MOUNT_GAP, fan=FAN_PAIR)[0]
        down = rise(watts, down=True, gap=MOUNT_GAP, fan=FAN_PAIR)[0]
        off = [rise(watts, gap=MOUNT_GAP, k_stop=k)[0] for k in (3, 6, 12)]
        check(f'heatsink rise, bare {bare:.0f} C', max(on, down) < 0.5 * bare and off[-1] < bare + 10,
              f'blowing up {on:.0f} C, down {down:.0f} C; fans stopped {off[0]:.0f}/{off[1]:.0f}/{off[2]:.0f} C '
              'for low/mid/high fan resistance (estimate)')

    with ProcessPoolExecutor(2) as pool:
        for name, (tight, r) in zip(PARTS, pool.map(print_report, PARTS)):
            check(f'{name} print', tight and not r.islands and r.max_cantilever_mm < 3
                  and r.max_bridge_mm < 30,
                  f'watertight={tight} islands={len(r.islands)} '
                  f'cantilever={r.max_cantilever_mm:.1f} bridge={r.max_bridge_mm:.1f} mm')
    if failures:
        raise SystemExit(f'failed: {failures}')
