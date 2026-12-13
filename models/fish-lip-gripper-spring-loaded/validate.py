"""Simulate the gripper through its travel and check fits, stops, the band,
fish and finger pinch points, chin retention, fixings, printability, strength
and buoyancy.

Run ``build.py`` first (the print checks read its STL exports). ``--set``
overrides apply as in ``build.py``. Writes ``build/reports/validation.json``
and exits non-zero on any failed check.

Interference is checked on exact B-rep solids (OCCT booleans and BRepExtrema
distances) at lever angles from closed to the hard stop. The band is shown
stretched over its posts at each angle: it touches both posts by design.
"""
from __future__ import annotations

import argparse
import json
from math import pi, radians

import numpy as np
import trimesh
from build123d import Pos, Rot

import paths
from build import PREFIX
from cad_printability import analyse as analyse_print
from fasteners import (M3_BOLT_LENGTH, M3_COUNTERBORE_RADIUS, M3_INSERT_BODY_RADIUS, M3_INSERT_LENGTH,
                       M3_INSERT_PILOT_DEPTH)
from kinematics import (clamp_force, closing_torque, finger_x, free_length, hook_x, point_travel,
                        spring_state, trigger_force)
from params import GripperParams
from parts import PARTS
from parts.band import band_stretched
from parts.frame import (bolt_sites, cover_outline, lower_jaw_zone, outline, pinch_zone, walls)
from parts.lever import handle_bottom, hook_bottom, lever_outline, trigger_top
from raster import radius_at
from shapes import polygon

EPS_VOL = 1e-3          # mm³: anything larger is a real interference
MAX_CANTILEVER = 1.0    # mm beyond a 45 degree overhang
PETG_DENSITY = 1.27     # g/cm³
TPU_DENSITY = 1.21
PETG_INTERLAYER_MPA = 20.0   # conservative z-direction strength (vs ~45 in-plane)
PETG_INPLANE_MPA = 40.0
RETAIN_PULL_N = 15.0    # every chin must need at least this pull to escape
                        # (about three times the weight of a 0.5 kg snapper)
BAND_MAX_STRAIN = 0.30  # keep the TPU where the linear model is fair and set is small
CLAMP_CAP_N = 20.0      # most the upper jaw may press on a lip at mid-loop, fully open

FAILURES: list[str] = []


def check(condition, description):
    if not condition:
        FAILURES.append(description)
        print(f'  FAIL: {description}')


def overlap(a, b) -> float:
    """Intersection volume (retry with a micron nudge on OCCT failures)."""
    try:
        common = a & b
    except ValueError:
        common = a & (Pos(1e-3, 1e-3, 0) * b)
    return 0.0 if common is None else sum(s.volume for s in common.solids())


# ---------------------------------------------------------------------------
def kinematic_report(p: GripperParams) -> dict:
    tip_open = point_travel(p.jaw_tip_x, p.open_angle)
    return {
        'open_angle_deg': p.open_angle,
        'stop_angle_deg': p.stop_angle,
        'tip_opening_mm': round(tip_open + p.tip_gap, 1),
        'loop_mouth_opening_mm': round(point_travel(p.throat_x, p.open_angle) + 13.0, 1),
        'trigger_travel_at_fingers_mm': round(point_travel(finger_x(p), p.open_angle), 1),
        'trigger_travel_range_mm': [round(point_travel(p.trigger_start_x, p.open_angle), 1),
                                    round(point_travel(p.trigger_front_x, p.open_angle), 1)],
        'jaw_to_finger_ratio': round(p.jaw_tip_x / finger_x(p), 2),
        'pivot': 'butt; a pull straight out of the loop acts almost through it',
    }


