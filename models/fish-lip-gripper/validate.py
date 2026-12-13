"""Simulate the gripper through its stroke and check fits, stops, lock, fixings,
printability, strength and buoyancy.

Run ``build.py`` first (the print checks read its STL exports). ``--set``
overrides apply as in ``build.py``. Writes ``build/reports/validation.json``
and exits non-zero on any failed check.

Interference is checked on exact B-rep solids (OCCT booleans and
BRepExtrema distances) at slider positions across the full travel, including
both hard stops, with the beak both resting and sprung to its hard limit. The
cam pin's flexure detent and the TPU spring's preload are checked separately,
because they are designed to interfere (the click, and the spring's squeeze).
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
from kinematics import (beak_limit_angle, dwell_start, hub_angle, physical_angle, stop_angle,
                        stroke, transmission)
from params import GripperParams
from parts import PARTS
from parts.frame import bolt_sites, regions
from parts.jaw import beak_l1_face, beak_l2_face, hub_face, spring_rate, spring_torque
from parts.slider import detent_bump_centre
from raster import radius_at
from shapes import circle, prism
from sweeps import travel

EPS_VOL = 1e-3          # mm³: anything larger is a real interference
MAX_CANTILEVER = 1.0    # mm beyond a 45 degree overhang
PETG_DENSITY = 1.27     # g/cm³
PETG_INTERLAYER_MPA = 20.0   # conservative z-direction strength (vs ~45 in-plane)
PETG_INPLANE_MPA = 40.0
RETAIN_PULL_N = 15.0    # chins of 5 mm and up must need at least this pull to escape
                        # (about three times the weight of a 0.5 kg snapper)

FAILURES: list[str] = []


def check(condition, description):
    if not condition:
        FAILURES.append(description)
        print(f'  FAIL: {description}')


def overlap(a, b) -> float:
    """Intersection volume. OCCT occasionally fails on near-coincident
    geometry; then retry with ``b`` nudged by a micron."""
    try:
        common = a & b
    except ValueError:
        common = a & (Pos(1e-3, 1e-3, 0) * b)
    return 0.0 if common is None else sum(s.volume for s in common.solids())


def to_mesh(shape) -> trimesh.Trimesh:
    vertices, triangles = shape.tessellate(0.03, 0.15)
    return trimesh.Trimesh(np.array([(v.X, v.Y, v.Z) for v in vertices]),
                           np.array(triangles), process=True)


# ---------------------------------------------------------------------------
def kinematic_report(p: GripperParams) -> dict:
    s_open, s_lock = stroke(p)
    t = transmission(p)
    dwell = t.s >= dwell_start(p)
    out = {
        'stroke_mm': round(s_lock - s_open, 2),
        'slider_open_x': round(s_open, 2), 'slider_lock_x': round(s_lock, 2),
        'dwell_mm': round(s_lock - dwell_start(p), 2),
        'jaw_opening_deg': p.open_angle,
        'max_pressure_angle_deg': round(float(np.nanmax(t.pressure_deg)), 1),
        'max_pressure_angle_while_jaw_moves_fast_deg': round(float(np.nanmax(
            t.pressure_deg[t.rate_deg_per_mm > 0.5 * t.rate_deg_per_mm.max()])), 1),
        'dwell_backdrive_n_per_nm': float(np.abs(t.backdrive_n_per_nm[dwell]).max()),
        'lock_pin_lever_mm': round(float(s_lock), 1),
        'beak_stop_angle_deg': round(float(np.degrees(stop_angle(p))), 3),
        'beak_on_stop_from_slider_x': round(float(t.s[np.argmax(np.radians(t.phi_deg) <= stop_angle(p))]), 2),
        'locked_play': 'none: the TPU spring presses the beak onto the throat stop and the hub onto the cam pin',
    }
    check(out['dwell_backdrive_n_per_nm'] < 1e-9, 'jaw torque back-drives the slider in the dwell')
    check(out['max_pressure_angle_deg'] < 60, 'cam pressure angle too steep (binding risk)')
    check(np.all(np.diff(t.phi_deg) <= 1e-9), 'jaw angle is not monotonic along the stroke')
    return out


def beak_limit_beta(p: GripperParams, step: float = 0.05) -> float:
    """Measured hard limit: how far (deg) the beak can spring open of the hub
    before it meets the hub (the hood, or the lug at its pocket end)."""
    from build123d import Face
    beak = None
    for f in beak_l2_face(p).faces():
        piece = Face(f.outer_wire())
        beak = piece if beak is None else beak + piece
    hub = hub_face(p)
    beta = 0.0
    while beta < p.beak_travel + 6:
        hit = (Rot(Z=beta + step) * beak) & hub
        if hit and sum(f.area for f in hit.faces()) > 1e-4:
            return beta
        beta += step
    return beta


def spring_report(p: GripperParams) -> dict:
    """The TPU strut between hub and beak: clamp cap and holding force."""
    from parts.jaw import spring_buckling_force, strut_bow_at
    limit = beak_limit_beta(p)
    hub_lock = np.degrees(p.slot_clearance / p.stroke_end)     # strut pushes hub onto the pin
    beta_lock = float(np.degrees(stop_angle(p))) - hub_lock
    t_free, t_lock, t_cap = (spring_torque(p, b) for b in (0.0, beta_lock, limit))
    compression = p.strut_preload + p.strut_radius * radians(limit)
    levers = {'back_of_opening': 22.0, 'mid_opening': 35.0, 'tips': 55.0}
    a_lock_open = float(np.degrees(hub_angle(p.stroke_end, p))) + hub_lock + limit
    mid_extra = 35 * (np.sin(radians(a_lock_open)) - np.sin(stop_angle(p)))
    lug_force = t_cap / p.strut_radius
    lug_section = (p.lug_r_out - p.lug_r_in) * p.lug_width ** 2 / 6
    lever_z = (p.l2_bottom + p.l2_top) / 2 - p.l1_top
    bow = strut_bow_at(p, compression)
    out = {
        'tpu_modulus_mpa_assumed': p.tpu_modulus,
        'strut_buckling_force_n': round(spring_buckling_force(p), 1),
        'strut_prebuckling_rate_n_per_mm': round(spring_rate(p), 1),
        'hard_limit_deg': round(limit, 2),
        'torque_free_nmm': round(t_free), 'torque_locked_nmm': round(t_lock),
        'torque_at_limit_nmm': round(t_cap),
        'clamp_cap_n': {k: round(t_cap / l, 1) for k, l in levers.items()},
        'locked_beak_holds_until_n': {k: round(t_lock / l, 1) for k, l in levers.items()},
        'hold_to_cap_ratio': round(t_lock / t_cap, 2),
        'jaws_capped_up_to_mm': round(13 + float(mid_extra), 1),
        'tip_gap_locked_mm': round(tip_gap(p, float(np.degrees(stop_angle(p)))), 2),
        'tip_gap_sprung_to_limit_mm': round(tip_gap(p, a_lock_open), 1),
        'strut_shortening_at_limit_mm': round(compression, 2),
        'strut_end_strain_at_limit': round(compression / p.strut_length, 2),
        'strut_bow_at_limit_mm': round(bow, 2), 'strut_bow_room_mm': p.strut_room,
        'lug_stress_mpa': round(lug_force * lever_z / lug_section, 1),
        'lug_reaches_pocket_end': bool(p.beak_travel + 3.0 <= limit),
    }
    check(out['clamp_cap_n']['mid_opening'] <= 20, 'clamp cap above 20 N mid-opening')
    check(t_lock > t_free > 0, 'strut does not preload the beak')
    check(out['hold_to_cap_ratio'] >= 0.6, 'locked beak yields well below the clamp cap')
    check(out['strut_end_strain_at_limit'] <= 0.35, 'TPU strut shortened more than 35% at the limit')
    check(bow <= p.strut_room - p.spring_clearance, 'strut bows into its channel wall')
    check(out['lug_stress_mpa'] < 0.5 * PETG_INTERLAYER_MPA, 'beak lug overstressed')
    check(not out['lug_reaches_pocket_end'], 'lug reaches its pocket end before the hood limit')
    check(limit <= p.beak_travel + 2.0, 'beak springs much further than beak_travel')
    return out


def tip_gap(p: GripperParams, phi_deg: float) -> float:
    """Straight-line gap from the front of the hook's flat underside to the
    lower jaw's flat top below it."""
    from parts.jaw import hook_nose
    x = p.jaw_tip_x - 3
    upper = np.array([x, hook_nose(p)[1]])
    c, s = np.cos(np.radians(phi_deg)), np.sin(np.radians(phi_deg))
    upper = np.array([c * upper[0] - s * upper[1], s * upper[0] + c * upper[1]])
    lower = np.array([x, p.aperture_bottom + p.lower_ridge])
    return float(np.linalg.norm(upper - lower))


