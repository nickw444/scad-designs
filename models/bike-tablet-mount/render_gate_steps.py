"""Four-step picture of closing the gate, seen from the right, behind and below."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from build123d import Pos, Rot
from PIL import Image

from assembly import gate_lean, handlebar, stem
from params import GATE_PADS, STEM_RISE, VIEWS
from parts import bar_mount, stem_gate, thumb_screw
from render_views import PALETTE
from cad_assembly import Assembly, Component
from cad_render_shaded import render_assembly

PAD = GATE_PADS['mid']
# swing, right screw distance out (None: removed), extra front-up angle, title, subtitle
STEPS = (
    (90, None, 5, 'Hooks on the bar, gate hanging', 'Hold the front up slightly. The gate hangs from the left screw.'),
    (25, None, 5, 'Swing the gate up under the stem', 'It pivots like a door, flat against the back of the mount.'),
    (0, 22, 5, 'The lip stops it with the holes in line', 'Push the right thumb screw through and turn it clockwise.'),
    (0, 0, 0, 'Tighten both screws', 'Lower the front: the weight rests on the stem.'),
)


def step(job):
    index, folder = job
    swing, out, raised, title, subtitle = STEPS[index]
    lean = gate_lean(PAD) + raised
    shapes = [('bar mount', bar_mount()), ('stem gate', stem_gate(PAD, swing)),
              ('thumb screw', thumb_screw(-1)), ('handlebar', handlebar()), ('stem', stem(lean))]
    if out is not None:
        shapes.append(('thumb screw', Pos(Y=-out) * thumb_screw()))
    scene = Assembly(tuple(Component(f'{n}-{i}', n, Rot(X=STEM_RISE + lean) * s) for i, (n, s) in enumerate(shapes)))
    path = Path(folder) / f'{index}.png'
    render_assembly(scene, path, camera=(420, -330, -170), look_at=(0, 0, 0), title=title,
                    subtitle=subtitle, badge=str(index + 1), palette=PALETTE, width=1000, height=800)
    return path


def main():
    with TemporaryDirectory() as folder, ProcessPoolExecutor(max_workers=4) as pool:
        tiles = [Image.open(p).copy() for p in pool.map(step, [(i, folder) for i in range(4)])]
    w, h = tiles[0].size
    sheet = Image.new('RGB', (2 * w, 2 * h))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, (w * (i % 2), h * (i // 2)))
    sheet.save(VIEWS / 'gate-steps.png')


if __name__ == '__main__':
    main()
