"""Small fish: the pull a chin of each size needs to get out of the locked jaws.

A rigid round chin is pulled straight out toward the tips, with no friction
(``pullout.py``). Chins too thin for the slot under the hook slip out; mid
sizes must wedge the TPU-sprung beak open; big ones meet the beak's hard limit
first and are held whatever the pull.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import paths  # noqa: F401
from params import GripperParams

SURFACE, INK, INK2, GRID, BLUE = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df', '#2a78d6'
DIAMETERS = np.arange(2.0, 12.5, 0.5)


def render():
    from pullout import pull_out_table
    from validate import RETAIN_PULL_N
    p = GripperParams()
    rows = pull_out_table(p, tuple(DIAMETERS))
    d = np.array([r.diameter_mm for r in rows])
    held = np.array([r.result in ('held', 'too big') for r in rows])
    pull = np.array([r.pull_to_escape_n or 0.0 for r in rows])
    top = max(pull.max(), RETAIN_PULL_N) * 1.45

    fig, ax = plt.subplots(figsize=(8.5, 4.6), facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.8)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    esc = ~held
    ax.plot(d[esc], pull[esc], color=BLUE, lw=2, marker='o', ms=4)
    if held.any():
        d_held = d[held].min()
        ax.axvspan(d_held - 0.25, d[-1] + 0.5, color='#f0efec', zorder=0)
        ax.text((d_held + d[-1]) / 2, top * 0.72,
                f'held whatever the pull:\nthe beak reaches its hard\nlimit before the slot opens\n'
                f'wide enough ({d_held:g} mm and up)', ha='center', va='center', color=INK2, fontsize=9)
    ax.axhline(RETAIN_PULL_N, color=INK2, lw=0.8, ls='--')
    ax.text(d[0], RETAIN_PULL_N + top * 0.02,
            f'{RETAIN_PULL_N:g} N design target (about 3x a 0.5 kg snapper)',
            color=INK2, fontsize=8.5, va='bottom')
    ax.set_xlim(d[0] - 0.3, d[-1] + 0.5)
    ax.set_ylim(0, top)
    ax.set_xlabel("chin (front of the fish's lower jaw) thickness (mm)", color=INK2)
    ax.set_ylabel('pull to escape the locked jaws (N)', color=INK2)
    ax.set_title(f'Holding small fish: {p.tip_gap:g} mm slot under the hook, butt pivot, '
                 f'TPU {p.tpu_modulus:g} MPa assumed, no friction',
                 loc='left', color=INK, fontsize=11)
    ax.tick_params(colors=INK2)
    fig.tight_layout()
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    print(out)


if __name__ == '__main__':
    render()