def spring_report(p: GripperParams) -> dict:
    """The TPU band: strain, stress, clamp on the fish, trigger effort, and the
    lever parts that carry its pull."""
    closed, opened = spring_state(p, 0.0), spring_state(p, p.stop_angle)
    mid = (p.throat_x + p.hook_back_x) / 2
    out = {
        'tpu_modulus_mpa_assumed': p.tpu_modulus,
        'band_free_length_mm': round(free_length(p), 1),
        'band_section_mm': f'2 strands x {p.band_width} x {p.band_height}',
        'strain_closed_open': [round(closed.strain, 3), round(opened.strain, 3)],
        'stress_closed_open_mpa': [round(closed.stress_mpa, 1), round(opened.stress_mpa, 1)],
        'band_pull_closed_open_n': [round(closed.tension_n, 1), round(opened.tension_n, 1)],
        'closing_torque_closed_open_nmm': [round(closed.torque_nmm), round(opened.torque_nmm)],
        'clamp_closed_n': {'mid_loop': round(clamp_force(p, 0.0, mid), 1),
                           'hook': round(clamp_force(p, 0.0, hook_x(p)), 1)},
        'clamp_fully_open_n': {'mid_loop': round(clamp_force(p, p.open_angle, mid), 1),
                               'hook': round(clamp_force(p, p.open_angle, hook_x(p)), 1)},
        'trigger_force_closed_open_n': [round(trigger_force(p, 0.0), 1),
                                        round(trigger_force(p, p.open_angle), 1)],
    }
    # Horn plate (2 mm, 16 wide) bends where it leaves the shank; the posts bend
    # in Z, across layers, at their roots.
    f = opened.tension_n
    from parts.lever import shank_top
    plate_arm = p.horn_radius - shank_top(p)
    out['horn_plate_stress_mpa'] = round(f * plate_arm / (p.horn_plate * 16.0 ** 2 / 6), 1)
    z_band = (p.band_z[0] + p.band_z[1]) / 2
    z_post = pi * (2 * p.post_radius) ** 3 / 32
    out['horn_post_root_stress_mpa'] = round(f * (z_band - p.l_bottom - p.horn_plate) / z_post, 1)
    # The frame post is pinned at the floor and bolted to the cover: fixed-fixed.
    a, b, span = z_band, p.gap - z_band, p.gap
    out['frame_post_stress_mpa'] = round(f * a * b ** 2 / span ** 2 / z_post, 1)
    from parts.band import BAND_VARIANTS, band, variant_params
    variants = {}
    for name in ['standard', *BAND_VARIANTS]:
        q = p if name == 'standard' else variant_params(p, name)
        c, o = spring_state(q, 0.0), spring_state(q, q.stop_angle)
        variants[name] = {
            'preload': q.band_preload,
            'printed_length_mm': round(band(q).bounding_box().size.X, 1),
            'strain_closed_open': [round(c.strain, 3), round(o.strain, 3)],
            'clamp_at_hook_closed_open_n': [round(clamp_force(q, 0.0, hook_x(q)), 1),
                                            round(clamp_force(q, q.open_angle, hook_x(q)), 1)],
            'clamp_mid_loop_closed_open_n': [round(clamp_force(q, 0.0, mid), 1),
                                             round(clamp_force(q, q.open_angle, mid), 1)],
            'trigger_force_closed_open_n': [round(trigger_force(q, 0.0), 1),
                                            round(trigger_force(q, q.open_angle), 1)]}
        check(o.strain <= BAND_MAX_STRAIN, f'{name} band strain {o.strain:.2f} beyond {BAND_MAX_STRAIN}')
    out['band_variants'] = variants
    check(opened.strain <= BAND_MAX_STRAIN, f'band strain {opened.strain:.2f} beyond {BAND_MAX_STRAIN}')
    check(closed.torque_nmm > 0, 'band does not close the jaws')
    check(clamp_force(p, p.open_angle, mid) <= CLAMP_CAP_N, 'clamp on a lip above the cap when fully open')
    check(out['horn_plate_stress_mpa'] <= 0.5 * PETG_INPLANE_MPA, 'horn plate overstressed')
    check(out['horn_post_root_stress_mpa'] <= 0.5 * PETG_INTERLAYER_MPA, 'horn post overstressed')
    check(out['frame_post_stress_mpa'] <= 0.5 * PETG_INTERLAYER_MPA, 'frame post overstressed')
    return out


