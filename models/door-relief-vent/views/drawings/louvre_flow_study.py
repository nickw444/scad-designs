"""Gallery of the CFD blade study: time-averaged air speed for every design.

Panels run from the highest-loss design to the lowest on one colour scale,
so faster jets and larger dead zones read directly. Needs aero.py --bore.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import aero  # noqa: E402
from params import VentParams  # noqa: E402
from views.drawings.flow_common import (INK, INK2, MUTED, SURFACE, label, load,  # noqa: E402
                                        study_rows, style)

DUPLICATES = {'25 deg, round edges'}      # same blade as the current default


def render():
    rows = study_rows()
    cases = []
    for name, row in rows.items():
        if name in DUPLICATES:
            continue
        field = load(name)
        if field is not None:
            cases.append((row['system']['delivered_m3h'], name, row, field))
    if not cases:
        print('no CFD fields; run aero.py --bore first')
        return None
    cases.sort(key=lambda c: c[0])
    vmax = max(float(np.percentile(f[0].compressed(), 99.5)) for *_, f in cases)
    n = len(cases)
    fig, axes = plt.subplots(1, n, figsize=(2.35 * n + 1.4, 7.4), dpi=150, sharey=True,
                             squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    image = None
    for ax, (delivered, name, row, (speed, _, _, _, dx)) in zip(axes[0], cases):
        style(ax)
        ny, nz = speed.shape
        image = ax.imshow(speed, origin='lower', cmap='Blues', vmin=0, vmax=vmax,
                          extent=(-1.0, nz * dx - 1.0, -ny * dx / 2, ny * dx / 2), aspect='equal')
        ax.set_xlim(-1, 40)
        sy = row['system']
        current = name.startswith('current')
        title = ('Current\n' if current else name.split(' (')[0].capitalize() + '\n'
                 if name.startswith('original') else '\n') + label(row)
        ax.set_title(title, color=INK, fontsize=9, loc='left',
                     fontweight='bold' if current else 'normal')
        ax.text(0, -0.075, f"{delivered:.1f} m³/h\n{sy['pressure_drop_pa']:.1f} Pa · K {sy['k_louvre_bore']:.2f}",
                transform=ax.transAxes, color=INK if current else INK2, fontsize=8.5, va='top',
                fontweight='bold' if current else 'normal')
        ax.set_xticks([0, 20, 40])
    axes[0, 0].set_ylabel('Height across the bore (mm)', color=INK2)
    fig.subplots_adjust(left=0.06, right=0.92, top=0.82, bottom=0.14, wspace=0.08)
    bar = fig.colorbar(image, ax=axes[0].tolist(), fraction=0.02, pad=0.015)
    bar.set_label('Air speed (m/s)', color=INK2)
    bar.ax.tick_params(colors=MUTED, length=0)
    bar.outline.set_visible(False)
    v_bore = aero.bore_velocity(VentParams())
    fig.suptitle('Blade study · time-averaged air speed, lowest to highest delivered airflow',
                 x=0.06, y=0.97, ha='left', color=INK, fontsize=13, fontweight='bold')
    fig.text(0.06, 0.925, f'2D LBM-LES across the full bore, flow left to right at {v_bore:.2f} m/s '
             f'bore velocity (pair of vents, low fan speed). Delivered airflow and vent pressure drop '
             f'below each panel; free air is 224 m³/h. Depth from the louvre face in mm.',
             color=INK2, fontsize=8.5)
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)
    print(out)
    return out


if __name__ == '__main__':
    render()
