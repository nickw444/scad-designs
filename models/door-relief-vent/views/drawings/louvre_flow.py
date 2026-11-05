"""Time-averaged air speed through the louvre: original vs current blades.

Reads the fields saved by ``aero.py --bore`` (build/reports/flow/*.npz);
run that first. Full bore-height 2D CFD, flow left (room) to right (cupboard).
"""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import paths  # noqa: E402
import aero  # noqa: E402
from params import VentParams  # noqa: E402

SURFACE, INK, INK2, MUTED, SOLID = '#fcfcfb', '#0b0b0b', '#52514e', '#898781', '#c3c2b7'
CASES = (('original (30 deg, p10, square)', 'Original · 30° square blades, 10 mm pitch'),
         ('current (25 deg, round)', 'Current · 25° round-edged blades, 7.7 mm pitch'))


def _study():
    path = paths.REPORTS / 'aero-bore-study.json'
    rows = json.loads(path.read_text()) if path.exists() else []
    return {r['name']: r for r in rows if 'system' in r}


def render():
    fields = [(tag, label, aero.FLOW_FIELDS / f'{aero.field_slug(tag)}.npz') for tag, label in CASES]
    fields = [f for f in fields if f[2].exists()]
    if not fields:
        print('no CFD fields; run aero.py --bore first')
        return None
    p = VentParams()
    v_bore = aero.bore_velocity(p)
    study = _study()
    loaded = []
    for tag, label, path in fields:
        d = np.load(path)
        speed = np.hypot(d['ux'], d['uy']) / float(d['u_lattice']) * v_bore
        loaded.append((tag, label, np.ma.masked_where(d['solid'], speed), float(d['dx'])))
    vmax = max(float(np.percentile(s.compressed(), 99.5)) for _, _, s, _ in loaded)
    fig, axes = plt.subplots(1, len(loaded), figsize=(5.2 * len(loaded) + 1.6, 8.2), dpi=150,
                             squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    image = None
    for ax, (tag, label, speed, dx) in zip(axes[0], loaded):
        ny, nz = speed.shape
        extent = (-1.0, nz * dx - 1.0, -ny * dx / 2, ny * dx / 2)
        ax.set_facecolor(SOLID)
        image = ax.imshow(speed, origin='lower', extent=extent, cmap='Blues', aspect='equal',
                          vmin=0, vmax=vmax)
        ax.set_xlim(-1, 45)
        row = study.get(tag)
        note = (f"\nlouvre K {row['system']['k_louvre_bore']:.2f} · pair "
                f"{row['system']['pressure_drop_pa']:.1f} Pa · {row['system']['delivered_m3h']:.0f} m³/h"
                if row else '')
        ax.set_title(label + note, color=INK, fontsize=10.5, loc='left')
        ax.set_xlabel('Depth from the louvre face (mm) · flow →', color=INK2)
        ax.tick_params(colors=MUTED, length=0)
        for side in ax.spines.values():
            side.set_visible(False)
    axes[0, 0].set_ylabel('Height across the bore (mm)', color=INK2)
    fig.subplots_adjust(left=0.07, right=0.9, top=0.84, bottom=0.08, wspace=0.12)
    bar = fig.colorbar(image, ax=axes[0].tolist(), fraction=0.03, pad=0.03)
    bar.set_label('Air speed (m/s)', color=INK2)
    bar.ax.tick_params(colors=MUTED, length=0)
    bar.outline.set_visible(False)
    fig.suptitle(f'Louvre air speed · {aero.airflow.DESIGN_SPEED} fan speed', x=0.07, y=0.975, ha='left', color=INK,
                 fontsize=14, fontweight='bold')
    fig.text(0.07, 0.935,
             f'2D LBM-LES, full bore height, time-averaged · bore {v_bore:.2f} m/s',
             color=INK2, fontsize=9)
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)
    print(out)
    return out


if __name__ == '__main__':
    render()
