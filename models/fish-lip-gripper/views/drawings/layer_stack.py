"""Sections across the tool (YZ planes) showing the two moving layers.

Cuts through the jaw pivot (X = 0, with its M3 bolt and insert) and through
the cam pin at the locked position. Assembled and locked.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from build123d import Box, Pos

import paths  # noqa: F401
from assembly import make_assembly
from kinematics import stroke
from params import GripperParams
from views.common import PALETTE

INK, INK2 = '#0b0b0b', '#52514e'


def section_paths(shape, x):
    """Outlines of the cut faces of ``shape`` on the plane X = x, as (Y, Z) paths."""
    slab = Pos(x, 0, 0) * Box(0.02, 400, 400)
    cut = shape & slab
    if cut is None:
        return []
    out = []
    for face in cut.faces():
        n = face.normal_at()
        if n.X < 0.99:          # keep one side of the slab only
            continue
        verts, codes = [], []
        for wire in [face.outer_wire(), *face.inner_wires()]:
            pts = []
            for edge in wire.order_edges():
                k = max(2, int(edge.length / 0.1) + 1)
                pts += [(v.Y, v.Z) for v in (edge.position_at(t) for t in np.linspace(0, 1, k))]
            verts += pts + [pts[0]]
            codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(pts) - 1) + [MplPath.CLOSEPOLY]
        out.append(MplPath(verts, codes))
    return out


def render():
    p = GripperParams()
    s_lock = stroke(p)[1]
    asm = make_assembly(p)
    cuts = [(0.0, 'Through the jaw pivot (X = 0): frame pin, hub (layer 2) over beak boss (layer 1), lid bolt'),
            (s_lock, f'Through the cam pin, locked (X = {s_lock:.0f}): pin in the straight lock dwell of the hub slot')]
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.4), facecolor='#fcfcfb')
    for ax, (x, title) in zip(axs, cuts):
        seen = set()
        for comp in asm.components:
            colour = PALETTE.get(comp.part_name, '#7e9bbd')
            for path in section_paths(comp.shape, x + 1e-3):
                label = comp.part_name if comp.part_name not in seen else None
                seen.add(comp.part_name)
                ax.add_patch(PathPatch(path, fc=colour, ec='#3a3f45', lw=0.5, label=label))
        z = [-p.floor, 0, p.l1_bottom, p.l1_top, p.l2_bottom, p.l2_top, p.gap, p.gap + p.lid]
        for zz in z:
            ax.axhline(zz, color='#d9d8d3', lw=0.6, zorder=0)
        ax.set_xlim(-38, 46)
        ax.set_ylim(-7, 21)
        ax.set_aspect('equal')
        ax.set_xlabel('Y (mm, up when held)', color=INK2)
        ax.set_ylabel('Z (mm, through the tool)', color=INK2)
        ax.set_title(title, loc='left', fontsize=10.5, color=INK)
        ax.tick_params(colors=INK2)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
    labels = {p.l1_bottom + p.slide_thickness / 2: f'layer 1: {p.slide_thickness:g} mm (slider)',
              p.l2_bottom + p.jaw_thickness / 2: f'layer 2: {p.jaw_thickness:g} mm (jaw)',
              -p.floor / 2: f'floor {p.floor:g} mm', p.gap + p.lid / 2: f'lid {p.lid:g} mm'}
    for zz, text in labels.items():
        axs[1].text(45.5, zz, text, ha='right', va='center', fontsize=8.5, color=INK2)
    handles, names = [], []
    for ax in axs:
        for h, n in zip(*ax.get_legend_handles_labels()):
            if n not in names:
                handles.append(h); names.append(n)
    fig.legend(handles, names, loc='lower center', ncol=len(names), frameon=False, labelcolor=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    out = Path(__file__).with_suffix('.png')
    fig.savefig(out, dpi=130, facecolor='#fcfcfb')
    print(out)


if __name__ == '__main__':
    render()
