"""Simulate the spooler and check fits, motion, brake, strength and printing.

Run ``build.py`` first (the print checks read its STL exports). ``--set``
overrides apply as in build.py. Writes ``build/reports/validation.json`` and
exits non-zero on any failed check.

* Static fit: every pair of parts is intersected as exact B-rep solids in
  both loads (printed spool + crank, commercial spool + cones), dial at zero.
  The only overlaps allowed are designed press fits: heat-set inserts in
  their pilots, the thumb knob's crush ribs on its cap head.
* Rotation: the rotor (spindle, sleeve, drum, cap nut, spool, collar,
  thumbscrew, crank) is turned through 360° in 15° steps. At each step the
  exact minimum distance from every moving part to every stationary part
  (plates, clamp, dial, joint bolts, table) is measured.
* Dial: the cam and knob are swept through the dial range. They must clear
  everything except the brake leaf. The leaf overlap must sit on its top
  face and equal the designed lift (the rigid CAD leaf stands in for the
  deflected one). The knob's stop lug must clear the groove inside the range
  and hit its ends just outside it.
* Brake, strength, clamp, fasteners, capacity, heat: closed-form models
  from the same parameters (see brake.py and the README).
"""
from __future__ import annotations

import argparse
import json
from math import pi, sqrt

import numpy as np

import paths
from assembly import SHOP_SPOOLS, TABLE_T, CommercialSpool, make_assembly
from parts.rotor import adapter_for
from brake import MU, brake_curve, drag_torque, leaf_ei, lift, self_locking_margin
from build import PREFIX
from build123d import Pos
from cad_assembly import Component
from cad_printability import analyse as analyse_print
from fasteners import M3_HEAD_HEIGHT, M3_INSERT_LENGTH
from params import SpoolerParams
from parts import PARTS
from parts.spool import spool_overall
from parts.stand import (CLAMP_HANDLE_H, CLAMP_SCREW_LEN, arm, clamp_screw_at, clamp_screw_tip, jaw_bottom, nut_bottom,
                         jaw_top)
from shapes import cyl_x

EPS_VOL = 1e-3
FAILURES: list[str] = []

ROTATING = {'spindle', 'sleeve', 'drum-ring', 'cap-nut', 'spool-core', 'spool-cap', 'collar', 'thumb-knob',
            'cone', 'cam-sleeve', 'filler-spool', 'line', 'crank-arm'}
ROTATING_NAMES = {'thumbscrew'}
# Parts whose shape is not axisymmetric, so the clearance must be swept.
SWEPT = {'crank-arm', 'spindle', 'thumb-knob', 'thumbscrew',
         'collar'}
PETG_DENSITY = 1.27
PETG_INPLANE_MPA = 40.0      # along the layers (Ultimaker 38.5, Bambu bending 65)
PETG_LAYER_MPA = 19.0        # across layers (Ultimaker Z)
PETG_SHEAR_MPA = 22.0        # in-plane shear, taken as 0.55 x tensile


def check(condition, description):
    if not condition:
        FAILURES.append(description)
        print(f'  FAIL: {description}')
    return bool(condition)


def is_rotating(c: Component) -> bool:
    return c.part_name in ROTATING or c.name in ROTATING_NAMES


def overlap(a, b) -> float:
    try:
        common = a & b
    except Exception:
        common = a & (Pos(1e-3, 1e-3, 0) * b)
    return 0.0 if common is None else sum(s.volume for s in common.solids())


def bbox_gap(a, b) -> float:
    A, B = a.bounding_box(), b.bounding_box()
    dx = max(A.min.X - B.max.X, B.min.X - A.max.X, 0)
    dy = max(A.min.Y - B.max.Y, B.min.Y - A.max.Y, 0)
    dz = max(A.min.Z - B.max.Z, B.min.Z - A.max.Z, 0)
    return sqrt(dx * dx + dy * dy + dz * dz)


TAPPED_HOSTS = {'rear-plate', 'front-plate', 'dial-cam'}   # parts an M3 cuts its own thread in (fixings='tapped')


def press_fit(a: Component, b: Component, p: SpoolerParams) -> bool:
    """Designed interference: inserts in pilots, the cap head heat-set into the thumb knob,
    and (self-tapping) a bolt's thread cutting into its printed pilot."""
    names = {a.part_name, b.part_name}
    if 'insert' in names:
        return True
    if p.fixings == 'tapped' and 'bolt' in names and names & TAPPED_HOSTS:
        return True
    return names == {'thumb-knob', 'bolt'}


# ---------------------------------------------------------------------------
LOADS = ('printed', 'printed-guide') + tuple(SHOP_SPOOLS)
SWEEP_LOADS = ('printed',) + tuple(SHOP_SPOOLS)       # the guide has its own kinematic sweep


def load_assembly(p: SpoolerParams, load: str, **kw):
    if load == 'printed':
        return make_assembly(p, load='printed', crank=True, **kw)
    if load == 'printed-guide':
        return make_assembly(p, load='printed', crank=True, guide=True, **kw)
    return make_assembly(p, load='commercial', crank=False, commercial=SHOP_SPOOLS[load], **kw)


def static_fit(p: SpoolerParams) -> dict:
    out = {}
    for load in LOADS:
        asm = load_assembly(p, load, dial=0.0)
        comps = [c for c in asm.components if c.part_name != 'table']
        worst = []
        pairs = 0
        for i, a in enumerate(comps):
            for b in comps[i + 1:]:
                if bbox_gap(a.shape, b.shape) > 0 or press_fit(a, b, p):
                    continue
                pairs += 1
                v = overlap(a.shape, b.shape)
                if v > EPS_VOL:
                    worst.append((a.name, b.name, round(v, 3)))
        for a, b, v in worst:
            check(False, f'{load}: {a} overlaps {b} by {v} mm³')
        out[load] = {'pairs_intersected': pairs, 'overlaps': worst}
        print(f'  static fit ({load}): {pairs} touching pairs intersected, {len(worst)} overlaps')
    return out


