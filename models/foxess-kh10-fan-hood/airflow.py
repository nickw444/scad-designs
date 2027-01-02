"""Steady heatsink model: buoyancy + fans through the main fin bank.

Compares a bare heatsink with the hooded fans, running and stopped, for a range
of leak areas between the mounts and the fins (about 3000 mm2 as designed). Channel friction and Nusselt number use standard
developing-laminar correlations between parallel plates. The heat load is fitted
so the bare heatsink matches an assumed rise, then held constant.
"""
from math import atan2, cos, exp, pi, tanh

from scipy.optimize import brentq

from params import *

AMBIENT = 30.0
G, CP, NU, K_AIR, PR = 9.81, 1006.0, 1.75e-5, 0.028, 0.71
S = (FIN_PITCH - FIN_T) / 1000               # mean channel width
DEPTH, L = 0.080, HEATSINK_H / 1000
A_FINS = FIN_COUNT * S * DEPTH
WET = FIN_COUNT * 2 * DEPTH * L
DH = 2 * S
A_FAN = 2 * pi * (FAN_BORE ** 2 - FAN_HUB ** 2) / 4e6
_SLOPE = atan2(LOUVRE_DROP, LOUVRE_D[1] - LOUVRE_D[0])
A_LOUVRE = (2 * END - len(RIB_X) * RIB_T) * (len(LOUVRE_Z) + 1) * (LOUVRE_PITCH * cos(_SLOPE) - LOUVRE_T) / 1e6
MOUNT_GAP = 3000e-6                        # estimated openings around the mounts, m2
CD = 0.6
CHIMNEY = 0.08                             # warm column inside the cowl, m


def rho(t):
    return 353.0 / (273.15 + t)


def sink(q, ts):
    """Air outlet temperature, heat (W) and friction loss (Pa) at flow q (m3/s)."""
    v = max(q, 1e-7) / A_FINS
    re = v * DH / NU
    xs = L / (DH * re * PR)
    nu = 7.54 + 0.03 / xs / (1 + 0.016 * (1 / xs) ** (2 / 3))
    h = nu * K_AIR / DH
    m = (2 * h / (180 * 0.0027)) ** 0.5
    eff = tanh(m * DEPTH) / (m * DEPTH)
    mdot = rho(AMBIENT) * q
    out = AMBIENT + (ts - AMBIENT) * (1 - exp(-h * eff * WET / max(mdot * CP, 1e-9)))
    lp = L / (DH * re)
    fre = 24 + (0.674 / (4 * lp)) / (1 + 0.000029 * lp ** -2)
    loss = 0.5 * 1.1 * v * v * (4 * fre / re * L / DH + 1.5)
    return out, mdot * CP * (out - AMBIENT), loss


def solve(ts, gap=None, fan=None, k_stop=6.0, k_louvre=2.8, louvre=None):
    """Return (heat W, fin flow m3/s, share of fan air bypassing the fins).

    gap: bypass area m2 (None = bare heatsink). fan: (Pa, m3/s) for the pair.
    """
    louvre = louvre or A_LOUVRE

    def above(q):                          # plenum pressure needed vs outside
        out, _, loss = sink(q, ts)
        column = (rho(AMBIENT) - rho((AMBIENT + out) / 2)) * G * L
        return column - loss, out          # + means the fins push air out

    def orifice(p, area, k):
        q = area * (2 * abs(p) / (1.1 * k)) ** 0.5
        return q if p >= 0 else -q

    def balance(q):
        p, out = above(q)
        if gap is None:
            return p
        q_gap = orifice(p, gap, 1 / CD ** 2) if gap else 0.0        # out positive
        top = q - q_gap
        lift = (rho(AMBIENT) - rho(out)) * G * CHIMNEY
        a = 0.5 * 1.1 * top * abs(top)
        if fan:
            head = fan[0] * (1 - top / fan[1])
            return p + head + lift - a * (k_louvre / louvre ** 2)
        return p + lift - a * (k_stop / A_FAN ** 2 + k_louvre / louvre ** 2)

    q = brentq(balance, 1e-6, 0.3)
    p, _ = above(q)
    q_gap = orifice(p, gap, 1 / CD ** 2) if gap else 0.0
    return sink(q, ts)[1], q, max(-q_gap, 0) / max(q - q_gap, 1e-9)


def solve_down(ts, gap, fan, k_louvre=2.8, louvre=None):
    """Fans reversed: air drawn in through the louvres and pushed down the fins."""
    louvre = louvre or A_LOUVRE

    def parts(q):
        out, heat, loss = sink(q, ts)
        p = loss + (rho(AMBIENT) - rho((AMBIENT + out) / 2)) * G * L     # buoyancy opposes
        return heat, p, q + gap * CD * (2 * p / 1.1) ** 0.5

    def balance(q):
        _, p, total = parts(q)
        return fan[0] * (1 - total / fan[1]) - p - 0.55 * k_louvre * (total / louvre) ** 2

    q = brentq(balance, 1e-6, 0.3)
    heat, _, total = parts(q)
    return heat, q, 1 - q / total


def rise(watts, down=False, **kw):
    run = solve_down if down else solve
    ts = brentq(lambda t: run(t, **kw)[0] - watts, AMBIENT + 0.5, AMBIENT + 400)
    _, q, bypass = run(ts, **kw)
    return ts - AMBIENT, q * 3600, bypass


FAN_PAIR = (20.0, 2 * 95 / 3600)           # generic 120 mm: 20 Pa, 95 m3/h each


def main():
    for bare in (45.0, 55.0):
        watts = solve(AMBIENT + bare)[0]
        print(f'\nHeat load {watts:.0f} W (bare heatsink {bare:.0f} C above {AMBIENT:.0f} C ambient)')
        print('  leak mm2 | rise blowing up | blowing down | stopped, for fan K = 3, 6, 12')
        for gap in (0, 1500, 3000, 6000):
            up = rise(watts, gap=gap / 1e6, fan=FAN_PAIR)[0]
            down = rise(watts, down=True, gap=gap / 1e6, fan=FAN_PAIR)[0]
            off = [rise(watts, gap=gap / 1e6, k_stop=k)[0] for k in (3, 6, 12)]
            print(f'  {gap:8d} | {up:13.1f} C | {down:10.1f} C | ' + '  '.join(f'{x:.1f} C' for x in off))


if __name__ == '__main__':
    main()
