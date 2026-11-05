"""Fan operating point: Fanco Quiet 150 on low speed against the vent pair.

Fan curve digitised from the Fanco datasheet; vent system curves are the
estimate from ``airflow.py`` (dP = K * 0.5 * rho * v^2 on throat velocity).
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from views.common import VentParams  # noqa: E402
import airflow  # noqa: E402
import aero  # noqa: E402

# Validated categorical slots 1-3 (dataviz reference palette, light mode).
FAN, PAIR, SINGLE = '#2a78d6', '#1baf7a', '#eb6834'
SURFACE, INK, INK2, MUTED = '#fcfcfb', '#0b0b0b', '#52514e', '#898781'
GRID, AXIS = '#e1e0d9', '#c3c2b7'


def system_k(p, vents):
    """Pressure coefficient dP / Q^2 (Pa per (m^3/h)^2) for ``vents`` in parallel.

    Uses the 2D CFD result for this blade when aero.py --bore has been run,
    otherwise the airflow.py estimate.
    """
    rated = airflow.FAN_FLOWS_M3H[airflow.DESIGN_SPEED]
    cfd = aero.cfd_result(p)
    if cfd:
        drop = cfd['pressure_drop_pa'] * (int(p.vents_in_parallel) / vents) ** 2
    else:
        drop = airflow.estimate(p, vents).by_speed[airflow.DESIGN_SPEED]['pressure_drop_pa']
    return drop / rated ** 2


def render(params=None):
    p = params or VentParams()
    speed = airflow.DESIGN_SPEED
    curve = np.array(airflow.FAN_CURVES[speed])
    q = np.linspace(0, curve[-1, 0], 400)
    fan = [airflow.fan_pressure(speed, x) for x in q]
    n = int(p.vents_in_parallel)
    size = f'{p.cutout_width:g} × {p.cutout_height:g}'
    series = [(f'{n} × {size} vents', system_k(p, n), PAIR)]
    if n > 1:
        series.append((f'1 × {size} vent alone', system_k(p, 1), SINGLE))

    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=160)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.plot(q, fan, color=FAN, lw=2, solid_capstyle='round', label=f'{airflow.FAN_NAME}, {speed} speed')
    free_air = curve[-1, 0]
    points = []
    for label, k, colour in series:
        qq = np.linspace(0, free_air + 10, 200)
        ax.plot(qq, k * qq ** 2, color=colour, lw=2, solid_capstyle='round', label=label)
        op = airflow.operating_point(speed, k)
        points.append((op, k * op ** 2, colour, label))
    for op, dp, colour, _ in points:
        ax.plot(op, dp, 'o', ms=9, mfc=colour, mec=SURFACE, mew=2, zorder=5)
    pair_q, pair_dp = points[0][:2]
    ax.annotate(f'{pair_q:.0f} m³/h at {pair_dp:.1f} Pa\n({1 - pair_q / free_air:.0%} below free air)',
                (pair_q, pair_dp), xytext=(pair_q - 105, pair_dp + 7), color=INK, fontsize=10.5,
                arrowprops=dict(arrowstyle='-', color=MUTED, lw=1))
    if len(points) > 1:
        one_q, one_dp = points[1][:2]
        ax.annotate(f'{one_q:.0f} m³/h at {one_dp:.1f} Pa\n(one vent only)', (one_q, one_dp),
                    xytext=(one_q - 110, one_dp + 8), color=INK2, fontsize=10.5,
                    arrowprops=dict(arrowstyle='-', color=MUTED, lw=1))
    ax.annotate(f'{free_air:.0f} m³/h\nfree air', (free_air, 0), xytext=(free_air + 4, 1.2),
                color=INK2, fontsize=9.5)
    ax.set_xlim(0, 255)
    ax.set_ylim(0, 52)
    ax.set_xlabel('Air flow (m³/h)', color=INK2)
    ax.set_ylabel('Static pressure (Pa)', color=INK2)
    ax.grid(True, color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=MUTED, length=0)
    legend = ax.legend(loc='upper right', frameon=False, labelcolor=INK)
    del legend
    fig.text(0.075, 0.95, f'{n} vents deliver {pair_q:.0f} m³/h on {speed} speed',
             color=INK, fontsize=16, fontweight='bold')
    source = '2D CFD (aero.py)' if aero.cfd_result(p) else 'estimated'
    fig.text(0.075, 0.905, f'Fan curve from the Fanco datasheet · {source} vent resistance · '
             f'{abs(p.louvre_angle):g}° {p.louvre_edge} blades, {p.louvre_pitch:g} mm pitch',
             color=INK2, fontsize=10.5)
    fig.subplots_adjust(left=0.075, right=0.97, top=0.86, bottom=0.1)
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)
    print(out)
    return out


if __name__ == '__main__':
    render()