def retention_report(p: GripperParams) -> dict:
    """Small fish: how hard a chin of each size must be pulled to get out
    of the locked jaws (``pullout.py``: rigid chin, no friction)."""
    from pullout import pull_out_table
    rows = pull_out_table(p)
    out = {'model': 'rigid round chin pulled straight out toward the tips, frictionless',
           'chins': [{'diameter_mm': r.diameter_mm, 'result': r.result,
                      'pull_to_escape_n': r.pull_to_escape_n} for r in rows]}
    for r in rows:
        if r.diameter_mm >= 5 and r.result == 'escapes':
            check(r.pull_to_escape_n >= RETAIN_PULL_N,
                  f'a {r.diameter_mm:g} mm chin pulls out at {r.pull_to_escape_n} N')
        if r.diameter_mm >= 9:
            check(r.result == 'held', f'a {r.diameter_mm:g} mm chin can spring the beak open and escape')
    return out


def pinch_report(p: GripperParams, n: int = 41) -> dict:
    """Fish safety: nothing can scissor past, or pinch against, the upper jaw.

    In the plane, at every jaw angle reached, the upper jaw must stay at least
    ``tip_gap`` from the lower jaw (they meet face to face at the hook) and
    ``pinch_gap`` from any other frame material a fish can reach (ahead of the
    stop contact, below the window). It must also never cross the floor and lid
    edges over the jaw window, which would shear like scissors.
    """
    from build123d import Rot
    from parts.frame import jaw_outer, lower_jaw_zone, outline, stop_front
    from shapes import polygon
    l1, _ = regions(p)
    reach = polygon([(stop_front(p) + 1, -100), (200, -100), (200, p.cover_edge + 3),
                     (stop_front(p) + 1, p.cover_edge + 3)])
    lower_jaw = outline(p) & lower_jaw_zone(p)
    head = (l1 - lower_jaw_zone(p)) & reach
    upper = jaw_outer(p)
    lo = float(np.degrees(stop_angle(p)))
    hi = float(np.degrees(beak_limit_angle(travel(p)[0], p)))
    worst, worst_head = (1e9, None), (1e9, None)
    for a in np.linspace(lo, hi, n):
        moved = Rot(Z=float(a)) * upper
        d = moved.distance_to(lower_jaw)
        if d < worst[0]:
            worst = (d, float(a))
        d = moved.distance_to(head) if head.faces() else 1e9
        if d < worst_head[0]:
            worst_head = (d, float(a))
    disc_x = float(np.sqrt(p.head_radius ** 2 - p.cover_edge ** 2))
    window = polygon([(p.throat_x + 6, p.cover_edge - 40), (disc_x, p.cover_edge - 40),
                      (disc_x, p.cover_edge), (p.throat_x + 6, p.cover_edge)])
    closed = Rot(Z=lo) * upper
    crossing = closed & window
    crossing_area = sum(f.area for f in crossing.faces()) if crossing else 0.0
    out = {'min_gap_to_lower_jaw_mm': round(worst[0], 2),
           'at_jaw_angle_deg': round(worst[1], 2),
           'min_gap_to_other_reachable_frame_mm': round(worst_head[0], 2),
           'closed_tip_gap_mm': round(tip_gap(p, lo), 2),
           'jaw_below_window_edge_mm2': round(crossing_area, 3),
           'window_edge_clearance_mm': round(closed.distance_to(window), 2)}
    check(worst[0] >= p.tip_gap - 0.05,
          f'upper jaw comes within {worst[0]:.2f} mm of the lower jaw (pinch/shear)')
    check(worst_head[0] >= p.pinch_gap - 0.05,
          f'upper jaw comes within {worst_head[0]:.2f} mm of reachable frame (pinch/shear)')
    check(crossing_area < 1e-3, 'upper jaw crosses the floor/lid window edge (scissor)')
    return out


