"""Airflow estimate for the louvre against the paired exhaust fan.

The vent is the make-up air path for a ceiling exhaust fan in the cupboard.
This module estimates the louvre's throat (free) area from the parameters and
the pressure drop it adds at the fan's rated flows.

Method (an engineering estimate, not a measured test):
- Throat area: each slot's clear gap measured normal to the blades, times the
  bay width, summed over the slots that open fully into the bore.
- Pressure drop: dP = K * 0.5 * rho * v^2, with v the throat velocity. K covers
  entry contraction, the turn into and back out of the inclined slot, and exit
  expansion. A single-bank sight-proof louvre is typically K ~ 1.5-3 on throat
  velocity; the turn shrinks as the blade angle drops.

Fan operating point: the vent-only system curve dP = k Q^2 is intersected
with the digitised fan curve to give delivered flow. The fan's own grille,
duct and the cupboard's other leakage paths (e.g. door undercut) are not
included; the undercut only helps.

With several identical vents in parallel each carries an equal share, so the
pair's throat area adds and its pressure drop at the total flow is that of
one vent of the combined area.

Design targets at the design (low) speed: throat velocity <= ~2.5 m/s and
<= ~8 Pa added (common transfer-grille guidance for quiet systems is
1.5-2.5 m/s). The default pair runs ~2 m/s and loses ~3 % of the flow.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import radians, sin

RHO = 1.2                      # kg/m^3, air at ~20 C

# Fanco Quiet 150 (EMVUQT3), 2-speed axial ceiling exhaust: rated 220 / 315
# m^3/h. Pressure curves digitised from the Fanco datasheet (page 16):
# (flow m^3/h, static pressure Pa).
FAN_NAME = 'Fanco Quiet 150'
FAN_FLOWS_M3H = {'low': 220.0, 'high': 315.0}
DESIGN_SPEED = 'low'            # the fan is wired for low speed
FAN_CURVES = {
    'low': [(0, 48.5), (25, 44), (50, 39.5), (75, 37), (100, 35), (125, 32),
            (150, 27), (175, 21), (200, 13.5), (212, 9), (220, 3), (224, 0)],
    'high': [(0, 89.5), (25, 85), (50, 79.5), (75, 73.5), (100, 66), (125, 57.5),
             (150, 49.5), (175, 44.5), (200, 42), (225, 39.5), (250, 35),
             (275, 25), (300, 10.5), (317, 0)],
}

TARGET_VELOCITY = 2.5          # m/s through the throat at low speed
TARGET_PRESSURE = 8.0          # Pa added by the vent at low speed


def loss_coefficient(angle_deg: float) -> tuple[float, float, float]:
    """(low, nominal, high) K on throat velocity for a single-bank louvre.

    Entry (~0.5) + exit expansion (~1.0) + turning loss growing with the
    deflection angle (~1.0 at 45 degrees, scaled by sin^2).
    """
    turn = 2.0 * sin(radians(abs(angle_deg))) ** 2
    nominal = 1.5 + turn
    return 0.75 * nominal, nominal, 1.3 * nominal


@dataclass(frozen=True)
class FlowResult:
    vents: int
    throat_cm2: float
    bore_cm2: float
    cutout_cm2: float
    by_speed: dict

    @property
    def throat_fraction_of_cutout(self) -> float:
        return self.throat_cm2 / self.cutout_cm2


def fan_pressure(speed: str, q: float) -> float:
    pts = FAN_CURVES[speed]
    if q >= pts[-1][0]:
        return 0.0
    for (q0, p0), (q1, p1) in zip(pts, pts[1:]):
        if q0 <= q <= q1:
            return p0 + (p1 - p0) * (q - q0) / (q1 - q0)
    return pts[0][1]


def operating_point(speed: str, k_system: float) -> float:
    """Flow (m^3/h) where the fan curve meets dP = k_system * Q^2 (Q in m^3/h)."""
    lo, hi = 0.0, FAN_CURVES[speed][-1][0]
    for _ in range(60):
        mid = (lo + hi) / 2
        if fan_pressure(speed, mid) > k_system * mid * mid:
            lo = mid
        else:
            hi = mid
    return lo


def slot_count(p) -> int:
    """Slots that open fully between the bore walls."""
    _, bh = p.bore
    return int((bh - p.blade_horizontal_thickness) // p.louvre_pitch)


def throat_area_mm2(p) -> float:
    bw, _ = p.bore
    bays = bw - p.mullion_total_width
    return bays * slot_count(p) * p.blade_normal_gap


def estimate(p, vents: int | None = None) -> FlowResult:
    vents = int(p.vents_in_parallel if vents is None else vents)
    throat = throat_area_mm2(p) * vents
    k_lo, k_nom, k_hi = loss_coefficient(p.louvre_angle)
    by_speed = {}
    for speed, q in FAN_FLOWS_M3H.items():
        v = q / 3600 / (throat * 1e-6)
        head = 0.5 * RHO * v * v
        free_air = FAN_CURVES[speed][-1][0]
        # Vent-only system curve, scaled from the rated-flow pressure drop.
        delivered = {name: operating_point(speed, k * head / (q * q))
                     for name, k in (('nominal', k_nom), ('worst', k_hi))}
        by_speed[speed] = {'flow_m3h': q, 'throat_velocity_ms': round(v, 2),
                           'pressure_drop_pa': round(k_nom * head, 1),
                           'pressure_drop_range_pa': [round(k_lo * head, 1),
                                                      round(k_hi * head, 1)],
                           'delivered_m3h': round(delivered['nominal'], 1),
                           'delivered_worst_m3h': round(delivered['worst'], 1),
                           'loss_vs_free_air': round(1 - delivered['nominal'] / free_air, 3)}
    bw, bh = p.bore
    return FlowResult(vents, throat / 100, vents * bw * bh / 100,
                      vents * p.cutout_width * p.cutout_height / 100, by_speed)


def summary(p, vents: int | None = None) -> dict:
    r = estimate(p, vents)
    return {'fan': FAN_NAME, 'design_speed': DESIGN_SPEED, 'vents': r.vents, 'throat_area_cm2': round(r.throat_cm2, 1),
            'throat_fraction_of_cutout': round(r.throat_fraction_of_cutout, 3),
            'slots_per_vent': slot_count(p), 'loss_coefficient_K': [
                round(k, 2) for k in loss_coefficient(p.louvre_angle)],
            'targets': {'throat_velocity_ms': TARGET_VELOCITY,
                        'pressure_drop_pa': TARGET_PRESSURE},
            **r.by_speed}