# ---------------------------------------------------------------------------
def pinch_report(p: GripperParams, n: int = 26) -> dict:
    """Fish and fingers.

    Fish: at every lever angle the upper jaw (the lever ahead of the head)
    stays at least ``tip_gap`` from the lower jaw (they meet face to face at
    the hook) and ``pinch_gap`` from frame a lip can reach at the head front.
    Fingers: report the trigger's gap under the handle when fully squeezed."""
    lever = lever_outline(p)
    lower_jaw = outline(p) & lower_jaw_zone(p)
    # Faces only: the intersection also returns zero-area edges on the zone's
    # boundary line, which are not wall a lip can reach.
    from sweeps import union_faces
    pieces = [fc for fc in (walls(p) & pinch_zone(p)).faces() if fc.area > 0.01]
    head_front = union_faces(pieces) if pieces else None
    worst_jaw, worst_head = (1e9, None), (1e9, None)
    for a in np.linspace(0.0, p.stop_angle, n):
        moved = Rot(Z=float(a)) * lever
        d = moved.distance_to(lower_jaw)
        if d < worst_jaw[0]:
            worst_jaw = (d, float(a))
        d = moved.distance_to(head_front) if head_front is not None else 1e9
        if d < worst_head[0]:
            worst_head = (d, float(a))
    gap_open = handle_bottom(p) - trigger_top(p, 25.0) * np.cos(radians(p.stop_angle)) \
        - 25.0 * np.sin(radians(p.stop_angle))
    out = {'min_gap_to_lower_jaw_mm': round(worst_jaw[0], 2), 'at_deg': round(worst_jaw[1], 2),
           'closed_slot_under_hook_mm': p.tip_gap,
           'min_gap_to_head_front_walls_mm': round(worst_head[0], 2), 'head_at_deg': round(worst_head[1], 2),
           'trigger_to_handle_fully_squeezed_mm': round(gap_open, 2),
           'trigger_to_handle_closed_mm': [round(handle_bottom(p) - trigger_top(p, x), 1) for x in (25.0, 50.0, 75.0)]}
    check(worst_jaw[0] >= p.tip_gap - 0.05, f'upper jaw within {worst_jaw[0]:.2f} mm of the lower jaw')
    check(worst_head[0] >= p.pinch_gap - 0.05,
          f'upper jaw within {worst_head[0]:.2f} mm of the head front (pinch)')
    return out


def retention_report(p: GripperParams) -> dict:
    """Small fish: pull to get a chin of each size out of the closed jaws
    (``pullout.py``: rigid chin, no friction, worst of straight and +-20 deg)."""
    from pullout import pull_out_table
    rows = pull_out_table(p)
    out = {'model': 'rigid round chin, frictionless, worst of straight and +-20 deg pulls',
           'chins': [{'diameter_mm': r.diameter_mm, 'result': r.result,
                      'pull_to_escape_n': r.pull_to_escape_n} for r in rows]}
    for r in rows:
        if r.result in ('escapes', 'slips through') and r.diameter_mm >= 3:
            check((r.pull_to_escape_n or 0) >= RETAIN_PULL_N,
                  f'a {r.diameter_mm:g} mm chin pulls out at {r.pull_to_escape_n} N')
    return out


