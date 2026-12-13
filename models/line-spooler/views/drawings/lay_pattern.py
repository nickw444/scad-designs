"""Eyelet travel per spindle turn, and the resulting line density across the barrel."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: F401
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from params import SpoolerParams
from parts.guide import eyelet_offset, pin_x

SURFACE, INK, INK2, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df'
BLUE, ORANGE = '#2a78d6', '#eb6834'


def render():
    p = SpoolerParams()
    th = np.linspace(0, 360, 3601)
    eye = pin_x(p, th) + eyelet_offset(p)
    b0 = p.x_backstop + p.spool_flange_t
    pos = eye - b0                                     # mm from the rear flange's inner face
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4), dpi=160, gridspec_kw={'width_ratios': [1.3, 1]})
    fig.patch.set_facecolor(SURFACE)
    for ax in (ax1, ax2):
        ax.set_facecolor(SURFACE)
        ax.grid(color=GRID, lw=0.8)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        for side in ('left', 'bottom'):
            ax.spines[side].set_color(GRID)
        ax.tick_params(colors=INK2)
    for y in (0, p.spool_width):
        ax1.axhline(y, color=INK2, lw=1.2)
    ax1.text(362, p.spool_width - 1.2, 'cap flange', color=INK2, fontsize=8.5, va='top', ha='right')
    ax1.text(362, 0.6, 'core flange', color=INK2, fontsize=8.5, va='bottom', ha='right')
    ax1.plot(th, pos, color=BLUE, lw=2)
    ax1.set_xlim(0, 360)
    ax1.set_ylim(-1, p.spool_width + 1)
    ax1.set_xticks(range(0, 361, 90))
    ax1.set_xlabel('Spindle angle (°)', color=INK2)
    ax1.set_ylabel('Eyelet position across the barrel (mm)', color=INK2)
    ax1.set_title('One sweep out and back per turn', color=INK, loc='left', fontsize=11)
    bins = np.arange(0, p.spool_width + 0.25, 0.25)
    hist, edges = np.histogram(pos, bins=bins)
    mid = hist[(edges[:-1] > pos.min() + 2) & (edges[1:] < pos.max() - 2)].mean()
    ax2.bar(edges[:-1], hist / mid, width=0.25, align='edge', color=ORANGE, edgecolor=SURFACE, lw=0.5)
    ax2.axhline(1.0, color=INK2, lw=1, ls=(0, (3, 3)))
    ax2.set_xlim(0, p.spool_width)
    ax2.set_xlabel('Across the barrel (mm)', color=INK2)
    ax2.set_ylabel('Line laid, relative to the middle', color=INK2)
    ax2.set_title('Even across the middle, a narrow band at each end', color=INK, loc='left', fontsize=11)
    ax2.text(p.spool_width / 2, 1.08, 'each reversal band is about half a millimetre (one line width) wide', ha='center', color=INK2, fontsize=8.5)
    fig.tight_layout()
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, facecolor=SURFACE)
    print(out)


if __name__ == '__main__':
    render()
