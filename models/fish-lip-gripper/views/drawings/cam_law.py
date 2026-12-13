"""Cam law along the thumb stroke: jaw angle and pressure angle.

Two single-axis panels share the slider position. Shaded bands mark the
radial-yoke drive, the blend and the straight locking dwell.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import paths  # noqa: F401
from kinematics import dwell_start, hub_angle, stroke, transmission
from params import GripperParams

SURFACE, INK, INK2, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df'
BLUE, ORANGE = '#2a78d6', '#eb6834'
BAND = '#f0efec'


def render():
    p = GripperParams()
    t = transmission(p, 801)
    s0, s1 = stroke(p)
    held = np.degrees(hub_angle(t.s, p))
    plt.rcParams.update({'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK2,
                         'xtick.color': INK2, 'ytick.color': INK2})
    fig, axs = plt.subplots(2, 1, figsize=(9, 6.4), sharex=True, facecolor=SURFACE,
                            gridspec_kw={'height_ratios': [1.3, 1]})
    for ax in axs:
        ax.set_facecolor(SURFACE)
        ax.grid(color=GRID, lw=0.8)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        ax.axvspan(p.blend_start, dwell_start(p), color=BAND, zorder=0)
        ax.axvspan(dwell_start(p), s1, color='#e4e3df', zorder=0)
    a0, a1 = axs
    a0.plot(t.s, held, color=BLUE, lw=2)
    a0.set_ylabel('jaw hub angle (deg)')
    a0.set_title('Jaw angle (the beak follows until its stop at 2 deg)', loc='left', color=INK, fontsize=11)
    top = p.open_angle * 1.12
    for x, label in ((0.5 * (s0 + p.blend_start), 'radial yoke drive'),
                     (0.5 * (p.blend_start + dwell_start(p)), 'blend'),
                     (0.5 * (dwell_start(p) + s1), 'lock dwell')):
        a0.text(x, top, label, ha='center', va='top', color=INK2, fontsize=9)
    a0.set_ylim(-2, top + 1)
    a1.plot(t.s, t.pressure_deg, color=BLUE, lw=2)
    a1.set_ylabel('pressure angle (deg)')
    a1.set_title('Cam pressure angle (0 = all pin force turns the jaw; undefined in the dwell)',
                 loc='left', color=INK, fontsize=11)
    a1.set_ylim(0, 60)

    a1.set_xlabel('thumb slider: cam pin X (mm, + = forward)')
    a1.set_xlim(s0 - 0.5, s1 + 0.5)
    fig.tight_layout()
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    print(out)


if __name__ == '__main__':
    render()