# Designed running clearances (mm) between a moving and a stationary part.
RUNNING_MIN = {
    ('sleeve', 'front-plate'): 0.18, ('sleeve', 'rear-plate'): 0.18,
    ('cap-nut', 'rear-plate'): 0.18,
    ('drum-ring', 'rear-plate'): 0.5, ('drum-ring', 'front-plate'): 0.4,   # front plate carries the shoe
}
DEFAULT_RUNNING = 0.8


def running_clearance(p: SpoolerParams, steps: int = 24) -> dict:
    """Build each load once; turn the moving shapes about the spindle axis.
    Axisymmetric movers are measured at one angle; the rest at every step."""
    from build123d import Rot
    ys, zs = p.axis
    results = {}
    for load in SWEEP_LOADS:
        asm = load_assembly(p, load, theta=0.0)
        fixed = [c for c in asm.components if not is_rotating(c)]
        movers = [c for c in asm.components if is_rotating(c)]
        worst: dict[tuple[str, str], float] = {}
        for k in range(steps):
            theta = 360.0 * k / steps
            turn = Pos(0, ys, zs) * Rot(X=theta) * Pos(0, -ys, -zs)
            for m in movers:
                if k > 0 and m.part_name not in SWEPT and m.name not in SWEPT:
                    continue
                shape = turn * m.shape if k else m.shape
                for f in fixed:
                    if bbox_gap(shape, f.shape) > 12.0:
                        continue
                    d = shape.distance_to(f.shape)
                    key = (m.part_name if m.part_name != 'bolt' else m.name, f.part_name)
                    worst[key] = min(worst.get(key, 1e9), d)
        rows = []
        for (mp, fp), d in sorted(worst.items(), key=lambda kv: kv[1]):
            need = RUNNING_MIN.get((mp, fp), DEFAULT_RUNNING)
            ok = check(d >= need - 1e-6, f'{load}: {mp} comes within {d:.2f} mm of {fp} (needs {need})')
            rows.append({'moving': mp, 'stationary': fp, 'min_mm': round(d, 3), 'required_mm': need, 'ok': ok})
        results[load] = rows[:14]
        print(f'  running clearance ({load}): tightest ' +
              ', '.join(f"{r['moving']}/{r['stationary']} {r['min_mm']}" for r in rows[:6]))
    return results


def drill_envelope(p: SpoolerParams) -> dict:
    """A 13 mm keyless chuck (Ø45, 55 long) and a Ø65 gearbox behind it."""
    ys, zs = p.axis
    x0 = p.x_cap_rear - 1.5
    chuck = cyl_x(22.5, x0 - 55, x0, ys, zs) + cyl_x(32.5, x0 - 160, x0 - 55, ys, zs)
    asm = make_assembly(p, load='printed', crank=False)
    worst = 1e9
    who = ''
    for c in asm.components:
        if is_rotating(c):
            continue
        d = chuck.distance_to(c.shape)
        if d < worst:
            worst, who = d, c.name
    grip = p.x_cap_rear - p.x_stub_end
    check(worst >= 1.0, f'drill chuck comes within {worst:.2f} mm of {who}')
    check(grip >= 25.0, f'only {grip:.1f} mm of drive stub for the chuck jaws')
    corners = 2 * p.hex_corner_r
    check(corners <= 10.0, f'stub across corners {corners:.2f} mm exceeds a 10 mm chuck')
    print(f'  drill: chuck clears stationary parts by {worst:.1f} mm ({who}); stub grip {grip:.1f} mm, '
          f'across corners {corners:.2f} mm')
    return {'min_clearance_mm': round(worst, 2), 'nearest': who, 'stub_grip_mm': round(grip, 1),
            'stub_across_corners_mm': round(corners, 2)}


# ---------------------------------------------------------------------------
def dial_sweep(p: SpoolerParams) -> dict:
    a = arm(p)
    asm0 = make_assembly(p, load='printed', crank=False, hardware=False, table=False)
    fixed = {c.name: c for c in asm0.components if c.part_name in ('rear-plate', 'front-plate', 'drum-ring')}
    rows = []
    for dial in np.arange(0, p.cam_sweep + 1, 25.0):
        asm = make_assembly(p, load='printed', crank=False, hardware=False, table=False, dial=float(dial))
        cam = next(c.shape for c in asm.components if c.part_name == 'dial-cam')
        knob = next(c.shape for c in asm.components if c.part_name == 'dial-knob')
        d_rear = min(cam.distance_to(fixed['rear-plate'].shape), knob.distance_to(fixed['rear-plate'].shape))
        d_drum = cam.distance_to(fixed['drum-ring'].shape)
        common = cam & fixed['front-plate'].shape
        vol = 0.0 if common is None else sum(s.volume for s in common.solids())
        expect = float(lift(p, [dial])[0])
        if vol > EPS_VOL:
            bb = common.bounding_box()
            depth = a.top - bb.min.Z
            on_leaf = bb.max.Z <= a.top + 1e-3 and bb.min.Z >= a.bottom and \
                min(abs(bb.min.Y - a.cam_y), abs(bb.max.Y - a.cam_y)) < 12
        else:
            depth, on_leaf = 0.0, True
        check(d_rear >= 0.15, f'dial {dial:.0f}: cam/knob within {d_rear:.2f} mm of the rear plate')
        check(d_drum >= 3.0, f'dial {dial:.0f}: cam within {d_drum:.2f} mm of the drum ring')
        check(on_leaf, f'dial {dial:.0f}: cam overlaps the front plate away from the leaf top')
        check(abs(depth - expect) < 0.12, f'dial {dial:.0f}: leaf push {depth:.2f} mm vs designed lift {expect:.2f}')
        rows.append({'dial_deg': float(dial), 'lift_mm': round(expect, 3), 'cad_push_mm': round(depth, 3),
                     'rear_plate_clearance_mm': round(d_rear, 3)})
    # The stop lug: free inside the range, blocked just outside it.
    stops = {}
    for dial in (-12.0, p.cam_sweep + 12.0):
        asm = make_assembly(p, load='printed', crank=False, hardware=False, table=False, dial=dial)
        knob = next(c.shape for c in asm.components if c.part_name == 'dial-knob')
        stops[dial] = overlap(knob, fixed['rear-plate'].shape)
    check(all(v > EPS_VOL for v in stops.values()), 'dial stop lug does not stop the dial outside its range')
    print(f'  dial sweep: 0-{p.cam_sweep:.0f}° clear except the leaf; CAD push matches lift to 0.12 mm; '
          f'stops engage at -12° and {p.cam_sweep + 12:.0f}°')
    return {'samples': rows, 'stop_overlap_mm3': {str(k): round(v, 2) for k, v in stops.items()}}