# ---------------------------------------------------------------------------
def motion_sweep(p: GripperParams, n: int) -> dict:
    """Exact pairwise interference and clearances through the stroke, with the
    beak resting and sprung to its hard limit."""
    frame, lid = PARTS['frame'](p), PARTS['lid'](p)
    hub0, beak0 = PARTS['jaw-hub'](p), PARTS['upper-jaw'](p)
    ring0, slider0 = PARTS['jaw-spring'](p), PARTS['thumb-slider'](p)
    bx, by = detent_bump_centre(p)
    bump_zone = prism(circle(bx, by, 2.2), -1, p.gap + 1)
    limit = beak_limit_beta(p)
    s0, s1 = travel(p)
    positions = np.unique(np.concatenate([np.linspace(s0, s1, n), stroke(p),
                                          [dwell_start(p)]]))
    stop_deg = float(np.degrees(stop_angle(p)))
    rows, worst = [], {}

    preload_vol = p.strut_preload * p.strut_width * (p.jaw_thickness - 0.4)

    def record(row, key, A, B, *, contact_ok=False):
        vol = overlap(A, B)
        gap = A.distance_to(B) if vol < EPS_VOL else 0.0
        row[key] = {'overlap_mm3': round(vol, 4), 'gap_mm': round(gap, 3)}
        if contact_ok is None:
            # The strut is modelled at its printed (preloaded) length: it must
            # overlap its hub face by exactly the preload, and nothing else.
            check(vol <= preload_vol * 1.3 + 0.05,
                  f"s={row['s']:.2f}: strut overlaps the hub by {vol:.2f} mm³ "
                  f"(preload accounts for {preload_vol:.2f})")
            return
        if contact_ok:
            check(vol < EPS_VOL, f"s={row['s']:.2f}: {key} interferes at a designed contact")
            return
        w = worst.setdefault(key, {'max_overlap_mm3': 0.0, 'min_gap_mm': 99.0})
        w['max_overlap_mm3'] = max(w['max_overlap_mm3'], vol)
        w['min_gap_mm'] = min(w['min_gap_mm'], gap)

    for s in positions:
        h = float(np.degrees(hub_angle(s, p)))
        rest = float(np.degrees(physical_angle(s, p)))
        sprung = h + limit
        hub = Rot(Z=h) * hub0
        ring = Rot(Z=h) * ring0
        slider = Pos(float(s), 0, 0) * slider0
        slider_body = slider - (Pos(float(s), 0, 0) * bump_zone)
        row = {'s': round(float(s), 2), 'hub_deg': round(h, 2), 'beak_rest_deg': round(rest, 2),
               'beak_limit_deg': round(sprung, 2)}
        record(row, 'frame|hub', frame, hub)
        record(row, 'lid|hub', lid, hub)
        record(row, 'hub|slider', hub, slider)
        record(row, 'frame|slider', frame, slider_body)
        record(row, 'lid|slider', lid, slider)
        record(row, 'frame|spring', frame, ring)
        record(row, 'hub|spring', hub, ring, contact_ok=None)
        record(row, 'slider|spring', slider, ring)
        for state, angle in (('rest', rest), ('sprung', sprung)):
            beak = Rot(Z=angle) * beak0
            near_stop = angle < stop_deg + 2.0
            record(row, f'frame|beak-{state}', frame, beak, contact_ok=near_stop)
            record(row, f'lid|beak-{state}', lid, beak)
            record(row, f'beak-{state}|slider', beak, slider)
            # Resting on the hub's catch, or sprung to the hood: designed contacts.
            record(row, f'hub|beak-{state}', hub, beak, contact_ok=True)
        rows.append(row)
        print(f"  s={s:6.2f} hub={h:5.1f} beak={rest:5.1f}..{sprung:5.1f}  " + '  '.join(
            f"{k}={v['gap_mm']:.2f}" for k, v in row.items() if isinstance(v, dict)), flush=True)
    for key, w in worst.items():
        check(w['max_overlap_mm3'] < EPS_VOL, f'{key}: parts interfere during the stroke '
                                               f'({w["max_overlap_mm3"]:.3f} mm³)')
    check(worst['hub|slider']['min_gap_mm'] >= p.slot_clearance - 0.05,
          'cam pin closer to the slot wall than the slot clearance')
    for key in ('lid|hub', 'lid|beak-rest', 'lid|beak-sprung', 'lid|slider', 'frame|slider',
                'frame|hub', 'frame|spring', 'frame|beak-rest', 'frame|beak-sprung',
                'beak-rest|slider', 'beak-sprung|slider'):
        check(worst[key]['min_gap_mm'] >= min(p.face_gap, p.slide_clearance) - 0.05,
              f'{key}: running clearance below the design value')
    return {'positions': rows, 'beak_limit_deg': round(limit, 2),
            'worst': {k: {kk: round(vv, 4) for kk, vv in w.items()} for k, w in worst.items()}}