# ---------------------------------------------------------------------------
def motion_sweep(p: GripperParams, n: int) -> dict:
    """Exact pairwise interference and clearances from closed to the stop."""
    frame, cover, lever0 = PARTS['frame'](p), PARTS['cover'](p), PARTS['lever'](p)
    angles = np.unique(np.concatenate([np.linspace(0.0, p.stop_angle, n), [p.open_angle]]))
    rows, worst = [], {}

    def record(row, key, A, B, *, contact_ok=False):
        vol = overlap(A, B)
        gap = A.distance_to(B) if vol < EPS_VOL else 0.0
        row[key] = {'overlap_mm3': round(vol, 4), 'gap_mm': round(gap, 3)}
        w = worst.setdefault(key, {'max_overlap_mm3': 0.0, 'min_gap_mm': 99.0})
        w['max_overlap_mm3'] = max(w['max_overlap_mm3'], vol)
        if not contact_ok:
            w['min_gap_mm'] = min(w['min_gap_mm'], gap)

    for a in angles:
        lever = Rot(Z=float(a)) * lever0
        band = band_stretched(p, round(float(a), 3))
        row = {'deg': round(float(a), 2)}
        # Within 2 deg of a stop the lever is closing on that stop's pad.
        near_stop = a < 2.0 or a > p.stop_angle - 2.0
        record(row, 'frame|lever', frame, lever, contact_ok=near_stop)
        record(row, 'cover|lever', cover, lever)
        record(row, 'frame|band', frame, band, contact_ok=True)     # wraps the frame post
        record(row, 'cover|band', cover, band)
        record(row, 'lever|band', lever, band, contact_ok=True)     # wraps the horn post
        rows.append(row)
        print(f"  {a:5.2f} deg  " + '  '.join(f"{k}={v['gap_mm']:.2f}/{v['overlap_mm3']:.3f}"
                                            for k, v in row.items() if isinstance(v, dict)), flush=True)
    for key, w in worst.items():
        check(w['max_overlap_mm3'] < 0.05 if key in ('frame|band', 'lever|band', 'frame|lever') else
              w['max_overlap_mm3'] < EPS_VOL,
              f'{key}: parts interfere ({w["max_overlap_mm3"]:.3f} mm³)')
    for key in ('cover|lever', 'cover|band'):
        check(worst[key]['min_gap_mm'] >= p.face_gap - 0.05, f'{key}: running clearance below design')
    check(worst['frame|lever']['min_gap_mm'] >= p.face_gap - 0.05,
          'frame|lever: running clearance below design between the stops')
    return {'angles': rows, 'worst': {k: {kk: round(vv, 4) for kk, vv in w.items()} for k, w in worst.items()}}


def stops_report(p: GripperParams) -> dict:
    """The closing stop holds the lever at 0 and the hard stop at
    ``stop_angle``; just past either they interfere."""
    frame, lever0 = PARTS['frame'](p), PARTS['lever'](p)
    out = {}
    for name, at, past in (('closing_stop', 0.0, -0.4), ('opening_stop', p.stop_angle, p.stop_angle + 0.4)):
        o_at = overlap(frame, Rot(Z=at) * lever0)
        o_past = overlap(frame, Rot(Z=past) * lever0)
        out[name] = {'deg': at, 'overlap_at_mm3': round(o_at, 4), 'overlap_0.4deg_past_mm3': round(o_past, 3)}
        check(o_at < 0.05, f'{name}: lever interferes at the stop')
        check(o_past > 0.05, f'{name}: nothing stops the lever 0.4 deg past')
    return out


# ---------------------------------------------------------------------------
def form_report(p: GripperParams) -> dict:
    """Mouth fit, hand fit and thin walls."""
    from scipy import ndimage
    from raster import mask
    lever = lever_outline(p)
    strip = lever & polygon([(hook_x(p) - 0.05, -60), (hook_x(p) + 0.05, -60),
                             (hook_x(p) + 0.05, 60), (hook_x(p) - 0.05, 60)])
    bb = strip.bounding_box()
    fx = finger_x(p)
    grip_span = p.handle_top - (trigger_top(p, fx) - p.trigger_depth)
    out = {'upper_jaw_in_mouth_mm': {'width': p.lever_thickness, 'height_at_hook': round(bb.max.Y - bb.min.Y, 1)},
           'lower_jaw_width_mm': round(p.floor + p.gap, 2),
           'tool_thickness_mm': round(p.total_thickness, 2),
           'tool_thickness_across_jaws_mm': round(p.floor + p.gap, 2),
           'trigger_width_mm': round(p.top - p.l_bottom, 2),
           'overall_length_mm': round(p.jaw_tip_x + 1.5 - p.butt_x, 1),
           'overall_height_mm': round(p.head_top - p.head_bottom, 1),
           'grip_span_closed_squeezed_mm': [round(grip_span, 1),
                                            round(grip_span - point_travel(fx, p.open_angle), 1)]}
    w = walls(p)
    xs, ys, m = mask(w, p.butt_x - 2, p.jaw_tip_x + 4, p.head_bottom - 2, p.head_top + 2, px=0.1)
    r = int(round(p.min_wall / 2 / 0.1)) - 1
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    core = ndimage.binary_opening(m, xx * xx + yy * yy <= r * r)
    thin = m & ~ndimage.binary_dilation(core, iterations=2)
    out['frame_area_thinner_than_min_wall_mm2'] = round(float(thin.sum()) * 0.01, 2)
    check(out['frame_area_thinner_than_min_wall_mm2'] < 3.0, 'frame has thin walls')
    return out