def brake_report(p: SpoolerParams) -> dict:
    s = brake_curve(p)
    T = drag_torque(p, s.shoe_force)
    full_r = p.spool_line_od / 2
    empty_r = p.spool_core_d / 2
    com = CommercialSpool()
    i_max = -1
    out = {
        'leaf_EI_Nmm2': round(leaf_ei(p)),
        'shoe_contacts_at_dial_deg': s.contact_dial,
        'max_shoe_force_N': round(float(s.shoe_force[i_max]), 1),
        'max_cam_force_N': round(float(s.cam_force.max()), 1),
        'max_leaf_stress_MPa': round(float(s.stress.max()), 1),
        'drag_torque_Nm_at_mu': {f'{mu}': round(float(drag_torque(p, s.shoe_force[i_max], mu)) / 1000, 3)
                                 for mu in MU},
        'max_line_tension_N': {
            'printed_full': round(float(T[i_max] / full_r), 1),
            'printed_empty': round(float(T[i_max] / empty_r), 1),
            'shop_16mm_full': round(float(T[i_max] / (com.line_d / 2)), 1),
            'shop_16mm_empty': round(float(T[i_max] / (com.barrel_d / 2)), 1),
        },
        'self_locking_margin_mu0.2': round(self_locking_margin(p), 2),
    }
    dial_for = {}
    for target in (2.0, 5.0):        # Shimano: mono 1.5-3 N, braid 4-6 N
        idx = np.flatnonzero(T / full_r >= target)
        dial_for[f'{target:g}N_full_spool'] = float(s.dial[idx[0]]) if len(idx) else None
    out['dial_for_tension_deg'] = dial_for
    sens = {}
    from brake import effective_gap
    g_eff = effective_gap(p)
    out['effective_shoe_gap_mm'] = round(g_eff, 2)
    for g in (g_eff - 0.2, g_eff + 0.2):
        sg = brake_curve(p, gap0=g)
        sens[f'gap={g:.1f}'] = {'contact_dial_deg': sg.contact_dial,
                                 'max_tension_full_N': round(float(drag_torque(p, sg.shoe_force[-1]) / full_r), 1)}
    out['gap_tolerance'] = sens
    check(out['max_leaf_stress_MPa'] <= 12.0, 'brake leaf stress above 12 MPa (creep / fatigue)')
    check(out['self_locking_margin_mu0.2'] >= 1.2, 'dial cam not self-locking with margin at mu = 0.2')
    check(out['max_line_tension_N']['printed_full'] >= 6.0, 'brake cannot reach 6 N on a full spool (braid)')
    check(s.contact_dial > 20, 'shoe touches the drum near dial zero: no free-spin setting')
    # Heat: filling with braid at 5 N, 0.8 m/s, for 3 minutes, into drum + shoe.
    power = 5.0 * 0.8
    drum_mass = PARTS['drum-ring'](p).volume / 1000 * PETG_DENSITY * 0.6
    area = 2 * pi * p.drum_r * (p.x_drum[1] - p.x_drum[0]) * 1e-6 + 2 * pi * p.drum_r ** 2 * 1e-6
    hA = 10.0 * area
    tau = drum_mass * 1.2 / hA
    rise = power / hA * (1 - np.exp(-180.0 / tau))
    out['heat_braid_5N_3min'] = {'power_W': power, 'drum_mass_g': round(drum_mass, 1),
                                 'lumped_rise_K_no_conduction': round(float(rise), 1)}
    check(rise < 45, 'brake drum could approach PETG Tg in a 3 minute braid fill')
    print(f"  brake: shoe touches at {s.contact_dial:.0f}°, max {out['max_shoe_force_N']} N shoe, "
          f"{out['max_line_tension_N']['printed_full']} N line (full) / {out['max_line_tension_N']['printed_empty']} N "
          f"(empty); leaf {out['max_leaf_stress_MPa']} MPa; self-lock x{out['self_locking_margin_mu0.2']}")
    return out


