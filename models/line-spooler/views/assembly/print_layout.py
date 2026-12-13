"""Every part in its print orientation on two 256 mm beds (no supports)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: F401
from build123d import Pos, Rot
from cad_assembly import Assembly, Component
from params import SpoolerParams
from parts import PARTS, print_pose
from shapes import box
from views.common import PALETTE
from cad_view_helpers import assembly_view

BED = 256.0
GAP = 40.0
SPACING = 4.0
# Which bed each part goes on, and whether to turn it 90° to pack better.
BEDS = (
    ['rear-plate', 'spindle', 'clamp-screw', 'crank-arm', 'clamp-nut', 'cap-nut', 'dial-knob', 'dial-cam',
     'thumb-knob'],
    ['front-plate', 'spool-core', 'spool-cap', 'cone', 'cone', 'drum-ring', 'sleeve', 'collar'],
    ['cam-sleeve', 'guide-bracket', 'guide-rail', 'guide-slider'],
)
TURN = {'rear-plate': 90, 'front-plate': 90}


def pack(sizes):
    """Bottom-left packing of (w, h) rectangles on the bed; returns lower-left corners."""
    placed = []
    for w, h in sizes:
        best = None
        xs = sorted({0.0} | {x + pw + SPACING for x, y, pw, ph in placed})
        ys = sorted({0.0} | {y + ph + SPACING for x, y, pw, ph in placed})
        for y in ys:
            for x in xs:
                if x + w > BED or y + h > BED:
                    continue
                if any(x < px + pw + SPACING - 1e-6 and px < x + w + SPACING - 1e-6 and
                       y < py + ph + SPACING - 1e-6 and py < y + h + SPACING - 1e-6
                       for px, py, pw, ph in placed):
                    continue
                if best is None or (y, x) < (best[1], best[0]):
                    best = (x, y)
        if best is None:
            raise ValueError('parts do not fit on the bed')
        placed.append((best[0], best[1], w, h))
    return [(x, y) for x, y, _, _ in placed]


def render():
    p = SpoolerParams()
    items = []
    for bed, names in enumerate(BEDS):
        ox = bed * (BED + GAP)
        items.append(Component(f'bed-{bed}', 'bed', box(ox - BED / 2, ox + BED / 2, -BED / 2, BED / 2, -2, 0)))
        shapes = [Rot(Z=TURN.get(n, 0)) * print_pose(n, PARTS[n](p)) for n in names]
        sizes = [(s.bounding_box().size.X, s.bounding_box().size.Y) for s in shapes]
        for n, s, (x, y) in zip(names, shapes, pack(sizes)):
            b = s.bounding_box()
            items.append(Component(n, n, Pos(ox - BED / 2 + x - b.min.X, -BED / 2 + y - b.min.Y, 0) * s))
    palette = dict(PALETTE, bed='#e6e7ea')
    assembly_view(__file__, Assembly(tuple(items)), camera=(296, -460, 560), look_at=(296, 0, 0), palette=palette,
                  title='Print beds (256 mm): every part flat, no supports, PETG (third bed: level-wind guide)', width=2400, height=1100)


if __name__ == '__main__':
    render()
