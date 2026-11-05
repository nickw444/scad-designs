"""Check the vent assembly, fit clearances, fixings, sight-blocking and exports.

Run ``build.py`` first (the STL checks read its exports). ``--set`` overrides
apply to both, e.g. ``validate.py --set door_thickness_max=40``. Every check
that depends on the door runs at the thinnest, installed and thickest door.
"""
from __future__ import annotations

import argparse
import json
from itertools import combinations

import numpy as np
import trimesh
from build123d import Compound, Pos, Sphere

import aero
import airflow
import paths
from assembly import bolt, door_dummy
from build import PREFIX
from cad_geometry import cylinder
from cad_printability import analyse as analyse_print
from fasteners import M3_CLEARANCE_RADIUS
from params import VentParams
from parts import LOUVRE, TRIM, part_builders, print_pose
from parts.louvre import blades as louvre_blades

EPS = 1e-3
MAX_BRIDGE = 40.0       # mm, anchored both ends (blade fronts between guard bars)
MAX_CANTILEVER = 2.0    # mm beyond a 45 degree overhang (counterbore steps)


def check(condition, description):
    if not condition:
        raise AssertionError(description)


def overlap(a, b) -> float:
    common = a & b
    return 0.0 if common is None else common.volume


def to_mesh(shape) -> trimesh.Trimesh:
    vertices, triangles = shape.tessellate(0.05, 0.2)
    return trimesh.Trimesh(np.array([(v.X, v.Y, v.Z) for v in vertices]),
                           np.array(triangles), process=True)


def measure_min_z(shape, x, half_width):
    """Lowest Z of a part within a thin slab at the bore's mid-height."""
    probe = cylinder(x, 0, max(half_width - 0.3, 0.2), -200, 200)
    return (shape & probe).bounding_box().min.Z


def sight_test(p: VentParams, louvres) -> dict:
    """Rays straight through the door from the room must all hit the louvre."""
    mesh = trimesh.util.concatenate([to_mesh(s) for s in louvres])
    bw, bh = p.bore
    xs = np.arange(-bw / 2 + 0.5, bw / 2 - 0.5, 1.7)
    ys = np.arange(-bh / 2 + 0.5, bh / 2 - 0.5, 0.37)
    gx, gy = np.meshgrid(xs, ys)
    origins = np.column_stack((gx.ravel(), gy.ravel(), np.full(gx.size, p.face_z - 20)))
    direction = np.tile((0.0, 0.0, 1.0), (len(origins), 1))
    hits = mesh.ray.intersects_any(origins, direction)
    # Same test inclined 15 degrees down into the door, as seen by a standing viewer.
    sign = 1 if p.louvre_angle > 0 else -1
    tilted = np.tile((0.0, -sign * np.sin(np.radians(15)), np.cos(np.radians(15))),
                     (len(origins), 1))
    tilted_hits = mesh.ray.intersects_any(origins + (0, sign * 6, 0), tilted)
    return {'rays': int(len(origins)), 'straight_through': int((~hits).sum()),
            'through_at_15deg': int((~tilted_hits).sum())}


def print_check(name, posed, *, pixel=0.1) -> dict:
    """Layer-by-layer support analysis of a part in its print pose."""
    result = analyse_print(to_mesh(posed), pixel=pixel)
    check(not result.islands, f'{name}: {len(result.islands)} floating island(s) need support')
    check(result.max_cantilever_mm <= MAX_CANTILEVER,
          f'{name}: {result.max_cantilever_mm:.1f} mm unsupported cantilever')
    check(result.max_bridge_mm <= MAX_BRIDGE,
          f'{name}: {result.max_bridge_mm:.1f} mm bridge exceeds {MAX_BRIDGE:g} mm')
    summary = result.summary()
    return {k: summary[k] for k in ('layers', 'islands', 'bridge_regions', 'max_bridge_span_mm',
                                    'bridge_area_mm2', 'cantilever_regions', 'max_cantilever_mm')}