# ---------------------------------------------------------------------------
def strength_report(p: SpoolerParams) -> dict:
    a_side = p.hex_af / sqrt(3)
    I_hex = 5 * sqrt(3) / 16 * a_side ** 4
    Z_hex = I_hex / a_side
    Wt_hex = 0.188 * p.hex_af ** 3
    printed_centre = p.spool_flange_t + p.spool_width / 2
    com_centre = max(adapter_for(p, sp.bore_d)[1] + sp.width / 2 for sp in SHOP_SPOOLS.values())
    out = {}
    for label, lever in (('printed_spool', printed_centre), ('filler_spool', com_centre)):
        for F in (6.0, 20.0):
            sigma = F * lever / Z_hex
            out[f'spindle_bending_{label}_{F:g}N_MPa'] = round(sigma, 1)
            if F == 20.0:
                check(PETG_INPLANE_MPA / sigma >= 2.0, f'spindle bending SF < 2 at 20 N ({label})')
    T_allow = PETG_SHEAR_MPA * Wt_hex / 1000
    out['stub_torsion_capacity_Nm'] = round(T_allow, 2)
    out['despool_torque_Nm_5N_full_spool'] = round(5.0 * p.spool_line_od / 2 / 1000, 2)
    check(T_allow / (5.0 * p.spool_line_od / 2 / 1000) >= 5, 'drive stub torsion SF < 5 for stripping')
    # Line tied to the reel arbor coming tight under a drill: 10 lb mono breaks at ~44 N.
    out['torque_if_10lb_mono_snaps_tight_Nm'] = round(44.0 * p.spool_line_od / 2 / 1000, 2)
    # Sleeve: vertical print, bending across layers at the front bearing.
    ro, ri = p.journal_r - p.keyway_d, (p.hex_af / 2 + p.spindle_clearance) / np.cos(np.radians(30))
    Z_sleeve = pi * (ro ** 4 - ri ** 4) / (4 * ro)
    lever = (p.x_backstop - p.x_gap1) + com_centre
    sig = 20.0 * lever / Z_sleeve
    out['sleeve_layer_stress_20N_MPa'] = round(float(sig), 2)
    check(PETG_LAYER_MPA / sig >= 4, 'sleeve across-layer bending SF < 4')
    # Bearings: journal PV at 600 rpm with 20 N.
    v = pi * 2 * p.journal_r * 600 / 60 / 1000
    pressure = 20.0 / (2 * p.journal_r * p.plate) / 2
    out['journal_PV_MPa_m_s_600rpm_20N'] = round(pressure * v, 4)
    # Clamp: 300 N hand-tight. Spine and jaw are two 8 mm plates, in plane.
    F = 300.0
    z_sec = lambda depth: 2 * p.plate * depth ** 2 / 6
    m_spine = F * (p.clamp_y + p.spine / 2)
    out['clamp_spine_stress_300N_MPa'] = round(m_spine / z_sec(p.spine), 1)
    out['clamp_jaw_stress_300N_MPa'] = round(F * p.clamp_y / z_sec(p.jaw), 1)
    check(PETG_INPLANE_MPA / (m_spine / z_sec(p.spine)) >= 2.5, 'clamp spine SF < 2.5 at 300 N')
    check(PETG_INPLANE_MPA / (F * p.clamp_y / z_sec(p.jaw)) >= 2.5, 'clamp jaw SF < 2.5 at 300 N')
    print(f"  strength: spindle {out['spindle_bending_filler_spool_20N_MPa']} MPa at 20 N; stub {T_allow:.2f} N·m "
          f"capacity; clamp spine {out['clamp_spine_stress_300N_MPa']} / jaw {out['clamp_jaw_stress_300N_MPa']} MPa")
    return out


def thread_presence(p: SpoolerParams) -> dict:
    """Probe each threaded part along a line parallel to its axis at mid
    thread depth: a real thread is solid for part of every pitch. A missing
    ridge (OCCT can silently drop a helical sweep from a union) reads 0."""
    from build123d import Vector
    from parts.rotor import cap_nut_blank, sleeve_thread
    from parts.spool import _barrel_top, _thread_z0, cap_thickness
    from parts.stand import clamp_axis, clamp_thread
    c = p.thread_clearance
    major_s, pitch_s, z0_s, z1_s, depth_s = sleeve_thread(p)
    h_cap = -p.axial_play - p.x_cap_rear
    rt, pitch_t, depth_t = p.spool_thread_r, p.spool_thread_pitch, p.spool_thread_depth
    top = _barrel_top(p)
    major_c, pitch_c, depth_c = clamp_thread(p)
    xc, yc = clamp_axis(p)
    jb, jt = nut_bottom(p), jaw_top(p)
    # name: (axis x, y), probe radius, z range, pitch
    probes = {
        'sleeve': ((0, 0), major_s - depth_s / 2, (z0_s, z1_s - 0.4), pitch_s),
        'cap-nut': ((0, 0), major_s + c - depth_s / 2, (p.cap_wall, h_cap), pitch_s),
        'spool-core': ((0, 0), rt - depth_t / 2, (_thread_z0(p), top + cap_thickness(p) - 0.3), pitch_t),
        'spool-cap': ((0, 0), rt + c - depth_t / 2, (0, cap_thickness(p)), pitch_t),
        'clamp-screw': ((0, 0), major_c - depth_c / 2, (CLAMP_HANDLE_H + 2, CLAMP_HANDLE_H + CLAMP_SCREW_LEN - 2),
                        pitch_c),
        'clamp-nut': ((xc, yc), major_c + c - depth_c / 2, (jb, jt), pitch_c),
    }
    out = {}
    for name, ((ax, ay), r, (za, zb), pitch) in probes.items():
        shape = PARTS[name](p)
        za, zb = za + 1.5, zb - 1.5
        zs = np.arange(za, zb, pitch / 16)
        fr = []
        for ang in (0.0, pi):
            x, y = ax + r * np.cos(ang), ay + r * np.sin(ang)
            fr.append(float(np.mean([shape.is_inside(Vector(x, y, z)) for z in zs])))
        out[name] = {'solid_fraction_at_mid_depth': [round(f, 2) for f in fr], 'probe_length_mm': round(zb - za, 1)}
        check(all(0.25 <= f <= 0.75 for f in fr), f'{name} thread missing or malformed (solid fraction {fr})')
    print('  thread presence: ' + ', '.join(f"{n} {v['solid_fraction_at_mid_depth'][0]:.2f}" for n, v in out.items()))
    return out


