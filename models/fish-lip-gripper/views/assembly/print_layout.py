"""All four parts in their print orientation on a 256 mm bed (no supports)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: F401  (adds tools/ to sys.path)
from build123d import Box, Pos, Rot
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from params import GripperParams
from parts import PARTS, print_pose
from views.common import PALETTE

LAYOUT = {'frame': (0, 88, 0), 'lid': (0, 8, 0), 'upper-jaw': (55, -100, 0),
          'thumb-slider': (-62, -80, 0), 'jaw-hub': (55, -60, 0), 'jaw-spring': (-62, -110, 0)}


def render():
    p = GripperParams()
    items = [Component('bed', 'bed', Pos(0, 0, -1) * Box(256, 256, 2))]
    for name, (x, y, a) in LAYOUT.items():
        items.append(Component(name, name, Pos(x, y, 0) * Rot(Z=a) * print_pose(name, PARTS[name](p))))
    palette = dict(PALETTE, bed='#e6e7ea')
    boxes = [c.shape.bounding_box() for c in items[1:]]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            apart = (a.max.X < b.min.X or b.max.X < a.min.X or a.max.Y < b.min.Y or b.max.Y < a.min.Y)
            if not apart:
                raise ValueError('print layout parts overlap')
        if max(abs(a.min.X), abs(a.max.X), abs(a.min.Y), abs(a.max.Y)) > 128:
            raise ValueError('print layout part off the bed')
    assembly_view(__file__, Assembly(tuple(items)), camera=(90, -260, 330), look_at=(0, 0, 0),
                  title='Print layout: every part flat, no supports (strut in TPU 95A)', palette=palette)


if __name__ == '__main__':
    render()