def fastener_report(p: GripperParams) -> dict:
    cover_face = cover_outline(p)
    w = walls(p)
    engage = p.bolt_engagement
    sites = []
    for x, y in bolt_sites(p):
        if (x, y) == (0.0, 0.0):
            wall = p.pivot_pin_radius - M3_INSERT_BODY_RADIUS
        elif abs(y - p.horn_radius) < 1e-6:
            wall = p.post_radius - M3_INSERT_BODY_RADIUS
        else:
            wall = radius_at(w, x, y) - M3_INSERT_BODY_RADIUS
        margin = radius_at(cover_face, x, y)
        sites.append({'x': x, 'y': y, 'insert_wall_mm': round(wall, 2), 'cover_edge_distance_mm': round(margin, 2)})
        check(margin >= M3_COUNTERBORE_RADIUS + 1.5, f'bolt at ({x}, {y}) too near the cover edge')
        check(wall >= 1.5, f'insert boss at ({x}, {y}) has only {wall:.2f} mm wall')
    out = {'bolt': f'M3 x {M3_BOLT_LENGTH:g} cap head', 'count': len(sites),
           'cover_under_head_mm': round(p.cover - p.counterbore_depth, 2),
           'bolt_into_frame_mm': round(engage, 2), 'insert_length_mm': M3_INSERT_LENGTH,
           'pilot_depth_mm': M3_INSERT_PILOT_DEPTH, 'sites': sites}
    check(engage >= M3_INSERT_LENGTH, 'bolt does not pass fully through the insert')
    check(engage <= M3_INSERT_PILOT_DEPTH - 0.5, 'bolt bottoms in the pilot')
    return out


def print_report(p: GripperParams) -> dict:
    out = {}
    build = paths.build_dir(p)
    for name in PARTS:
        stl = build / f'{PREFIX}-{name}.stl'
        if not stl.exists():
            check(False, f'{stl.name} missing: run build.py first')
            continue
        mesh = trimesh.load_mesh(stl, process=True)
        check(mesh.is_watertight, f'{stl.name} is not watertight')
        result = analyse_print(stl, pixel=0.1)
        out[name] = {'watertight': bool(mesh.is_watertight), 'islands': len(result.islands),
                     'max_cantilever_mm': round(result.max_cantilever_mm, 2),
                     'max_bridge_mm': round(result.max_bridge_mm, 2)}
        check(not result.islands, f'{name}: {len(result.islands)} floating island(s) need support')
        check(result.max_cantilever_mm <= MAX_CANTILEVER, f'{name}: {result.max_cantilever_mm:.1f} mm cantilever')
        check(result.max_bridge_mm < 15, f'{name}: {result.max_bridge_mm:.1f} mm bridge')
        print(f'  {name}: {out[name]}', flush=True)
    return out


# ---------------------------------------------------------------------------
def section_depth(face, x: float) -> float:
    strip = face & polygon([(x - 0.05, -100), (x + 0.05, -100), (x + 0.05, 100), (x - 0.05, 100)])
    return sum(f.area for f in strip.faces()) / 0.1 if strip else 0.0