def thread_report(p: SpoolerParams) -> dict:
    asm = make_assembly(p, load='printed', crank=False, hardware=False, table=False)
    get = {c.name: c.shape for c in asm.components}
    out = {'cap_nut_to_sleeve_mm': round(get['cap-nut'].distance_to(get['sleeve']), 3)}
    check(overlap(get['cap-nut'], get['sleeve']) < EPS_VOL, 'cap nut thread overlaps the sleeve')
    v = overlap(get['spool-cap'], get['spool-core'])
    out['spool_cap_on_core'] = {'overlap_mm3': round(v, 4),
                                'turns_to_remove': round((p.spool_flange_t + 3.0) / p.spool_thread_pitch, 1)}
    check(v < EPS_VOL, 'spool cap thread overlaps the core')
    nut = PARTS['clamp-nut'](p)
    for t in (p.table_min, TABLE_T, p.table_max):
        screw = clamp_screw_at(p, t)
        v = overlap(screw, nut)
        d = screw.distance_to(nut)
        check(v < EPS_VOL, f'clamp screw overlaps its nut at a {t:g} mm table')
        engaged = min(CLAMP_HANDLE_H + CLAMP_SCREW_LEN - 2, (jaw_top(p) - (-t - clamp_screw_tip(p)))) - max(
            CLAMP_HANDLE_H + 2, nut_bottom(p) - (-t - clamp_screw_tip(p)))
        handle_top = -t - clamp_screw_tip(p) + CLAMP_HANDLE_H + 3
        out[f'clamp_{t:g}mm'] = {'overlap_mm3': round(v, 4), 'min_gap_mm': round(d, 3),
                                 'engaged_thread_mm': round(engaged, 1),
                                 'handle_below_jaw_mm': round(jaw_bottom(p) - handle_top, 1)}
        check(engaged >= 8.0, f'clamp screw only {engaged:.1f} mm in its nut at a {t:g} mm table')
        check(jaw_bottom(p) - handle_top >= 3.0, f'clamp handle hits the jaw at a {t:g} mm table')
    # The nut must be held in Z by both plates (its keys in closed pockets):
    # the screw's reaction pushes it down, backing off pulls it up.
    plates = [PARTS['rear-plate'](p), PARTS['front-plate'](p)]
    travel = {}
    for sgn in (-1, 1):
        free = 0.0
        for dz in np.arange(0.1, 2.01, 0.1):
            moved = Pos(0, 0, sgn * dz) * nut
            if all(overlap(moved, pl) > EPS_VOL for pl in plates):
                break
            free = dz
        travel['down' if sgn < 0 else 'up'] = round(float(free), 2)
        check(free < 0.5, f'clamp nut free to slide {"down" if sgn < 0 else "up"} {free:.1f} mm: not held by both plates')
    out['clamp_nut_free_travel_mm'] = travel
    print(f"  threads: cap nut gap {out['cap_nut_to_sleeve_mm']} mm; clamp works {p.table_min:g}-{p.table_max:g} mm "
          f"tables; nut held in both plates (free travel {travel['down']} down / {travel['up']} up mm)")
    return out


def fastener_report(p: SpoolerParams) -> dict:
    """Thread engagement of each M3 (self-tapped pilot or heat-set insert),
    tip room in its pilot, and the wall around the pilot."""
    from fasteners import M3_INSERT_PILOT_RADIUS
    from parts.stand import ANCHOR_SEAT, BOSS_R
    tapped = p.fixings == 'tapped'

    def engaged(mouth, tip):
        length = mouth - tip
        return round(length if tapped else min(length, M3_INSERT_LENGTH), 2)

    out = {'fixings': p.fixings}
    xm = (p.x_gap0 + p.x_gap1) / 2
    tip = p.x_front - 5.0 - 20.0                       # joint bolt: seat at x_front - 5
    out['joint_M3x20'] = {'engagement_mm': engaged(xm, tip), 'tip_to_pilot_bottom_mm': round(tip - (xm - 9.0), 2),
                          'wall_mm': round(BOSS_R - p.fixing_pilot_r, 2)}
    tip = p.arm_x[0] + ANCHOR_SEAT - 20.0
    mouth = p.arm_x[0] - 0.2
    out['anchor_M3x20'] = {'engagement_mm': engaged(mouth, tip), 'tip_to_pilot_bottom_mm': round(tip - 1.0, 2)}
    # Dial: through the 2.8 mm knob floor and a 0.2 mm gap into the shaft end.
    shaft_in = 10.0 - (11.0 - 5.2 - M3_HEAD_HEIGHT - 0.2) - 0.2
    out['dial_M3x10'] = {'engagement_mm': round(shaft_in if tapped else min(shaft_in, M3_INSERT_LENGTH), 2),
                         'tip_to_pilot_bottom_mm': round(8.0 - shaft_in, 2),
                         'wall_mm': round(p.cam_shaft_r - p.fixing_pilot_r, 2)}
    # Guide bracket: M3 x 10, head seat 4 mm below the bracket face (X 42), into
    # the front plate's anchor block; pilot from X = x_front - 9.
    tip = p.x_front + 4.0 - 10.0
    out['guide_bracket_M3x10'] = {'engagement_mm': engaged(p.x_front, tip),
                                  'tip_to_pilot_bottom_mm': round(tip - (p.x_front - 9.0), 2)}
    # Thumbscrew (always a heat-set insert): reach past the collar's outer flat.
    from parts.rotor import thumb_knob_floor
    reach = 20.0 - thumb_knob_floor()
    flat = p.collar_af / 2 - (p.hex_af / 2 - p.spindle_clearance)        # spindle pushed to the far side
    out['thumbscrew_M3x20_insert'] = {'reach_past_collar_flat_mm': round(reach, 2),
                                      'needed_mm': round(flat, 2), 'spare_mm': round(reach - flat, 2)}
    need = 5.0 if tapped else 3.5           # a tapped PETG thread needs more length than an insert
    for name, row in out.items():
        if not isinstance(row, dict):
            continue
        if 'engagement_mm' in row:
            check(row['engagement_mm'] >= need, f'{name}: only {row["engagement_mm"]} mm of thread')
        if 'tip_to_pilot_bottom_mm' in row:
            check(row['tip_to_pilot_bottom_mm'] >= 0.5, f'{name}: bolt bottoms in its pilot')
        if 'wall_mm' in row:
            check(row['wall_mm'] >= 2.0, f'{name}: only {row["wall_mm"]} mm of wall around the pilot')
            # The pilot must also leave room to drill out for an insert later.
            check(row['wall_mm'] - (M3_INSERT_PILOT_RADIUS - p.fixing_pilot_r) >= 1.6,
                  f'{name}: too thin to drill out for an insert later')
    check(out['thumbscrew_M3x20_insert']['spare_mm'] >= 0.3, 'thumbscrew cannot reach the spindle flat')
    print(f'  fasteners ({p.fixings}): ' + ', '.join(
        f"{k} {v.get('engagement_mm', v.get('spare_mm'))}" for k, v in out.items() if isinstance(v, dict)))
    return out


