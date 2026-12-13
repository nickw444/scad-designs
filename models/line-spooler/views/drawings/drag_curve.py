"""Line tension against brake dial angle, from brake.py."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: F401
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from brake import MU, brake_curve, drag_torque
from params import SpoolerParams

SURFACE, INK, INK2, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df'
SERIES = ('#2a78d6', '#eb6834')     # categorical slots 1-2 (validated)


def render():
    p = SpoolerParams()
    s = brake_curve(p)
    radii = (('Full printed spool', p.spool_line_od / 2), ('Nearly empty', p.spool_core_d / 2))
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=160)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    for lo, hi, label in ((1.5, 3.0, 'Shimano: mono / fluoro 1.5-3 N'), (3.9, 5.9, 'Shimano: braid 3.9-5.9 N')):
        ax.axhspan(lo, hi, color='#d9d8d3', alpha=0.45, lw=0)
        ax.text(p.cam_sweep + 6, (lo + hi) / 2, label.replace(': ', ':\n'), va='center', fontsize=8.5, color=INK2)
    for (label, r), colour in zip(radii, SERIES):
        lo = drag_torque(p, s.shoe_force, MU[0]) / r
        mid = drag_torque(p, s.shoe_force, MU[1]) / r
        hi = drag_torque(p, s.shoe_force, MU[2]) / r
        ax.fill_between(s.dial, lo, hi, color=colour, alpha=0.13, lw=0)
        ax.plot(s.dial, mid, color=colour, lw=2, label=f'{label} (line at r = {r:.0f} mm)')
        ax.text(s.dial[-1] + 4, mid[-1], f'{label}\n{mid[-1]:.1f} N', va='center', fontsize=9, color=INK)
    ax.axvline(s.contact_dial, color=INK2, lw=1, ls=(0, (3, 3)))
    ax.text(s.contact_dial - 3, 17.5, f'shoe meets drum ({s.contact_dial:.0f}°)\nleft of this: free spin\n(drill, crank)',
            fontsize=9, color=INK2, ha='right')
    ax.set_xlim(0, p.cam_sweep + 78)
    ax.set_ylim(0, None)
    ax.set_xticks(np.arange(0, p.cam_sweep + 1, 60))
    ax.set_xlabel('Brake dial angle (°)', color=INK2)
    ax.set_ylabel('Line tension (N)', color=INK2)
    ax.set_title('Drag from the dial: line tension at nominal μ = 0.3 (band: μ 0.2-0.4)', color=INK, loc='left',
                 fontsize=12)
    ax.grid(axis='y', color=GRID, lw=0.8)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2)
    ax.legend(loc='upper left', bbox_to_anchor=(0.27, 1.0), frameon=False, fontsize=9, labelcolor=INK)
    out = Path(__file__).with_suffix('.png')
    fig.tight_layout()
    fig.savefig(out, facecolor=SURFACE)
    print(out)


if __name__ == '__main__':
    render()