def strength_report(p: GripperParams, fish_kg: float, dynamic: float) -> dict:
    """Hand calculations: the design load at the hook, up or down, and the
    fish's weight on the lower jaw."""
    F = fish_kg * 9.81 * dynamic
    xh = hook_x(p)
    lever = lever_outline(p)
    worst = 0.0
    for x in (95.0, 105.0, 115.0, 125.0, 135.0, 145.0):
        d = section_depth(lever, x)
        z = p.lever_thickness * d ** 2 / 6
        worst = max(worst, F * (xh - x) / z)
    lower_depth = p.aperture_bottom - p.lower_jaw_bottom
    lower_w = p.floor + p.gap
    out = {'design_load_n': round(F, 1), 'fish_kg': fish_kg, 'dynamic_factor': dynamic,
           'upper_jaw_stress_mpa': round(worst, 1),
           'lower_jaw_root_stress_mpa': round(F * (xh - p.throat_x) / (lower_w * lower_depth ** 2 / 6), 1)}
    # Pivot pin: band pull plus the load reacted at the butt, fixed in the floor
    # and bolted to the cover (fixed-fixed, M = F L / 8).
    pin_force = spring_state(p, p.stop_angle).tension_n + F
    zp = pi * ((2 * p.pivot_pin_radius) ** 4 - 4.0 ** 4) / (32 * 2 * p.pivot_pin_radius)
    out['pivot_pin_force_n'] = round(pin_force, 1)
    out['pivot_pin_stress_mpa'] = round(pin_force * p.gap / 8 / zp, 1)
    # A pull straight out of the loop: torque about the butt pivot from the
    # hook's contact height, against the band's closing torque.
    lever_arm = abs((p.aperture_top + hook_bottom(p)) / 2)
    out['pull_to_open_by_torque_n'] = round(closing_torque(p, 0.0) / max(lever_arm, 0.5), 0)
    check(out['upper_jaw_stress_mpa'] < 0.5 * PETG_INPLANE_MPA, 'upper jaw overstressed')
    check(out['lower_jaw_root_stress_mpa'] < 0.5 * PETG_INPLANE_MPA, 'lower jaw overstressed')
    check(out['pivot_pin_stress_mpa'] < 0.5 * PETG_INTERLAYER_MPA, 'pivot pin overstressed')
    return out


def buoyancy_report(p: GripperParams, walls_mm=1.6, skins_mm=1.0, infill=0.15) -> dict:
    total_volume = mass = 0.0
    per = {}
    for name, make in PARTS.items():
        shape = make(p)
        v = shape.volume
        surface = sum(f.area for f in shape.faces())
        shell = min(v, surface * (walls_mm + skins_mm) / 2)
        density = TPU_DENSITY if name == 'band' else PETG_DENSITY
        fill = 1.0 if name == 'band' else infill
        m = density * (shell + fill * (v - shell)) / 1000
        per[name] = {'volume_cm3': round(v / 1000, 1), 'mass_g': round(m, 1)}
        total_volume += v / 1000
        mass += m
    hardware = len(bolt_sites(p)) * (1.0 + 0.6)
    mass += hardware
    return {'parts': per, 'hardware_g': hardware, 'mass_g': round(mass, 1),
            'displacement_g_freshwater': round(total_volume, 1),
            'reserve_buoyancy_g': round(total_volume - mass, 1),
            'assumes': f'{walls_mm} mm walls, {skins_mm} mm top/bottom, {infill:.0%} infill, sealed'}


# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--angles', type=int, default=11)
    parser.add_argument('--skip-print', action='store_true')
    args = parser.parse_args()
    p = GripperParams.from_overrides(args.set)
    p.validate()
    report = {'parameters_changed': p.changed()}
    for title, key, fn in (('Kinematics', 'kinematics', kinematic_report), ('Spring', 'spring', spring_report),
                           ('Form', 'form', form_report), ('Pinch', 'pinch', pinch_report),
                           ('Fasteners', 'fasteners', fastener_report), ('Stops', 'stops', stops_report)):
        print(title, flush=True)
        report[key] = fn(p)
        print(' ', report[key], flush=True)
    print('Retention', flush=True)
    report['retention'] = retention_report(p)
    print(' ', report['retention']['chins'], flush=True)
    print('Motion sweep', flush=True)
    report['motion'] = motion_sweep(p, args.angles)
    print(' ', report['motion']['worst'])
    if not args.skip_print:
        print('Printability')
        report['print'] = print_report(p)
    print('Strength')
    report['strength'] = strength_report(p, fish_kg=4.0, dynamic=2.0)
    print(' ', report['strength'])
    print('Buoyancy')
    report['buoyancy'] = buoyancy_report(p)
    print(' ', report['buoyancy'])
    report['failures'] = FAILURES
    out = paths.build_dir(p) / 'reports'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'validation.json').write_text(json.dumps(report, indent=2, default=float))
    print(f'\n{len(FAILURES)} failure(s); report: {(out / "validation.json").relative_to(paths.ROOT)}')
    raise SystemExit(1 if FAILURES else 0)


if __name__ == '__main__':
    main()
