"""Side view through the lid at four slider positions (frame layers shaded)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import Pos, Rot

import paths  # noqa: F401
from kinematics import hub_angle, physical_angle, stroke
from params import GripperParams
from parts.frame import bolt_sites, lower_jaw_zone, outline, regions
from parts.jaw import beak_l1_face, beak_l2_face, hub_face, strut_outline
from parts.slider import detent_bump, detent_cuts, l1_body, slider_l2_face
from plot2d import draw

FRAME_FLOOR, FRAME_L1, FRAME_FULL = '#f6e2bd', '#f2c27a', '#e39a3b'
JAW, HUB, SPRING, SLIDER, INK2 = '#4f9fb8', '#7b6fc4', '#2ca02c', '#d8573f', '#52514e'


def render():
    p = GripperParams()
    l1, full = regions(p)
    body = outline(p)
    s0, s1 = stroke(p)
    cases = [(s0, 0.0, 'Open: thumb back'), (0.5 * (s0 + p.blend_start), 0.0, 'Closing (radial yoke)'),
             (s1, 0.0, 'Locked: beak on its stop, strut preloaded'),
             (s1, 5.0, 'Locked on a thick jaw: beak sprung 5 deg against the strut')]
    fig, axs = plt.subplots(2, 2, figsize=(16, 7.6), facecolor='#fcfcfb')
    slider_face = l1_body(p) + detent_bump(p) - detent_cuts(p)
    spring = strut_outline(p, p.strut_length, p.strut_bow)
    for ax, (s, sprung, title) in zip(axs.ravel(), cases):
        phi = float(np.degrees(physical_angle(s, p))) + sprung
        hub = float(np.degrees(hub_angle(s, p)))
        draw(ax, body, fc=FRAME_FLOOR, ec='#b08a50', lw=0.6)
        draw(ax, l1, fc=FRAME_L1, ec='none')
        draw(ax, body & lower_jaw_zone(p), fc=FRAME_L1, ec='none')
        draw(ax, full, fc=FRAME_FULL, ec='none')
        draw(ax, Pos(s, 0) * slider_face, fc=SLIDER, alpha=0.55, ec=SLIDER, lw=0.6)
        draw(ax, Pos(s, 0) * slider_l2_face(p), fc=SLIDER, alpha=0.35, ec=SLIDER, lw=0.6)
        draw(ax, Rot(Z=phi) * beak_l1_face(p), fc=JAW, alpha=0.35, ec='none')
        draw(ax, Rot(Z=phi) * beak_l2_face(p), fc=JAW, alpha=0.6, ec='#2d6f84', lw=0.7)
        draw(ax, Rot(Z=hub) * hub_face(p), fc=HUB, alpha=0.55, ec='#4f4598', lw=0.7)
        draw(ax, Rot(Z=hub) * spring, fc=SPRING, alpha=0.9, ec='#1d6b1d', lw=0.7)
        for x, y in bolt_sites(p):
            ax.add_patch(plt.Circle((x, y), 2.75, fc='#3a3f45', ec='none', alpha=0.8))
        ax.set_title(f'{title}  (slider {s:+.1f} mm, beak {phi:.1f} deg)', loc='left',
                     color='#0b0b0b', fontsize=11)
        ax.set_xlim(-180, 76)
        ax.set_ylim(-38, 50 if phi > 20 else 46)
        ax.set_aspect('equal')
        ax.axis('off')
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c, alpha=a) for c, a in
               ((FRAME_FLOOR, 1), (FRAME_L1, 1), (FRAME_FULL, 1), (SLIDER, .55), (HUB, .55),
                (JAW, .6), (SPRING, .9))]
    fig.legend(handles, ['frame floor only', 'frame to layer-1 height', 'frame to the lid',
                         'thumb slider', 'jaw hub (cam)', 'beak (upper jaw)', 'TPU strut'],
               loc='lower center', ncol=7, frameon=False,
               labelcolor=INK2)
    fig.suptitle('Viewed through the lid (lid and bolts hidden; bolt sites dark)', x=0.01,
                 ha='left', color=INK2, fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=110, facecolor='#fcfcfb')
    print(out)


if __name__ == '__main__':
    render()