def stops_report(p: GripperParams) -> dict:
    """Hard stops engage just past each end; the throat stop catches closing loads."""
    frame = PARTS['frame'](p)
    slider0 = PARTS['thumb-slider'](p)
    bx, by = detent_bump_centre(p)
    bump_zone = prism(circle(bx, by, 2.2), -1, p.gap + 1)
    s0, s1 = travel(p)
    out = {}
    for name, s, beyond in (('open_stop', s0, s0 - 0.4), ('lock_stop', s1, s1 + 0.4)):
        at = overlap(frame, Pos(s, 0, 0) * (slider0 - bump_zone))
        past = overlap(frame, Pos(beyond, 0, 0) * (slider0 - bump_zone))
        out[name] = {'slider_x': round(s, 2), 'overlap_at_stop_mm3': round(at, 4),
                     'overlap_0.4mm_past_mm3': round(past, 3)}
        check(at < EPS_VOL, f'{name}: slider interferes at its stop')
        check(past > 0.5, f'{name}: nothing stops the slider 0.4 mm past its travel')
    # Throat stop, in the plane (exact; 3D booleans are unreliable on this
    # shallow, near-coincident contact): the pad touches the resting beak and
    # is overlapped as soon as the beak is pushed 0.4 degrees past it.
    from parts.frame import jaw_outer, stop_pad
    a = float(np.degrees(stop_angle(p)))
    pad, beak = stop_pad(p), jaw_outer(p)
    def area(face):
        return sum(f.area for f in face.faces()) if face else 0.0
    out['closing_stop'] = {
        'stop_angle_deg': round(a, 3),
        'overlap_at_stop_mm2': round(area(pad & (Rot(Z=a) * beak)), 4),
        'gap_at_stop_mm': round((Rot(Z=a) * beak).distance_to(pad), 3),
        'overlap_0.4deg_past_mm2': round(area(pad & (Rot(Z=a - 0.4) * beak)), 3),
    }
    check(out['closing_stop']['overlap_at_stop_mm2'] < 1e-3, 'beak interferes with the stop at rest')
    check(out['closing_stop']['gap_at_stop_mm'] < 0.02, 'throat stop does not touch the resting beak')
    check(out['closing_stop']['overlap_0.4deg_past_mm2'] > 0.05,
          'throat stop does not catch the beak past closed')
    return out