def shop_spool_report(p: SpoolerParams) -> dict:
    """Which adapter centres each bore, how well, and how wide a spool fits."""
    rows, gaps = [], []
    room = p.front_length - p.collar_length - 2.0
    for bore in np.arange(9.0, 60.01, 0.5):
        kind, seat, err = adapter_for(p, float(bore))
        if kind is None:
            gaps.append(float(bore))
            continue
        rows.append({'bore_mm': float(bore), 'adapter': kind, 'centring_error_mm': round(float(err), 2),
                     'max_width_mm': round(room - 2 * seat, 1)})
    covered = [r['bore_mm'] for r in rows]
    lo, hi = min(covered), max(covered)
    inner_gaps = [g for g in gaps if lo < g < hi]
    check(lo <= 9.5 and hi >= 56.0, f'shop spool bores only covered from Ø{lo} to Ø{hi}')
    check(not inner_gaps, f'no adapter centres bores {inner_gaps}')
    worst = max(r['centring_error_mm'] for r in rows)
    check(worst <= 0.9, f'a shop spool can sit {worst} mm off centre')
    check(min(r['max_width_mm'] for r in rows) >= 54, 'some bore leaves room for less than a 54 mm wide spool')
    ranges = {}
    for r in rows:
        k = r['adapter']
        lo_, hi_ = ranges.get(k, (r['bore_mm'], r['bore_mm']))
        ranges[k] = (min(lo_, r['bore_mm']), max(hi_, r['bore_mm']))
    by = {k: {'bores_mm': f'{a:g}-{b:g}',
              'max_centring_error_mm': max(r['centring_error_mm'] for r in rows if r['adapter'] == k),
              'min_spool_width_room_mm': min(r['max_width_mm'] for r in rows if r['adapter'] == k)}
          for k, (a, b) in ranges.items()}
    print('  shop spools: ' + '; '.join(f"{k} Ø{v['bores_mm']} (±{v['max_centring_error_mm']} mm, "
                                         f"spools up to {v['min_spool_width_room_mm']:.0f} mm wide)"
                                         for k, v in by.items()))
    return {'adapters': by, 'table': rows[::4]}


def capacity_report(p: SpoolerParams) -> dict:
    R, r, w = p.spool_line_od / 2, p.spool_core_d / 2, p.spool_width
    vol = pi * (R * R - r * r) * w
    lines = {'10 lb mono (0.28 mm)': 0.28, '20 lb mono (0.41 mm)': 0.41, '25 lb mono (0.46 mm)': 0.46,
             '20 lb braid (0.23 mm)': 0.23, '30 lb braid (0.28 mm)': 0.28}
    yd = {k: int(vol * 0.78 / (pi * d * d / 4) / 914.4) for k, d in lines.items()}
    check(yd['20 lb mono (0.41 mm)'] >= 300, 'printed spool holds less than 300 yd of 20 lb mono')
    ys, zs = p.axis
    max_flange = 2 * sqrt(ys * ys + (zs - 2.0) ** 2)
    print(f"  capacity: {vol / 1000:.0f} cm³ winding volume; {yd['20 lb mono (0.41 mm)']} yd of 20 lb mono; "
          f'filler spools up to Ø{max_flange:.0f} clear the table')
    return {'winding_volume_cm3': round(vol / 1000, 1), 'yards_at_0.78_packing': yd,
            'max_filler_flange_mm': round(max_flange)}


