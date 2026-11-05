"""Close-up streamlines through three slots: original vs current blades.

Shows where the flow separates off the blade ends and how much of each slot
the jet actually uses. Needs aero.py --bore.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from views.drawings.flow_common import (INK, INK2, MUTED, SURFACE, label, load,  # noqa: E402
                                        study_rows, style)

CASES = ('original (30 deg, p10, square)', 'current (25 deg, round)')
WINDOW = (-1.0, 32.0, -14.0, 14.0)      # z0, z1, y0, y1 (mm): three slots mid-bore


def render():
    rows = study_rows()
    loaded = [(name, rows[name], load(name)) for name in CASES if name in rows and load(name)]
    if not loaded:
        print('no CFD fields; run aero.py --bore first')
        return None
    vmax = max(float(np.percentile(f[0].compressed(), 99.5)) for *_, f in loaded)
    fig, axes = plt.subplots(1, len(loaded), figsize=(6.2 * len(loaded) + 1.0, 6.4), dpi=160,
                             squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    image = None
    for ax, (name, row, (speed, ux, uy, solid, dx)) in zip(axes[0], loaded):
        style(ax)
        ny, nz = speed.shape
        z = (np.arange(nz) + 0.5) * dx - 1.0
        y = (np.arange(ny) - 0.5) * dx - ny * dx / 2 + dx
        image = ax.imshow(speed, origin='lower', cmap='Blues', vmin=0, vmax=vmax,
                          extent=(z[0] - dx / 2, z[-1] + dx / 2, y[0] - dx / 2, y[-1] + dx / 2),
                          aspect='equal')
        u = np.where(solid, 0.0, ux)
        v = np.where(solid, 0.0, uy)
        ax.streamplot(z, y, u, v, density=2.2, color=INK, linewidth=0.55, arrowsize=0.6,
                      broken_streamlines=True)
        ax.set_xlim(WINDOW[0], WINDOW[1])
        ax.set_ylim(WINDOW[2], WINDOW[3])
        sy = row['system']
        head = 'Current' if name.startswith('current') else 'Original'
        ax.set_title(f"{head} · {label(row)}\n{sy['delivered_m3h']:.1f} m³/h · vent "
                     f"{sy['pressure_drop_pa']:.1f} Pa · louvre K {sy['k_louvre_bore']:.2f}",
                     color=INK, fontsize=10, loc='left')
        ax.set_xlabel('Depth from the louvre face (mm) · flow →', color=INK2)
    axes[0, 0].set_ylabel('Height (mm)', color=INK2)
    fig.subplots_adjust(left=0.07, right=0.9, top=0.8, bottom=0.11, wspace=0.12)
    bar = fig.colorbar(image, ax=axes[0].tolist(), fraction=0.025, pad=0.02)
    bar.set_label('Air speed (m/s)', color=INK2)
    bar.ax.tick_params(colors=MUTED, length=0)
    bar.outline.set_visible(False)
    fig.suptitle('Streamlines through three slots at mid-height', x=0.07, y=0.97, ha='left',
                 color=INK, fontsize=13, fontweight='bold')
    fig.text(0.07, 0.915, 'Time-averaged 2D LBM-LES. Pale regions behind the blade ends are '
             'separated, recirculating air; the narrower the jet, the higher the loss.',
             color=INK2, fontsize=9)
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)
    print(out)
    return out


if __name__ == '__main__':
    render()
