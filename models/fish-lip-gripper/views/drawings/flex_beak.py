"""Flexible beak: clamp force on the fish against how thick its jaw is.

The upper jaw's beak rests on its throat stop for any jaw up to the 13 mm loop.
A thicker jaw holds the beak open and the TPU strut takes the force: it rises
quickly to the strut's buckling load, then stays nearly flat until the beak
meets its hard limit. Force at mid-opening (35 mm from the pivot).
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import paths  # noqa: F401
from kinematics import stop_angle
from params import GripperParams
from parts.jaw import spring_torque

SURFACE, INK, INK2, GRID, BLUE = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df', '#2a78d6'
LEVER = 35.0


def render():
    import validate
    p = GripperParams()
    limit = validate.beak_limit_beta(p)
    hub_lock = np.degrees(p.slot_clearance / p.stroke_end)
    beta_lock = float(np.degrees(stop_angle(p))) - hub_lock
    beta = np.linspace(beta_lock, limit, 200)
    beak = hub_lock + beta                                   # beak angle, hub locked
    thick = 13 + LEVER * (np.sin(np.radians(beak)) - np.sin(stop_angle(p)))
    force = np.array([spring_torque(p, b) for b in beta]) / LEVER
    fig, ax = plt.subplots(figsize=(8.5, 4.6), facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.8)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    ax.plot(np.r_[8, 13, thick], np.r_[0, 0, force], color=BLUE, lw=2)
    ax.axvspan(13, thick[-1], color='#f0efec', zorder=0)
    ax.text(10.5, force.max() * 0.06, 'fits the loop:\nno clamp', ha='center', color=INK2, fontsize=9)
    ax.text((13 + thick[-1]) / 2, force.max() * 1.05, 'TPU strut holds the beak:\nclamp capped',
            ha='center', va='bottom', color=INK2, fontsize=9)
    ax.annotate(f'hard limit at {thick[-1]:.1f} mm: thicker jaws are\nnot capped (and will not lock)',
                xy=(thick[-1], force[-1]), xytext=(13.3, force.max() * 0.45), color=INK2, fontsize=9,
                arrowprops=dict(arrowstyle='-', color=INK2, lw=0.8))
    ax.set_xlim(8, thick[-1] + 0.8)
    ax.set_ylim(0, force.max() * 1.35)
    ax.set_xlabel("fish's jaw thickness at the middle of the opening (mm)", color=INK2)
    ax.set_ylabel('clamp force on the jaw (N)', color=INK2)
    ax.set_title(f'Clamp force with the slide locked (TPU 95A at {p.tpu_modulus:g} MPa assumed)',
                 loc='left', color=INK, fontsize=11)
    ax.tick_params(colors=INK2)
    fig.tight_layout()
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    print(out)


if __name__ == '__main__':
    render()