def detent_report(p: GripperParams) -> dict:
    """Flexure detent: beam deflection and force along the stroke (analytic)."""
    E = 2000.0                                       # MPa, PETG
    L, w = p.detent_beam_length, p.detent_beam_width
    h = p.l2_top - p.l1_bottom                       # beam depth (full slider height)
    k = 3 * E * (h * w ** 3 / 12) / L ** 3           # N/mm at the bump
    play = 2 * p.slide_clearance                     # slider lifts to its top guide
    rib_top = p.slider_bottom - p.slide_clearance
    bump_bottom = p.slider_bottom - p.detent_bump
    deflection = max(0.0, rib_top - (bump_bottom + play))
    force = k * deflection
    stress = 3 * E * deflection * (w / 2) / L ** 2
    mu, flank = 0.25, radians(55)                    # notch flank where the bump climbs out
    escape = force * (np.tan(flank) + mu) / (1 - mu * np.tan(flank))
    out = {'beam_stiffness_n_per_mm': round(k, 2), 'deflection_mm': round(deflection, 2),
           'preload_n': round(force, 2), 'escape_force_n': round(float(escape), 1),
           'beam_stress_mpa': round(stress, 1)}
    check(0.3 <= deflection <= 1.2, 'detent deflection outside 0.3-1.2 mm')
    check(stress < 0.35 * PETG_INPLANE_MPA, 'detent beam stress too high for fatigue')
    return out