def guide_report(p: SpoolerParams, steps: int = 48) -> dict:
    """Traverse guide: kinematics, lay evenness, and a sweep through one turn
    with the slider driven by the cam (exact B-rep distances)."""
    from build123d import Rot
    from parts import guide as G
    ys, zs = p.axis
    out = {}
    # --- Kinematics -------------------------------------------------------
    phi = np.linspace(0, 360, 7201)
    u = G.traverse(p, phi)
    du = np.gradient(u, np.radians(phi))               # mm per rad
    r_contact = p.cam_r - p.cam_groove_depth / 2
    out['stroke_mm'] = round(float(u.max() - u.min()), 2)
    out['max_pressure_angle_deg'] = round(float(np.degrees(np.arctan(np.abs(du).max() / r_contact))), 1)
    eye = G.pin_x(p, phi) + G.eyelet_offset(p)
    barrel = (p.x_backstop + p.spool_flange_t, p.x_backstop + p.spool_flange_t + p.spool_width)
    out['eyelet_range_mm'] = [round(float(eye.min()), 2), round(float(eye.max()), 2)]
    out['barrel_mm'] = [round(barrel[0], 2), round(barrel[1], 2)]
    check(eye.min() >= barrel[0] + 1.0 and eye.max() <= barrel[1] - 1.0, 'eyelet runs onto a flange')
    for r in (p.spool_core_d / 2, p.spool_line_od / 2):
        out[f'cross_angle_deg_at_r{r:.0f}'] = round(float(np.degrees(np.arctan(np.abs(du).max() / r))), 1)
    check(out['max_pressure_angle_deg'] <= 25, 'cam groove too steep for the follower')
    # Lay evenness: line laid per unit axial length is proportional to the
    # time the eyelet spends there (spool turning steadily).
    hist, edges = np.histogram(eye, bins=np.arange(barrel[0], barrel[1] + 0.25, 0.25))
    mid = hist[(edges[:-1] > eye.min() + 2) & (edges[1:] < eye.max() - 2)]
    ends = hist.max()
    out['lay_end_band_vs_middle'] = round(float(ends / mid.mean()), 2)
    in_end = (eye < eye.min() + 1.0) | (eye > eye.max() - 1.0)
    out['share_of_line_within_1mm_of_each_end_pct'] = round(float(in_end.mean() * 100), 1)
    # Dynamics: slider mass, reversal acceleration, follower sliding speed.
    slider_g = PARTS['guide-slider'](p).volume / 1000 * PETG_DENSITY * 0.8
    v_turn = p.guide_stroke / (0.5 - p.cam_blend / 2)        # mm per turn on the ramps
    for rpm in (120, 200, 600):
        f = rpm / 60.0
        v = v_turn * f / 1000                                  # m/s
        a = v / (p.cam_blend / 2 / f)                          # m/s^2 in the reversal
        out[f'at_{rpm}rpm'] = {'slider_speed_m_s': round(v, 2), 'reversal_accel_m_s2': round(a, 1),
                               'inertia_force_N': round(slider_g / 1000 * a, 2),
                               'follower_sliding_m_s': round(2 * np.pi * r_contact * f / 1000, 2)}
    out['slider_mass_g'] = round(slider_g, 1)
    check(out['at_200rpm']['inertia_force_N'] < 1.0, 'guide slider hammers at 200 rpm')
    # Follower stem bending (in-plane: the slider prints on its side), 3 N.
    stem = p.rail_height - p.cam_r                 # fin below the bridge to the cone base
    w, t = 2 * (0.3 + p.cam_groove_depth - 0.4 + 0.3), 2 * p.fin_half
    sig = 3.0 * stem / (t * w ** 2 / 6)
    out['follower_stem_mm'] = round(stem, 1)
    out['follower_stress_3N_MPa'] = round(sig, 2)
    # --- Sweep ----------------------------------------------------------------
    asm = make_assembly(p, load='printed', crank=False, guide=True, theta=0.0, table=False)
    rotor = [c for c in asm.components if is_rotating(c)]
    fixed = [c for c in asm.components if not is_rotating(c) and c.part_name != 'guide-slider']
    worst: dict[tuple[str, str], float] = {}
    for k in range(steps):
        theta = 360.0 * k / steps
        turn = Pos(0, ys, zs) * Rot(X=theta) * Pos(0, -ys, -zs)
        slider = G.guide_slider(p, float(G.pin_x(p, theta)))
        for c in rotor:
            shape = turn * c.shape if k else c.shape
            if bbox_gap(shape, slider) <= 12.0:
                key = ('guide-slider', c.part_name if c.part_name != 'bolt' else c.name)
                worst[key] = min(worst.get(key, 1e9), slider.distance_to(shape))
                if c.part_name == 'cam-sleeve':
                    v = overlap(slider, shape)
                    check(v < EPS_VOL, f'follower digs into the cam groove at {theta:.0f}° ({v:.3f} mm³)')
            if k == 0 or c.part_name in SWEPT or c.name in SWEPT:
                for f in fixed:
                    if f.part_name.startswith('guide') and bbox_gap(shape, f.shape) <= 12.0:
                        key = (c.part_name if c.part_name != 'bolt' else c.name, f.part_name)
                        worst[key] = min(worst.get(key, 1e9), shape.distance_to(f.shape))
        for f in fixed:
            if bbox_gap(slider, f.shape) <= 12.0:
                key = ('guide-slider', f.part_name if f.part_name != 'bolt' else f.name)
                worst[key] = min(worst.get(key, 1e9), slider.distance_to(f.shape))
    # Capture: anywhere in the stroke the lips stop the slider lifting before
    # the cone leaves the groove. Release: with the follower carried forward
    # to pin_release (cam sleeve slid forward on the spindle), it lifts off.
    rail = next(c.shape for c in fixed if c.part_name == 'guide-rail')
    brk = next(c.shape for c in fixed if c.part_name == 'guide-bracket')
    lift = {}
    for theta in (0.0, 90.0, 180.0):
        sl = G.guide_slider(p, float(G.pin_x(p, theta)))
        free = 0.0
        for dz in np.arange(0.1, 3.01, 0.1):
            if overlap(Pos(0, 0, dz) * sl, rail) > EPS_VOL:
                break
            free = dz
        lift[f'free_lift_at_{theta:.0f}deg_mm'] = round(float(free), 2)
        check(free < 1.5, f'slider not captured: lifts {free:.1f} mm at {theta:.0f}° (cone needs about 3 mm to escape)')
    x_rel = G.pin_release(p)
    sl = G.guide_slider(p, x_rel)
    full = min(min((Pos(0, 0, dz) * sl).distance_to(rail), (Pos(0, 0, dz) * sl).distance_to(brk))
               for dz in np.arange(0.5, 45.1, 2.5))
    lift['release_follower_x_mm'] = round(x_rel, 1)
    lift['release_lift_min_gap_mm'] = round(full, 3)
    check(full > 0.05, 'slider cannot be lifted off in the release zone')
    travel = x_rel - float(np.min(G.pin_x(p, np.linspace(0, 360, 721))))   # worst case: rear of stroke
    cam_front = G.x_cam(p) + travel + G.cam_length(p)
    lift['cam_sleeve_forward_travel_mm'] = round(travel, 1)
    lift['cam_sleeve_still_on_spindle_mm'] = round(p.x_spindle_front - cam_front, 1)
    check(cam_front <= p.x_spindle_front - 5, 'cam sleeve slides off the spindle before the slider is released')
    out['lift_off'] = lift
    need = {('guide-slider', 'cam-sleeve'): 0.2, ('guide-slider', 'guide-rail'): 0.2}
    rows = []
    for key, d in sorted(worst.items(), key=lambda kv: kv[1]):
        req = need.get(key, DEFAULT_RUNNING)
        ok = check(d >= req - 1e-6, f'guide sweep: {key[0]} within {d:.2f} mm of {key[1]} (needs {req})')
        rows.append({'a': key[0], 'b': key[1], 'min_mm': round(d, 3), 'required_mm': req, 'ok': ok})
    out['sweep'] = rows[:12]
    print(f"  guide: stroke {out['stroke_mm']} mm, eyelet {out['eyelet_range_mm']} over barrel {out['barrel_mm']}, "
          f"pressure angle {out['max_pressure_angle_deg']}°, cross-wind {out['cross_angle_deg_at_r22']}-"
          f"{out['cross_angle_deg_at_r37']}°; end band x{out['lay_end_band_vs_middle']}; "
          f"200 rpm reversal {out['at_200rpm']['inertia_force_N']} N; captured (lift ≤ "
          f"{max(v for k, v in out['lift_off'].items() if k.startswith('free'))} mm), release zone "
          f"lift-off gap {out['lift_off']['release_lift_min_gap_mm']} mm; tightest "
          + ', '.join(f"{r['a']}/{r['b']} {r['min_mm']}" for r in rows[:4]))
    return out


