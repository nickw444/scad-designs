"""Shop spools centred three ways (cut through the spindle axis):
a Ø10 bore on the bare hex, then Ø16 and Ø45 bores on the same pair of
cones."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: F401
from build123d import Pos
from assembly import SHOP_SPOOLS, rotor_components
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from params import SpoolerParams
from shapes import box
from views.common import PALETTE

KEEP = {'spindle', 'sleeve', 'cone', 'filler-spool', 'line', 'collar', 'thumb-knob'}


def render():
    p = SpoolerParams()
    ys, zs = p.axis
    items = []
    for i, (name, spool) in enumerate(SHOP_SPOOLS.items()):
        dz = -160.0 * i
        cut = box(-200, 400, ys, ys + 200, zs - 100, zs + 100)
        for c in rotor_components(p, 0.0, 'commercial', hardware=True, crank=False, commercial=spool):
            if c.part_name not in KEEP and c.name != 'thumbscrew':
                continue
            s = c.shape & cut
            if s is None or not s.solids():
                continue
            items.append(Component(f'{c.name}-{name}', c.part_name, Pos(0, 0, dz) * s))
    palette = dict(PALETTE, line='#9cc9ee')
    assembly_view(__file__, Assembly(tuple(items)), camera=(80, -900, zs - 160), look_at=(80, 0, zs - 160),
                  palette=palette, width=1600, height=1500,
                  title='Shop spools, cut on the axis: 10 mm bore on the hex | 16 mm and 45 mm bores on the same cones')


if __name__ == '__main__':
    render()
