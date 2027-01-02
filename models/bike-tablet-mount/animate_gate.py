"""Animate fitting the mount: hooks on, gate swung up and screwed on, front lowered."""
from concurrent.futures import ProcessPoolExecutor
import os
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from build123d import Axis, Pos, Rot, Vector, fillet
from PIL import Image, ImageDraw, ImageFont

from assembly import gate_lean
from params import (BAR_D, GATE_PADS, SCREW_X, SCREW_Z, STEM_BODY_W, STEM_CLAMP_W, STEM_HALF_H, STEM_RISE,
                    THREAD_PITCH, VIEWS)
from parts import bar_mount, box, rod_x, stem_gate, thumb_screw
from render_views import PALETTE
from cad_assembly import Assembly, Component
from cad_render_shaded import render_assembly

PAD = GATE_PADS['mid']
LEAN = gate_lean(PAD)
W, H = 640, 690
ZOOM = 1.25
CAMERAS = (((300, -420, -230), 'From behind, below and to the right', (0.47, 0.51)),
           ((500, -40, -50), 'From the right: the seat is to the left', (0.50, 0.52)))
# Pose: mount height, gate swing, right screw distance out, front-up angle.
OUT = 60
PHASES = (
    ('1  Lower the hooks over the bar. The gate hangs from the left screw.', 10,
     (45, 90, OUT, 5), (0, 90, OUT, 5)),
    ('2  Swing the gate up under the stem, like a door, until it stops.', 14,
     (0, 90, OUT, 5), (0, 0, OUT, 5)),
    ('3  Push the right thumb screw through the gate.', 8, (0, 0, OUT, 5), (0, 0, 14, 5)),
    ('4  Turn it clockwise about four turns, then nip up the left one.', 18,
     (0, 0, 14, 5), (0, 0, 0, 5)),
    ('5  Lower the front. The gate rests against the stem.', 8, (0, 0, 0, 5), (0, 0, 0, 0)),
)


def frames():
    for number, (caption, count, start, end) in enumerate(PHASES):
        for i in range(count + 1):
            t = i / count
            t = t * t * (3 - 2 * t)
            pose = [a + (b - a) * t for a, b in zip(start, end)]
            yield caption, pose, 90 if i < count or number == 2 else 900


class Extents:
    """Invisible corner points that stop the renderer re-zooming between frames."""

    def tessellate(self, *_):
        points = [Vector(x, y, z) for x in (-62, 62) for y in (-95, 95) for z in (-75, 100)]
        return points, [(i, i, i) for i in range(len(points))]


@cache
def fixed_parts():
    return bar_mount(), thumb_screw(-1), thumb_screw()


@cache
def bike():
    half = STEM_CLAMP_W / 2
    tube = box(-STEM_BODY_W / 2, STEM_BODY_W / 2, -100, -20, -STEM_HALF_H, STEM_HALF_H)
    tube = fillet(tube.edges().filter_by(Axis.Y), 12)
    drum = rod_x(28, -half, half) - rod_x(BAR_D / 2, -30, 30)
    return rod_x(BAR_D / 2, -62, 62), drum + Rot(X=STEM_RISE) * tube


def draw(job):
    index, view, pose, folder = job
    height, swing, out, raised = pose
    place = Pos(0, 0, height) * Rot(X=STEM_RISE + LEAN + raised)
    bar, stem = bike()
    mount, left, right = fixed_parts()
    if out < OUT:       # shown only once the gate is up
        turn = -360 * out / THREAD_PITCH
        right = (Pos(SCREW_X, -out, SCREW_Z) * Rot(Y=turn if out <= 14 else 0)
                 * Pos(-SCREW_X, 0, -SCREW_Z) * right)
    shapes = [('bar mount', place * mount), ('thumb screw', place * left),
              ('stem gate', place * stem_gate(PAD, swing)),
              ('handlebar', bar), ('stem', stem), ('extents', Extents())]
    if out < OUT:
        shapes.append(('thumb screw', place * right))
    path = Path(folder) / f'{index:03}-{view}.png'
    render_assembly(SimpleNamespace(components=[Component(f'{n}-{i}', n, s) for i, (n, s) in enumerate(shapes)]),
                    path, camera=CAMERAS[view][0], look_at=(0, 0, 0), palette=PALETTE,
                    legend_exclude=tuple(n for n, _ in shapes), width=int(ZOOM * W) + 180, height=int(ZOOM * H) + 330)
    return path


def main():
    poses = list(frames())
    title, small = ImageFont.load_default(size=27), ImageFont.load_default(size=19)
    with TemporaryDirectory() as folder:
        jobs = [(i, v, pose, folder) for i, (_, pose, _) in enumerate(poses) for v in (0, 1)]
        with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
            paths = list(pool.map(draw, jobs, chunksize=2))
        sheets = []
        for i, (caption, _, _) in enumerate(poses):
            sheet = Image.new('RGB', (2 * W, H + 120), (248, 250, 252))
            pen = ImageDraw.Draw(sheet)
            for v in (0, 1):
                tile = Image.open(paths[2 * i + v])
                # Crop inside the title and legend margins, centred on the action.
                x = int(CAMERAS[v][2][0] * tile.width - W / 2)
                y = int(CAMERAS[v][2][1] * tile.height - H / 2)
                tile = tile.crop((x, y, x + W, y + H))
                sheet.paste(tile, (v * W, 80))
                pen.text((v * W + 28, H + 85), CAMERAS[v][1], font=small, fill='#4a5a6e')
            pen.text((28, 24), caption, font=title, fill='#20344d')
            sheets.append(sheet)
    palette = sheets[-1].quantize(96, dither=Image.Dither.NONE)
    images = [s.quantize(palette=palette, dither=Image.Dither.NONE) for s in sheets]
    durations = [d for *_, d in poses]
    durations[-1] = 2500
    images[0].save(VIEWS / 'gate-fitting.gif', save_all=True, append_images=images[1:],
                   duration=durations, loop=0, optimize=True)
    return sheets


if __name__ == '__main__':
    main()