# ---------------------------------------------------------------------------
def form_report(p: GripperParams) -> dict:
    """Mouth fit and thin-wall checks for the reshaped body."""
    from scipy import ndimage
    from raster import mask
    jaws = {'lower jaw (floor + layer 1)': p.floor + p.l1_top,
            'upper jaw behind the slim front (layers 1 + 2)': p.l2_top - p.l1_bottom,
            'upper jaw in the mouth (layer-1 blade)': p.l1_top - p.l1_bottom,
            'jaw stack across the tips': p.floor + p.l1_top}
    l1, full = regions(p)
    thin = {}
    for name, face in (('layer-1 frame', l1), ('full-height frame', full)):
        xs, ys, m = mask(face, -180, 80, -45, 50, px=0.1)
        r = int(round(p.min_wall / 2 / 0.1)) - 1
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        opened = ndimage.binary_opening(m, xx * xx + yy * yy <= r * r)
        thin[name] = round(float((m & ~opened).sum()) * 0.01, 2)
    out = {'jaw_widths_mm': {k: round(v, 2) for k, v in jaws.items()},
           'body_thickness_mm': round(p.total_thickness, 2),
           'frame_area_thinner_than_min_wall_mm2': thin}
    for name, area in thin.items():
        check(area < 3.0, f'{name}: {area} mm² of wall thinner than {p.min_wall} mm')
    return out


def fastener_report(p: GripperParams) -> dict:
    _, full = regions(p)
    from parts.frame import lid_outline
    lid_face = lid_outline(p)
    engage = p.bolt_engagement
    sites = []
    for x, y in bolt_sites(p):
        if (x, y) == (0.0, 0.0):
            wall = p.pivot_pin_radius - M3_INSERT_BODY_RADIUS
        else:
            wall = radius_at(full, x, y) - M3_INSERT_BODY_RADIUS
        lid_margin = radius_at(lid_face, x, y)
        sites.append({'x': x, 'y': y, 'insert_wall_mm': round(wall, 2),
                      'lid_edge_distance_mm': round(lid_margin, 2)})
        check(lid_margin >= M3_COUNTERBORE_RADIUS + 1.5,
              f'bolt at ({x}, {y}) is not covered by the lid with margin')
        check(wall >= 1.6, f'insert boss at ({x}, {y}) has only {wall:.2f} mm wall')
    out = {'bolt': f'M3 x {M3_BOLT_LENGTH:g} cap head', 'count': len(sites),
           'lid_under_head_mm': round(p.lid - p.counterbore_depth, 2),
           'bolt_into_frame_mm': round(engage, 2), 'insert_length_mm': M3_INSERT_LENGTH,
           'pilot_depth_mm': M3_INSERT_PILOT_DEPTH, 'sites': sites}
    check(engage >= M3_INSERT_LENGTH, 'bolt does not pass fully through the insert')
    check(engage <= M3_INSERT_PILOT_DEPTH - 0.5, 'bolt bottoms in the pilot')
    return out


