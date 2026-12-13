"""The band: clamp on the fish and trigger effort against how far the jaws
are open, with the band's strain."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import paths  # noqa: F401
from kinematics import clamp_force, hook_x, point_travel, strain, trigger_force
from params import GripperParams

SURFACE, INK, INK2, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df'
BLUE, ORANGE, GREEN = '#2a78d6', '#e07b28', '#2ca02c'


def render():
    p = GripperParams()
    deg = np.linspace(0, p.open_angle, 60)
    gap = np.array([p.tip_gap + point_travel(hook_x(p), d) for d in deg])
    mid = (p.throat_x + p.hook_back_x) / 2
    fig, ax = plt.subplots(figsize=(8.5, 4.6), facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.8)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.plot(gap, [clamp_force(p, d, mid) for d in deg], color=BLUE, lw=2, label='clamp at mid-loop')
    ax.plot(gap, [clamp_force(p, d, hook_x(p)) for d in deg], color=BLUE, lw=1.2, ls='--', label='clamp at the hook')
    ax.plot(gap, [trigger_force(p, d) for d in deg], color=ORANGE, lw=2, label='squeeze on the trigger')
    ax.set_xlabel('gap under the hook (mm): how far a jaw holds it open', color=INK2)
    ax.set_ylabel('force (N)', color=INK2)
    ax.set_ylim(0, None)
    ax2 = ax.twinx()
    ax2.plot(gap, [100 * strain(p, d) for d in deg], color=GREEN, lw=1.2, ls=':')
    ax2.set_ylabel('band strain (%)', color=GREEN)
    ax2.set_ylim(0, 40)
    for s in ('top',):
        ax2.spines[s].set_visible(False)
    ax.legend(loc='upper left', frameon=False, fontsize=9)
    ax.set_title(f'TPU band, {p.band_preload:.0%} preload (TPU 95A at {p.tpu_modulus:g} MPa assumed)',
                 loc='left', color=INK, fontsize=11)
    ax.tick_params(colors=INK2)
    fig.tight_layout()
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    print(out)


if __name__ == '__main__':
    render()
