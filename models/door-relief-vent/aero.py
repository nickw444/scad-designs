"""Aerodynamic model of the vent: 2D CFD of the louvre plus duct losses.

1. Louvre bank. One periodic blade passage (YZ section, flow along +Z) is
   simulated with the lattice-Boltzmann solver in ``tools/lbm2d.py`` (LES,
   periodic, body-force driven) at the real Reynolds number (bore velocity x
   pitch). The blade cross-section is built from the same VentParams as the
   CAD. The result is K_louvre, the total-pressure loss of one row on the
   bore velocity, including wake mixing over six pitches.
2. Duct losses around it (bore-velocity based, standard correlations):
   - entry from the room through the flanged face opening: K = 0.5 (sharp),
   - sudden contraction into the trim lip aperture (Idelchik),
   - exit dump into the cupboard: the lip-aperture dynamic pressure.
3. The system curve dP = K_total * 0.5 rho v_bore^2 for the vents in
   parallel is intersected with the Fanco Quiet 150 curve (airflow.py).

The 2D model has no end walls or mullions; those are accounted for through
the bore and mullion areas. Treat absolute pressures as +-25 %; differences
between blade designs are more reliable than the absolute values.

Run: ``python aero.py --bore`` for the full bore-height design study (the
reference; writes build/reports/aero-bore-study.json and the current design's
flow field), ``--bore --only <name>`` for selected cases, and ``--grid`` for
the grid-convergence check. ``python aero.py`` alone runs the quick periodic
cascade for one design: it has no sleeve walls, so the deflected flow is
never turned back, and it under-predicts the loss of angled blades; use it
only for grid checks.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from math import cos, radians, sin, tan

import numpy as np

import paths
import airflow
from lbm2d import solve_periodic
from params import VentParams

RHO, NU_AIR = 1.2, 1.5e-5          # kg/m^3, m^2/s at ~20 C
K_ENTRY_SHARP = 0.5
# Cascade grid study K(40)/K(80 cells) = 0.676/0.510 for the 10 mm pitch;
# full-bore runs use 0.25 mm cells (40 per 10 mm) and are scaled by this to
# approximate the fine-grid value.
GRID_FACTOR_40 = 0.510 / 0.676
CELLS_PER_PITCH = 60              # grid study: 40/60/80 cells -> K 0.68/0.55/0.51
U_LATTICE = 0.04


@dataclass(frozen=True)
class Blade:
    """Blade section (YZ) in mm; ``edge`` is 'square' or 'round'."""
    pitch: float
    thickness: float
    angle: float
    depth: float
    edge: str = 'square'

    @classmethod
    def from_params(cls, p: VentParams, edge=None):
        return cls(p.louvre_pitch, p.louvre_blade_thickness, abs(p.louvre_angle),
                   p.blade_depth, edge or p.louvre_edge)

    @property
    def rise(self) -> float:
        return self.depth * tan(radians(self.angle))

    @property
    def horizontal_thickness(self) -> float:
        return self.thickness / cos(radians(self.angle))

    @property
    def normal_gap(self) -> float:
        return self.pitch * cos(radians(self.angle)) - self.thickness

    @property
    def sight_overlap(self) -> float:
        if self.edge == 'round':
            ends = self.thickness * (1 - sin(radians(self.angle)))
        else:
            ends = self.horizontal_thickness
        return self.rise + ends - self.pitch

    def inside(self, y: np.ndarray, z: np.ndarray) -> np.ndarray:
        """Point-in-blade test; the blade starts at z = 0, y = 0 (left edge)."""
        s = tan(radians(self.angle))
        th = self.horizontal_thickness
        left = y - z * s                      # 0 .. th inside, along the slab
        slab = (left >= 0) & (left <= th)
        if self.edge == 'square':
            return slab & (z >= 0) & (z <= self.depth)
        # Round: slab between the end-cap centres, plus a semicircle at each end.
        t = self.thickness
        c, sn = cos(radians(self.angle)), sin(radians(self.angle))
        # Axis along the blade (unit vector in (y, z)) and its normal.
        ay, az = sn, c
        mid_y0, mid_z0 = th / 2, 0.0          # start-centre on z = 0 line
        u = (y - mid_y0) * ay + (z - mid_z0) * az
        n = (y - mid_y0) * az - (z - mid_z0) * ay
        length = self.depth / c
        core = (np.abs(n) <= t / 2) & (u >= t / 2) & (u <= length - t / 2)
        cap0 = (u - t / 2) ** 2 + n ** 2 <= (t / 2) ** 2
        cap1 = (u - (length - t / 2)) ** 2 + n ** 2 <= (t / 2) ** 2
        return core | cap0 | cap1


def louvre_k(blade: Blade, v_bore: float, *, cells=CELLS_PER_PITCH,
             mixing_pitches=6.0, verbose=False) -> dict:
    """CFD loss coefficient of one louvre row, on bore (superficial) velocity.

    The domain is one pitch wide and the blade depth plus ``mixing_pitches``
    long, periodic both ways and driven by a body force (no reflecting
    inlet/outlet). The loss includes wake mixing over that length.
    """
    dx = blade.pitch / cells
    length = blade.depth + mixing_pitches * blade.pitch
    nz = int(length / dx)
    ny = cells
    zz = (np.arange(nz) + 0.5) * dx - 1.0
    yy = (np.arange(ny) + 0.5) * dx
    Z, Y = np.meshgrid(zz, yy)
    solid = np.zeros((ny, nz), dtype=bool)
    for k in (-2, -1, 0, 1, 2):               # periodic tiling across the pitch
        solid |= blade.inside(Y - k * blade.pitch, Z)
    re = v_bore * blade.pitch * 1e-3 / NU_AIR
    nu = U_LATTICE * cells / re
    flow_through = int(nz / U_LATTICE)
    result = solve_periodic(solid, u_target=U_LATTICE, nu=nu, length_scale=cells,
                            settle_steps=4 * flow_through, average_steps=3 * flow_through,
                            max_steps=8 * flow_through)
    # Mean flow angle leaving the blades (one pitch past the trailing edge).
    # The periodic cascade lets this transverse flow persist; in the vent the
    # sleeve walls stop it, so its dynamic pressure is counted as lost.
    plane = min(nz - 1, int((blade.depth + 1.0 + blade.pitch) / dx))
    fl = ~solid[:, plane]
    ux_m = float(result.ux[fl, plane].mean())
    uy_m = float(result.uy[fl, plane].mean())
    swirl = (uy_m * fl.mean() / U_LATTICE) ** 2
    if verbose:
        print(f'    {blade}: K={result.k_loss:.3f} +swirl {swirl:.3f} Re={result.reynolds:.0f} '
              f'steps={result.steps}', flush=True)
    from math import atan2, degrees
    return {'k_louvre_bore': result.k_loss + swirl, 'k_cascade': result.k_loss,
            'k_exit_swirl': swirl, 'exit_angle_deg': degrees(atan2(uy_m, ux_m)),
            'reynolds': result.reynolds,
            'steps': result.steps, 'cells_per_pitch': cells,
            'solid_fraction': float(solid.any(axis=0).mean())}


def bore_k(p: VentParams, *, dx=0.25, mixing_pitches=6.0, edge='square',
           verbose=False) -> dict:
    """Full bore-height section (all blades between the sleeve walls).

    Same periodic body-force set-up as ``louvre_k``, but one bore tall with
    solid top and bottom walls, so the walls turn the deflected flow back to
    axial as they do in the vent. Blade positions match parts/louvre.py.
    Returns the loss on the mean bore velocity.
    """
    blade = Blade.from_params(p, edge)
    _, bh = p.bore
    cells = blade.pitch / dx                     # same cell size for every design
    length = blade.depth + mixing_pitches * 10.0  # same mixing length too
    nz = int(length / dx)
    ny = int(round(bh / dx)) + 2                  # one wall row each side
    zz = (np.arange(nz) + 0.5) * dx - 1.0
    yy = (np.arange(ny) - 0.5) * dx - bh / 2      # row 0 / ny-1 are the walls
    Z, Y = np.meshgrid(zz, yy)
    solid = np.zeros((ny, nz), dtype=bool)
    sign = 1 if p.louvre_angle > 0 else -1
    y0 = -bh / 2 - blade.rise - blade.horizontal_thickness   # as parts/louvre.blades
    while y0 < bh / 2:
        solid |= blade.inside(sign * Y - y0, Z)
        y0 += blade.pitch
    solid[0] = solid[-1] = True
    re = bore_velocity(p) * blade.pitch * 1e-3 / NU_AIR
    nu = U_LATTICE * cells / re
    fluid_rows = ny - 2
    flow_through = int(nz / U_LATTICE)
    result = solve_periodic(solid, u_target=U_LATTICE * fluid_rows / ny, nu=nu,
                            length_scale=cells, settle_steps=4 * flow_through,
                            average_steps=3 * flow_through, max_steps=8 * flow_through)
    # Re-base K on the mean velocity over the bore rows only.
    k = result.k_loss * (fluid_rows / ny) ** 2
    if verbose:
        print(f'    bore section {blade}: K={k:.3f} steps={result.steps}', flush=True)
    return {'k_louvre_bore': k, 'reynolds': result.reynolds, 'cells_per_pitch': cells,
            'steps': result.steps, 'ux': result.ux, 'uy': result.uy, 'solid': solid, 'dx': dx}


def duct_losses(p: VentParams, *, entry_k=K_ENTRY_SHARP) -> dict:
    """Bore-velocity loss coefficients outside the louvre bank."""
    bw, bh = p.bore
    lw, lh = p.lip_inner
    ratio = (lw * lh) / (bw * bh)              # lip aperture / bore
    contraction = 0.5 * (1 - ratio) ** 0.75 / ratio ** 2
    exit_dump = 1 / ratio ** 2
    return {'entry': entry_k, 'lip_contraction': contraction, 'exit': exit_dump,
            'lip_area_ratio': ratio}


def system(p: VentParams, k_louvre: float, *, entry_k=K_ENTRY_SHARP) -> dict:
    """Pressure drop and delivered flow for the vents in parallel."""
    vents = int(p.vents_in_parallel)
    bw, bh = p.bore
    open_area = (bw - p.mullion_total_width) * bh * 1e-6   # m^2, per vent
    bore_area = bw * bh * 1e-6
    duct = duct_losses(p, entry_k=entry_k)
    # The louvre K applies to the open (non-mullion) part of the bore.
    k_l = k_louvre * (bore_area / open_area) ** 2
    k_total = duct['entry'] + duct['lip_contraction'] + duct['exit'] + k_l
    speed = airflow.DESIGN_SPEED
    rated = airflow.FAN_FLOWS_M3H[speed]
    v = rated / 3600 / vents / bore_area
    dp = k_total * 0.5 * RHO * v * v
    delivered = airflow.operating_point(speed, dp / rated ** 2)
    free_air = airflow.FAN_CURVES[speed][-1][0]
    return {'k_total_bore': round(k_total, 3), 'k_louvre_bore': round(k_l, 3),
            'k_entry': duct['entry'], 'k_lip_contraction': round(duct['lip_contraction'], 3),
            'k_exit': round(duct['exit'], 3), 'v_bore_ms': round(v, 3),
            'pressure_drop_pa': round(dp, 2),
            'louvre_share_pa': round(k_l * 0.5 * RHO * v * v, 2),
            'delivered_m3h': round(delivered, 1),
            'loss_vs_free_air': round(1 - delivered / free_air, 4)}


def bore_velocity(p: VentParams) -> float:
    bw, bh = p.bore
    return airflow.FAN_FLOWS_M3H[airflow.DESIGN_SPEED] / 3600 / int(p.vents_in_parallel) / (
        bw * bh * 1e-6)


def evaluate(p: VentParams, *, edge='square', entry_k=K_ENTRY_SHARP, verbose=False) -> dict:
    blade = Blade.from_params(p, edge)
    cfd = louvre_k(blade, bore_velocity(p), verbose=verbose)
    return {'blade': {'pitch_mm': blade.pitch, 'thickness_mm': blade.thickness,
                      'angle_deg': blade.angle, 'depth_mm': round(blade.depth, 2),
                      'edge': edge, 'normal_gap_mm': round(blade.normal_gap, 2),
                      'sight_overlap_mm': round(blade.sight_overlap, 2)},
            'cfd': cfd, 'system': system(p, cfd['k_louvre_bore'], entry_k=entry_k)}


def max_pitch(p: VentParams, angle: float, overlap: float | None = None,
              edge: str | None = None) -> float:
    """Largest pitch that keeps the sight overlap within the allowed blade depth.

    The depth limit comes from the door range: on the thinnest door the trim
    lip must clear the blades (params.__post_init__).
    """
    overlap = p.louvre_sight_overlap if overlap is None else overlap
    lip_tip = p.door_thickness_min - p.lip_height
    depth = lip_tip - 1.0 - p.blade_start_z - 0.05
    t = p.louvre_blade_thickness
    ends = (t * (1 - sin(radians(angle))) if (edge or p.louvre_edge) == 'round'
            else t / cos(radians(angle)))
    return int((depth * tan(radians(angle)) + ends - overlap) * 10) / 10


BORE_CASES = [
    {'name': 'original (30 deg, p10, square)',
     'set': {'louvre_angle': 30.0, 'louvre_pitch': 10.0, 'louvre_edge': 'square'}},
    {'name': '25 deg, max pitch', 'angle': 25},
    {'name': 'current (25 deg, round)', 'set': {}},
    {'name': '35 deg, max pitch', 'angle': 35},
    {'name': '40 deg, max pitch', 'angle': 40},
    {'name': '45 deg, max pitch', 'angle': 45},
    {'name': '30 deg, round edges', 'angle': 30, 'edge': 'round'},
    {'name': '20 deg, max pitch', 'angle': 20},
    {'name': '25 deg, round edges', 'angle': 25, 'edge': 'round'},
    {'name': '20 deg, round edges', 'angle': 20, 'edge': 'round'},
]


FLOW_FIELDS = paths.REPORTS / 'flow'


def field_slug(name: str) -> str:
    return ''.join(c if c.isalnum() else '-' for c in name.lower()).strip('-').replace('--', '-')


def save_field(name: str, r: dict):
    """Keep the time-averaged field of every study case for the flow views."""
    FLOW_FIELDS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(FLOW_FIELDS / f'{field_slug(name)}.npz', ux=r['ux'], uy=r['uy'],
                        solid=r['solid'], dx=r['dx'], u_lattice=U_LATTICE)


def _bore_case(case):
    base = VentParams()
    overrides = dict(case.get('set', {}))
    edge = case.get('edge', overrides.get('louvre_edge', base.louvre_edge if 'angle' not in case
                                         else 'square'))
    overrides['louvre_edge'] = edge
    angle = case.get('angle', abs(base.louvre_angle))
    if 'angle' in case:
        overrides.update(louvre_angle=float(angle), louvre_pitch=max_pitch(base, angle, edge=edge))
    p = VentParams(**overrides)
    blade = Blade.from_params(p, edge)
    try:
        r = bore_k(p, edge=edge)
    except FloatingPointError as error:
        return {'name': case['name'], 'pitch_mm': p.louvre_pitch, 'error': str(error)}
    save_field(case['name'], r)
    return {'name': case['name'], 'pitch_mm': p.louvre_pitch, 'angle_deg': p.louvre_angle,
            'edge': edge, 'normal_gap_mm': round(blade.normal_gap, 2),
            'k_louvre_bore_40cells': round(r['k_louvre_bore'], 3),
            'system': system(p, r['k_louvre_bore'] * GRID_FACTOR_40)}


def _grid_case(cells):
    p = VentParams()
    return cells, louvre_k(Blade.from_params(p), bore_velocity(p), cells=cells)


def run_parallel(func, items, workers=None):
    from concurrent.futures import ProcessPoolExecutor
    import os
    with ProcessPoolExecutor(workers or max(1, (os.cpu_count() or 2) - 2)) as pool:
        return list(pool.map(func, items))


def cfd_result(p: VentParams) -> dict | None:
    """System figures from the cached bore study for this blade, if it was run."""
    study = paths.REPORTS / 'aero-bore-study.json'
    if not study.exists():
        return None
    for row in json.loads(study.read_text()):
        if ('error' not in row and abs(row['pitch_mm'] - p.louvre_pitch) < 1e-6 and
                abs(abs(row['angle_deg']) - abs(p.louvre_angle)) < 1e-6 and
                row['edge'] == p.louvre_edge):
            k = row['k_louvre_bore_40cells'] * GRID_FACTOR_40
            return {'case': row['name'], **system(p, k)}
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--edge', default='square', choices=('square', 'round'))
    parser.add_argument('--grid', action='store_true', help='grid-convergence check')
    parser.add_argument('--only', nargs='*', help='bore study: run cases whose name contains any of these')
    parser.add_argument('--bore', action='store_true',
                        help='full bore-height study (walls included; the reference)')
    args = parser.parse_args()
    if args.grid:
        for cells, r in run_parallel(_grid_case, (40, 60, 80)):
            print(f"{cells} cells/pitch: K_louvre = {r['k_louvre_bore']:.3f} (Re {r['reynolds']:.0f})")
        return
    if args.bore:
        cases = [c for c in BORE_CASES
                 if not args.only or any(o in c['name'] for o in args.only)]
        results = run_parallel(_bore_case, cases)
        out = paths.REPORTS / 'aero-bore-study.json'
        out.parent.mkdir(parents=True, exist_ok=True)
        merged = {r['name']: r for r in (json.loads(out.read_text()) if out.exists() else [])}
        merged.update({r['name']: r for r in results})
        out.write_text(json.dumps(list(merged.values()), indent=2) + '\n')
        for r in results:
            if 'error' in r:
                print(f"{r['name']:24s} FAILED: {r['error']}")
                continue
            sy = r['system']
            print(f"{r['name']:24s} p{r['pitch_mm']:5.1f} gap {r['normal_gap_mm']:5.2f}  "
                  f"K40 {r['k_louvre_bore_40cells']:5.2f}  K_louvre {sy['k_louvre_bore']:5.2f}  "
                  f"K_total {sy['k_total_bore']:5.2f}  dP {sy['pressure_drop_pa']:5.2f} Pa  "
                  f"-> {sy['delivered_m3h']:5.1f} m3/h")
        print(out)
        return
    p = VentParams.from_overrides(args.set)
    print(json.dumps(evaluate(p, edge=args.edge, verbose=True), indent=2))


if __name__ == '__main__':
    main()