def run(p: VentParams, *, check_exports=True, sweep=True) -> dict:
    report: dict = {'parameters': {k: v for k, v in vars(p).items()
                                   if not k.startswith('_') and k not in
                                   ('mullion_xs', 'bolt_positions')}}
    builders = part_builders(p)
    parts = {name: make() for name, (_, make) in builders.items()}
    families = {name: fam for name, (fam, _) in builders.items()}
    louvres = [s for n, s in parts.items() if families[n] == LOUVRE]
    trims = [s for n, s in parts.items() if families[n] == TRIM]
    louvre, trim = Compound(children=louvres), Compound(children=trims)

    # Solids, print envelope, overhangs ------------------------------------
    for name, shape in parts.items():
        check(shape.is_valid and len(shape.solids()) == 1, f'{name}: not one valid solid')
        posed = print_pose(families[name], shape, p)
        box = posed.bounding_box()
        check(max(box.size.X, box.size.Y) <= p.usable_bed + EPS, f'{name}: exceeds usable print bed')
        check(abs(box.min.Z) < EPS, f'{name}: print pose not on the bed')
        report.setdefault('parts', {})[name] = {
            'size_mm': [round(box.size.X, 2), round(box.size.Y, 2), round(box.size.Z, 2)],
            'volume_cm3': round(shape.volume / 1000, 2),
            'print': print_check(name, posed, pixel=0.1 if check_exports else 0.15)}

    # Interference within the parts themselves -----------------------------------
    for (na, a), (nb, b) in combinations(parts.items(), 2):
        check(overlap(a, b) < EPS, f'{na}/{nb} overlap')

    # Sleeve fits the cut with play; flange covers the cut edge ----------------
    door = door_dummy(p)
    margin = p.cut_clearance - 0.05
    for dx, dy in ((margin, 0), (-margin, 0), (0, margin), (0, -margin)):
        check(overlap(Pos(dx, dy, 0) * louvre, door) < EPS,
              f'sleeve binds in the cut when shifted ({dx:+.2f}, {dy:+.2f})')
    check(p.flange_overlap - p.cut_clearance >= 8.0,
          'flange must still cover 8 mm of door with the sleeve pushed to one side')
    check(p.cutout_corner_radius <= p.sleeve_outer_radius,
          'sleeve corners are sharper than the cut corners')
    sleeve_top = max(s.bounding_box().max.Z for s in louvres)
    check(abs(sleeve_top - p.sleeve_end_z) < EPS, 'sleeve end not at the expected Z')

    # Door range: the same printed parts, with the trim seated on each door ----
    hole_bottom = p.boss_top_z - p.bolt_hole_depth
    doors = {}
    for t in sorted({p.door_thickness_min, p.door_thickness, p.door_thickness_max}):
        q = p.with_(door_thickness=t)
        shift = Pos(0, 0, t - p.door_thickness)
        trim_t = shift * trim
        door_t = door_dummy(q)
        for name, shape in parts.items():
            placed = shift * shape if families[name] == TRIM else shape
            check(overlap(placed, door_t) < EPS, f'{name} overlaps a {t:g} mm door')
        check(overlap(trim_t, louvre) < EPS, f'trim collides with the louvre on a {t:g} mm door')
        trim_back = trim_t.bounding_box().min.Z + p.lip_height
        check(abs(trim_back - t) < EPS, f'trim does not seat on a {t:g} mm door')
        gap = t - p.sleeve_end_z
        check(gap >= p.min_clamp_gap - EPS, f'sleeve bottoms on the trim on a {t:g} mm door')
        lip_overlap = p.sleeve_end_z - (t - p.lip_height)
        check(lip_overlap >= p.lip_engagement - EPS,
              f'lip overlaps the sleeve only {lip_overlap:.1f} mm on a {t:g} mm door')
        check(overlap(Pos(p.lip_clearance + 0.15, 0, 0) * trim_t, louvre) > 0.1,
              f'lip does not locate the trim on a {t:g} mm door')
        for x, y in p.bolt_positions:
            b = bolt(q, x, y)
            if p.fixing == 'tap':        # the bolt cuts its thread in the tap zone
                b = b - cylinder(x, y, 2.0, p.boss_top_z - p.thread_zone_depth - 0.01,
                                 p.boss_top_z + 0.01)
            check(overlap(b, louvre) < EPS and overlap(b, trim_t) < EPS,
                  f'bolt at ({x:.1f}, {y:.1f}) clashes on a {t:g} mm door')
            check(b.bounding_box().min.Z >= hole_bottom + 0.5,
                  f'bolt bottoms out on a {t:g} mm door')
        thread = min(q.bolt_penetration, p.thread_length)
        check(thread >= p.min_thread_engagement,
              f'only {thread:.1f} mm of thread on a {t:g} mm door')
        doors[f'{t:g} mm'] = {'clamp_gap_mm': round(gap, 2),
                              'lip_overlap_mm': round(lip_overlap, 2),
                              'bolt_past_boss_top_mm': round(q.bolt_penetration, 2),
                              'thread_engaged_mm': round(thread, 2)}

    # Trim lip locates in the bore ---------------------------------------------
    for dx, dy in ((p.lip_clearance + 0.15, 0), (0, p.lip_clearance + 0.15)):
        check(overlap(Pos(dx, dy, 0) * trim, louvre) > 0.1,
              f'lip fails to locate trim at offset ({dx}, {dy})')

    # Louvre halves: tongue/groove ---------------------------------------------
    if p.is_split:
        groove = parts['louvre-face-groove']
        tongue = parts['louvre-face-tongue']
        for dy in (-(p.rib_clearance - 0.05), p.rib_clearance - 0.05):
            check(overlap(groove, Pos(0, dy, 0) * tongue) < EPS,
                  f'tongue binds with {dy:+.2f} mm play')
        check(overlap(groove, Pos(0, p.rib_clearance + 0.2, 0) * tongue) > 0.1,
              'tongue does not locate the halves vertically')
        # Each half can be inserted on its own: slide the tongue half in Z.
        for dz in np.linspace(0, p.mullion_end_z - p.face_z + 5, 8):
            check(overlap(groove, Pos(0, 0, -float(dz)) * tongue) < EPS,
                  f'tongue half collides when sliding in at {dz:.1f} mm')
        xs = [x for x, _ in p.bolt_positions]
        check(sum(x < 0 for x in xs) >= 3 and sum(x > 0 for x in xs) >= 3,
              'each louvre half needs at least three bolts')
        for seam in p.trim_split_xs:
            nearest = min(abs(x - seam) for x in xs)
            check(nearest >= p.trim_ear_radius + 3, f'trim seam {seam:.1f} too close to a bolt')
        check(all(abs(seam) >= p.min_seam_stagger - EPS for seam in p.trim_split_xs),
              'trim seams must be staggered so the lip spans the louvre seam')

    # Every trim piece is held by at least two bolts --------------------------
    for name, shape in parts.items():
        if families[name] != TRIM:
            continue
        box = shape.bounding_box()
        held = [(x, y) for x, y in p.bolt_positions
                if box.min.X < x < box.max.X and box.min.Y < y < box.max.Y and
                overlap(shape, cylinder(x, y, p.trim_ear_radius - 0.2,
                                        p.door_thickness + 0.5, p.trim_face_z - 0.5)) > 1]
        check(len(held) >= 2, f'{name} is held by only {len(held)} bolt(s)')

    # Fixings -------------------------------------------------------------------
    fixings = []
    pilot_bottom = p.boss_top_z - p.thread_zone_depth
    for x, y in p.bolt_positions:
        ring = (cylinder(x, y, p.thread_zone_radius + 1.5, pilot_bottom, p.boss_top_z - 1.0) -
                cylinder(x, y, p.thread_zone_radius, pilot_bottom - 1, p.boss_top_z + 1))
        filled = overlap(ring, louvre) / ring.volume
        check(filled > 0.99, f'insert boss at ({x:.1f}, {y:.1f}) has a thin wall ({filled:.2%})')
        tube = (cylinder(x, y, M3_CLEARANCE_RADIUS + 1.5, hole_bottom - 0.5, pilot_bottom) -
                cylinder(x, y, M3_CLEARANCE_RADIUS, hole_bottom - 1, pilot_bottom + 1))
        check(overlap(tube, louvre) / tube.volume > 0.99,
              f'bolt hole at ({x:.1f}, {y:.1f}) breaks out of its boss')
        reach = cylinder(x, y, 3.2, p.trim_face_z, p.trim_face_z + 80)
        check(overlap(reach, louvre) + overlap(reach, trim) < EPS, 'driver access blocked')
        fixings.append((round(x, 2), round(y, 2)))
    report['fixings'] = {
        'count': len(fixings), 'positions_mm': fixings,
        'bolt': f'M3 x {p.bolt_length:g} cap head',
        'fixing': (f'self-tapping into a Ø{p.tap_hole_diameter:g} x {p.tap_length:g} mm printed pilot'
                   if p.fixing == 'tap' else 'brass heat-set insert'),
        'fixing': (f'self-tapping into Ø{p.tap_hole_diameter:g} x {p.tap_length:g} mm printed pilot'
                   if p.fixing == 'tap' else 'brass heat-set insert'),
        'door_range_mm': [p.door_thickness_min, p.door_thickness_max],
        'max_range_for_bolt_mm': round(p.max_door_range, 2),
        'per_door': doors,
        'trim_seams_x_mm': [round(x, 2) for x in p.trim_split_xs]}

    # Kick protection: recessed blades behind flush guard bars ------------------
    if p.kick_guarded:
        blade_bank = louvre_blades(p)
        check(blade_bank.bounding_box().min.Z >= p.face_z + p.blade_inset - EPS,
              'blades are not recessed behind the room face')
        w = p.bore[0]
        edges = [-w / 2]
        for x in p.mullion_xs:
            half = p.mullion_width_at(x) / 2
            edges += [x - half, x + half]
            bar_face = measure_min_z(louvre, x, half)
            check(abs(bar_face - p.face_z) < EPS, f'guard bar at X = {x:.1f} is not flush with the face')
        edges.append(w / 2)
        bays = [(b - a, (a + b) / 2) for a, b in zip(edges[::2], edges[1::2])]
        widest, centre = max(bays)
        r = p.kick_toe_radius
        reach = p.blade_inset - p.kick_margin
        toe = Pos(centre, 0, p.face_z + reach + 0.05 - r) * Sphere(r)
        check(overlap(toe, louvre) > 0.01,
              f'a Ø{2 * r:g} mm toe reaches within {p.kick_margin:g} mm of the blades')
        check(overlap(Pos(0, 0, -0.1) * toe, blade_bank) < EPS, 'toe probe touches blades')
        report['kick'] = {'blade_inset_mm': p.blade_inset, 'guard_bars': len(p.mullion_xs),
                          'guard_bar_width_mm': p.support_mullion_width,
                          'blade_span_mm': round(widest, 2),
                          'toe_radius_mm': r, 'toe_penetration_mm': round(p.toe_penetration(widest), 2),
                          'blade_thickness_mm': p.louvre_blade_thickness,
                          'face_flange_mm': p.face_flange_thickness}

    # Sight and airflow ---------------------------------------------------------
    sight = sight_test(p, louvres)
    check(sight['straight_through'] == 0, f"{sight['straight_through']} straight rays see through")
    check(sight['through_at_15deg'] == 0, f"{sight['through_at_15deg']} 15° rays see through")
    flow = airflow.summary(p)
    flow.update({'cutout_mm': [p.cutout_width, p.cutout_height],
                 'bore_mm': [round(v, 2) for v in p.bore],
                 'blade_normal_gap_mm': round(p.blade_normal_gap, 2),
                 'blade_depth_mm': round(p.blade_depth, 2), 'sight': sight})
    cfd = aero.cfd_result(p)
    if cfd:
        flow['cfd'] = cfd                      # 2D CFD of this blade (aero.py --bore)
    report['airflow'] = flow
    low = flow[airflow.DESIGN_SPEED]
    if check_exports and (low['throat_velocity_ms'] > airflow.TARGET_VELOCITY or
                          low['pressure_drop_pa'] > airflow.TARGET_PRESSURE):
        print(f"  note: at {low['flow_m3h']:g} m³/h the louvre throat runs "
              f"{low['throat_velocity_ms']} m/s and adds ~{low['pressure_drop_pa']} Pa "
              f'(targets {airflow.TARGET_VELOCITY} m/s, {airflow.TARGET_PRESSURE} Pa)')

    # Exports -------------------------------------------------------------------
    if check_exports:
        out = paths.build_dir(p)
        for name in parts:
            mesh = trimesh.load_mesh(out / f'{PREFIX}-{name}.stl')
            check(mesh.is_watertight and len(mesh.split()) == 1,
                  f'{name}: exported STL is not one closed body')

    # Parametric sweep ------------------------------------------------------------
    if sweep:
        variants = [
            {'door_thickness_min': 31.0, 'door_thickness_max': 41.0},
            {'bolt_length': 10.0, 'door_thickness_min': 34.0, 'door_thickness_max': 36.0},
            {'cutout_width': 300.0, 'cutout_height': 150.0},
            {'cutout_width': 250.0, 'cutout_height': 120.0},
            {'cutout_width': 400.0, 'cutout_height': 200.0},
            {'cutout_width': 200.0, 'cutout_height': 100.0},
            {'trim_flange_thickness': 6.0, 'bolt_counterbore_depth': 4.0},
            {'fixing': 'insert', 'min_thread_engagement': 4.5},
            {'louvre_angle': -30.0}, {'louvre_angle': 40.0, 'louvre_pitch': 12.0},
        ]
        report['sweep'] = {}
        for change in variants:
            q = p.with_(**change)
            sub = run(q, check_exports=False, sweep=False)
            label = ', '.join(f'{k}={v:g}' if isinstance(v, float) else f'{k}={v}'
                              for k, v in change.items())
            report['sweep'][label] = {'split': q.is_split, 'parts': sub['parts'],
                                      'sight': sub['airflow']['sight']}
            print(f'  sweep ok: {label} ({len(sub["parts"])} parts)', flush=True)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--no-sweep', action='store_true')
    args = parser.parse_args()
    params = VentParams.from_overrides(args.set)
    result = run(params, sweep=not args.no_sweep)
    out = paths.build_dir(params) / 'reports'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'assembly-check.json').write_text(json.dumps(result, indent=2, default=str) + '\n')
    print(json.dumps({k: result[k] for k in ('parts', 'fixings', 'airflow')}, indent=2))
    print('All checks passed.')