def mass_report(p: SpoolerParams) -> dict:
    from parts import QUANTITY
    fill = {'rear-plate': 0.45, 'front-plate': 0.45, 'spool-core': 0.4, 'spool-cap': 0.6, 'cone': 0.5,
            'cam-sleeve': 0.4, 'guide-bracket': 0.5}
    out, total = {}, 0.0
    for name, builder in PARTS.items():
        v = builder(p).volume / 1000
        g = v * PETG_DENSITY * fill.get(name, 0.75) * QUANTITY[name]
        out[name] = round(g, 1)
        total += g
    out['total_g'] = round(total)
    print(f'  mass: about {total:.0f} g of PETG for one stand, crank and one printed spool')
    return out


def print_report(p: SpoolerParams) -> dict:
    out = {}
    allowed = {'rear-plate': 4.0}     # the dial stop groove's 3.6 mm bridged ceiling
    for name in PARTS:
        stl = paths.build_dir(p) / f'{PREFIX}-{name}.stl'
        if not stl.exists():
            check(False, f'{stl.name} missing: run build.py first')
            continue
        r = analyse_print(stl).summary()
        out[name] = {k: r[k] for k in ('islands', 'max_bridge_span_mm', 'max_cantilever_mm')}
        check(r['islands'] == 0, f'{name}: {r["islands"]} islands need support')
        check(r['max_cantilever_mm'] <= allowed.get(name, 1.5), f'{name}: {r["max_cantilever_mm"]} mm overhang')
        check(r['max_bridge_span_mm'] <= 6.0, f'{name}: {r["max_bridge_span_mm"]} mm bridge')
    print(f'  print: {len(out)} parts, islands {sum(v["islands"] for v in out.values())}, worst overhang '
          f'{max(v["max_cantilever_mm"] for v in out.values())} mm, worst bridge '
          f'{max(v["max_bridge_span_mm"] for v in out.values())} mm')
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--quick', action='store_true', help='skip the rotation sweep and print checks')
    args = parser.parse_args()
    p = SpoolerParams.from_overrides(args.set)
    p.validate()
    report = {'parameters': p.changed()}
    print('Brake'); report['brake'] = brake_report(p)
    print('Strength'); report['strength'] = strength_report(p)
    print('Fasteners'); report['fasteners'] = fastener_report(p)
    print('Capacity'); report['capacity'] = capacity_report(p)
    print('Shop spools'); report['shop_spools'] = shop_spool_report(p)
    print('Threads'); report['threads'] = thread_report(p)
    report['thread_presence'] = thread_presence(p)
    print('Static fit'); report['static_fit'] = static_fit(p)
    print('Dial'); report['dial'] = dial_sweep(p)
    print('Drill'); report['drill'] = drill_envelope(p)
    print('Guide'); report['guide'] = guide_report(p, steps=12 if args.quick else 48)
    if not args.quick:
        print('Rotation'); report['running_clearance'] = running_clearance(p)
        print('Printability'); report['print'] = print_report(p)
    print('Mass'); report['mass'] = mass_report(p)
    report['failures'] = FAILURES
    out = paths.build_dir(p) / 'reports'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'validation.json').write_text(json.dumps(report, indent=2, default=float))
    print(f'\n{len(FAILURES)} failures; report -> {(out / "validation.json").relative_to(paths.ROOT)}')
    raise SystemExit(1 if FAILURES else 0)


if __name__ == '__main__':
    main()
