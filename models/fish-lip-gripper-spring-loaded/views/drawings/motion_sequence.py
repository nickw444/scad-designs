"""Side view through the cover: closed, half open and fully squeezed."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import Rot

import paths  # noqa: F401
from kinematics import clamp_force, hook_x, trigger_force
from params import GripperParams
from parts.band import band_outline
from parts.frame import bolt_sites, cover_outline, lower_jaw_zone, outline, walls
from parts.lever import lever_outline, plate_zone, thick_face
from plot2d import draw

FLOOR, WALL, COVER = '#f6e2bd', '#e39a3b', '#b08a50'
LEVER, THICK, PLATE, BAND, INK, INK2 = '#4f9fb8', '#2c6577', '#9cc9d6', '#2ca02c', '#0b0b0b', '#52514e'


def render():
    p = GripperParams()
    body, w = outline(p), walls(p)
    cases = [(0.0, 'Closed: the band holds the hook on the ridge'),
             (p.open_angle / 2, 'Half squeezed'),
             (p.open_angle, 'Fully squeezed: jaws open')]
    fig, axs = plt.subplots(1, 3, figsize=(19, 5.0), facecolor='#fcfcfb')
    for ax, (deg, title) in zip(axs, cases):
        draw(ax, body, fc=FLOOR, ec='#b08a50', lw=0.6)
        draw(ax, w, fc=WALL, ec='none')
        draw(ax, body & lower_jaw_zone(p), fc=WALL, ec='none')
        draw(ax, cover_outline(p), fc='none', ec=COVER, lw=1.0)
        draw(ax, Rot(Z=deg) * lever_outline(p), fc=LEVER, ec='#2c6577', lw=0.7, alpha=0.9)
        draw(ax, Rot(Z=deg) * thick_face(p), fc=THICK, ec='none', alpha=0.55)
        draw(ax, Rot(Z=deg) * plate_zone(p), fc=PLATE, ec='none')
        draw(ax, band_outline(p, deg), fc=BAND, ec='#1b6b1b', lw=0.6)
        for x, y in bolt_sites(p):
            ax.add_patch(plt.Circle((x, y), 2.9, fc='#555', ec='none'))
        ax.set_title(f'{title}  ({deg:g} deg; clamp at hook {clamp_force(p, deg, hook_x(p)):.0f} N, '
                     f'trigger {trigger_force(p, deg):.0f} N)', loc='left', fontsize=9.5, color=INK)
        ax.set_aspect('equal')
        ax.set_xlim(p.butt_x - 4, p.jaw_tip_x + 6)
        ax.set_ylim(p.head_bottom - 4, p.head_top + 4)
        ax.axis('off')
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c, ec='none') for c in (FLOOR, WALL, LEVER, THICK, PLATE, BAND)]
    fig.legend(handles, ['floor only (head: floor + cover plates)', 'frame walls', 'lever (6 mm)',
                         'thick trigger (11.25 mm)', 'thin horn plate under the band', 'TPU band'],
               loc='lower center', ncol=6, frameon=False, fontsize=9)
    fig.text(0.01, 0.97, 'Viewed through the cover (outline in brown; bolt sites dark)', fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=130, facecolor='#fcfcfb')
    print(out)


if __name__ == '__main__':
    render()
