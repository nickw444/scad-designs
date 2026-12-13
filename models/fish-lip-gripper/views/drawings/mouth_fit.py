"""What goes into the fish's mouth: the upper jaw's blade and hook, before and
after slimming, in side view and in section across the hook.

The lower jaw stays outside, under the chin. Only the upper jaw's front,
ahead of the ramp, has to fit inside the mouth and between the two halves of
the fish's lower jaw.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from build123d import Rot

import paths  # noqa: F401
from params import GripperParams
from parts.frame import lower_jaw_zone, outline
from parts.jaw import beak_outer
from plot2d import draw
from shapes import polygon

SURFACE, INK, INK2, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df'
BLUE, ORANGE, OLD = '#4f9fb8', '#f0a03c', '#9a9893'


def beak_world(p):
    return Rot(Z=p.beak_stop_angle) * beak_outer(p)


def y_extent(face, x):
    strip = face & polygon([(x - 0.05, -100), (x + 0.05, -100), (x + 0.05, 100), (x - 0.05, 100)])
    bb = strip.bounding_box()
    return bb.min.Y, bb.max.Y


def rounded(ax, y0, y1, z0, z1, *, fc, ec, ls='-', lw=1.0, r=1.2, zorder=2, alpha=1.0):
    ax.add_patch(FancyBboxPatch((y0 + r, z0 + r), (y1 - y0) - 2 * r, (z1 - z0) - 2 * r,
                                boxstyle=f'round,pad={r}', fc=fc, ec=ec, ls=ls, lw=lw,
                                zorder=zorder, alpha=alpha))


def render():
    new = GripperParams()
    old = GripperParams(lower_ridge=0.0, beak_slim_x=200.0)
    x_cut = new.hook_back_x + 5.0

    fig, (side, sec) = plt.subplots(1, 2, figsize=(12.5, 5.2), facecolor=SURFACE,
                                    gridspec_kw={'width_ratios': [1.55, 1]})
    for ax in (side, sec):
        ax.set_facecolor(SURFACE)
        ax.set_aspect('equal')
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=INK2, labelsize=8)

    # Side view ---------------------------------------------------------------
    lower_new = outline(new) & lower_jaw_zone(new)
    draw(side, lower_new, fc=ORANGE, ec='#8a5a1c', lw=0.8, zorder=1)
    draw(side, beak_world(new), fc=BLUE, ec='#2c6577', lw=0.8, zorder=2)
    draw(side, beak_world(old), fc='none', ec=OLD, lw=1.2, zorder=3)
    side.axvline(new.beak_slim_x, color=INK2, lw=0.8, ls=':')
    side.text(new.beak_slim_x + 0.5, 9.5, 'ramp down to the\n5 mm blade', color=INK2, fontsize=8, va='top')
    for p, colour, dx, tx, ty, ha, what in ((old, OLD, 3.5, 70.5, None, 'left', 'before'),
                                             (new, '#2c6577', -3.5, 57.0, -12.0, 'right', 'now')):
        y0, y1 = y_extent(beak_world(p), x_cut)
        xa = x_cut + dx
        side.annotate('', xy=(xa, y0), xytext=(xa, y1),
                      arrowprops=dict(arrowstyle='<->', color=colour, lw=1.0))
        side.text(tx, (y0 + y1) / 2 if ty is None else ty, f'{y1 - y0:.0f} mm tall\n({what})',
                  color=colour, fontsize=9, ha=ha, va='center')
    side.set_xlim(20, 82)
    side.set_ylim(-36, 12)
    side.set_title('Side view, locked: upper jaw now (blue) and before (grey outline)',
                   loc='left', color=INK, fontsize=10.5)
    side.set_xlabel('X (mm, into the mouth)', color=INK2, fontsize=9)
    side.set_ylabel('Y (mm)', color=INK2, fontsize=9)

    # Section across the hook -------------------------------------------------
    by0, by1 = y_extent(beak_world(new), x_cut)
    oy0, oy1 = y_extent(beak_world(old), x_cut)
    ly0, ly1 = y_extent(lower_new, x_cut)
    rounded(sec, ly0, ly1, -new.floor, new.l1_top, fc=ORANGE, ec='#8a5a1c', zorder=1)
    rounded(sec, by0, by1, new.l1_bottom, new.l1_top, fc=BLUE, ec='#2c6577', zorder=2)
    rounded(sec, oy0, oy1, old.l1_bottom, old.l2_top, fc='none', ec=OLD, ls='--', lw=1.3, zorder=3)
    sec.annotate('', xy=(by1 + 1.5, new.l1_bottom), xytext=(by1 + 1.5, new.l1_top),
                 arrowprops=dict(arrowstyle='<->', color='#2c6577', lw=1.0))
    sec.text(by1 + 2.3, (new.l1_bottom + new.l1_top) / 2,
             f'{new.l1_top - new.l1_bottom:.1f} mm wide\n(was {old.l2_top - old.l1_bottom:.1f})',
             color='#2c6577', fontsize=9, va='center')
    sec.text(ly0 + 0.6, -new.floor + 0.6, 'lower jaw:\nstays under\nthe chin', color='#6b4512', fontsize=8)
    sec.set_xlim(min(ly0, oy0) - 2, max(by1, oy1) + 14)
    sec.set_ylim(-new.floor - 2, old.l2_top + 3)
    sec.set_title(f'Section across the hook (X = {x_cut:.0f}): what the mouth must take',
                  loc='left', color=INK, fontsize=10.5)
    sec.set_xlabel('Y (mm)', color=INK2, fontsize=9)
    sec.set_ylabel('Z (mm, across the mouth)', color=INK2, fontsize=9)

    fig.tight_layout()
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    print(out)


if __name__ == '__main__':
    render()