# ---------------------------------------------------------------------------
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
        check(result.max_cantilever_mm <= MAX_CANTILEVER,
              f'{name}: {result.max_cantilever_mm:.1f} mm unsupported cantilever')
        check(result.max_bridge_mm < 15,
              f'{name}: {result.max_bridge_mm:.1f} mm bridge')
        print(f'  {name}: {out[name]}', flush=True)
    return out


# ---------------------------------------------------------------------------
def strength_report(p: GripperParams, fish_kg: float, dynamic: float) -> dict:
    """Hand calculations for a fish hanging from, and thrashing on, the jaws."""
    g = 9.81
    F = fish_kg * g * dynamic                        # N at the jaw
    s_open, s_lock = stroke(p)
    tip = p.jaw_tip_x
    # Worst case: the whole load prying the upper jaw open at its tip.
    torque = F * tip                                 # N.mm about the pivot
    pin_force = torque / s_lock                      # cam pin, perpendicular to the slide
    pivot_force = F + pin_force
    def pin_bending(force, r, span):
        z = pi * (2 * r) ** 3 / 32
        return force * span / z                      # cantilever, load at mid-span
    out = {
        'design_load_n': round(F, 1), 'fish_kg': fish_kg, 'dynamic_factor': dynamic,
        'cam_pin_force_n': round(pin_force, 1),
        'cam_pin_root_stress_mpa': round(pin_bending(pin_force, p.cam_pin_radius,
                                                     p.layer_gap + p.jaw_thickness / 2), 1),
        'pivot_pin_force_n': round(pivot_force, 1),
        # Pivot pin: fixed in the floor, bolted to the lid: fixed-fixed, M = F L / 8.
        'pivot_pin_stress_mpa': round(pivot_force * p.gap / 8 /
                                      (pi * ((2 * p.pivot_pin_radius) ** 4 - 4.0 ** 4) /
                                       (32 * 2 * p.pivot_pin_radius)), 1),
    }
    # Beak: bending at sections along it, from the actual layer-2 (full-depth)
    # and layer-1-only extents of the beak profile.
    from parts.jaw import blade_thickness
    l1_w = p.slide_thickness
    worst_beak = 0.0
    from parts.frame import stop_front
    for x in (stop_front(p), 16.0, 20.0, 24.0, 32.0, 40.0, 44.0, 48.0, 52.0, 56.0):
        d_full = section_depth(beak_l2_face(p), x)
        d_l1 = max(section_depth(beak_l1_face(p), x) - d_full, 0.0)
        full_w = blade_thickness(p, x) if x > p.beak_slim_x - (p.l2_top - p.l1_top) else p.l2_top - p.l1_bottom
        if x >= p.beak_slim_x:
            d_full, d_l1, full_w = section_depth(beak_l1_face(p), x), 0.0, p.l1_top - p.l1_bottom
        z = (full_w * d_full ** 2 + l1_w * d_l1 ** 2) / 6
        worst_beak = max(worst_beak, F * (tip - x) / z if z else 1e9)
    out['upper_jaw_root_stress_mpa'] = round(worst_beak, 1)
    # Lower jaw at the throat face: floor + layer 1 wide, aperture to jaw bottom deep.
    lower_depth = p.aperture_bottom - p.lower_jaw_bottom
    lower_width = p.floor + p.l1_top
    out['lower_jaw_root_stress_mpa'] = round(F * (tip - p.throat_x - 6) /
                                             (lower_width * lower_depth ** 2 / 6), 1)
    check(out['cam_pin_root_stress_mpa'] < 0.5 * PETG_INTERLAYER_MPA, 'cam pin overstressed')
    check(out['pivot_pin_stress_mpa'] < 0.5 * PETG_INTERLAYER_MPA, 'pivot pin overstressed')
    check(out['upper_jaw_root_stress_mpa'] < 0.5 * PETG_INPLANE_MPA, 'upper jaw overstressed')
    check(out['lower_jaw_root_stress_mpa'] < 0.5 * PETG_INPLANE_MPA, 'lower jaw overstressed')
    return out


def section_depth(face, x: float) -> float:
    """Total height (Y) of a planar face cut by the vertical line at ``x``."""
    from shapes import polygon
    strip = face & polygon([(x - 0.05, -100), (x + 0.05, -100), (x + 0.05, 100), (x - 0.05, 100)])
    return sum(f.area for f in strip.faces()) / 0.1 if strip else 0.0


def buoyancy_report(p: GripperParams, walls_mm=1.6, skins_mm=1.0, infill=0.15) -> dict:
    """Printed mass vs displaced volume, assuming sealed perimeters."""
    total_volume = mass = 0.0
    per = {}
    for name, make in PARTS.items():
        shape = make(p)
        v = shape.volume
        surface = sum(f.area for f in shape.faces())
        shell = min(v, surface * (walls_mm + skins_mm) / 2)
        m = PETG_DENSITY * (shell + infill * (v - shell)) / 1000
        per[name] = {'volume_cm3': round(v / 1000, 1), 'mass_g': round(m, 1)}
        total_volume += v / 1000
        mass += m
    hardware = 5 * (1.0 + 0.6)                         # g: M3 x 10 bolts + brass inserts
    mass += hardware
    out = {'parts': per, 'hardware_g': hardware, 'mass_g': round(mass, 1),
           'displacement_g_freshwater': round(total_volume, 1),
           'reserve_buoyancy_g': round(total_volume - mass, 1),
           'assumes': f'{walls_mm} mm walls, {skins_mm} mm top/bottom, {infill:.0%} infill, sealed'}
    return out


# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--positions', type=int, default=31)
    parser.add_argument('--skip-print', action='store_true')
    args = parser.parse_args()
    p = GripperParams.from_overrides(args.set)
    report = {'parameters_changed': p.changed()}
    print('Kinematics'); report['kinematics'] = kinematic_report(p)
    report['kinematics']['open_tip_gap_mm'] = round(tip_gap(p, p.open_angle), 1)
    print(' ', report['kinematics'])
    print('Form'); report['form'] = form_report(p); print(' ', report['form'])
    print('Pinch'); report['pinch'] = pinch_report(p); print(' ', report['pinch'])
    print('Spring'); report['spring'] = spring_report(p); print(' ', report['spring'])
    print('Retention'); report['retention'] = retention_report(p)
    print(' ', report['retention']['chins'])
    print('Fasteners'); report['fasteners'] = fastener_report(p); print(' ', report['fasteners'])
    print('Detent'); report['detent'] = detent_report(p); print(' ', report['detent'])
    print('Stops'); report['stops'] = stops_report(p); print(' ', report['stops'])
    print('Motion sweep'); report['motion'] = motion_sweep(p, args.positions)
    print(' ', report['motion']['worst'])
    if not args.skip_print:
        print('Printability'); report['print'] = print_report(p)
    print('Strength'); report['strength'] = strength_report(p, fish_kg=4.0, dynamic=2.0)
    print(' ', report['strength'])
    print('Buoyancy'); report['buoyancy'] = buoyancy_report(p); print(' ', report['buoyancy'])
    report['failures'] = FAILURES
    out = paths.build_dir(p) / 'reports'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'validation.json').write_text(json.dumps(report, indent=2))
    print(f'\n{len(FAILURES)} failure(s); report: {(out / "validation.json").relative_to(paths.ROOT)}')
    raise SystemExit(1 if FAILURES else 0)


if __name__ == '__main__':
    main()
