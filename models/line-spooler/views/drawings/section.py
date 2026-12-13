"""Section through the spindle axis: the rotor stack, bearings and clamp."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: F401
from assembly import make_assembly
from cad_assembly import Assembly, Component
from cad_view_helpers import assembly_view
from params import SpoolerParams
from shapes import box
from views.common import PALETTE


def render():
    p = SpoolerParams()
    ys, zs = p.axis
    asm = make_assembly(p, load='printed', crank=True)
    keep = box(-200, 300, ys, ys + 40, -200, 300)
    out = []
    for c in asm.components:
        if c.part_name == 'table':
            continue
        s = c.shape & keep
        if s is not None and s.solids():
            out.append(Component(c.name, c.part_name, s))
    assembly_view(__file__, Assembly(tuple(out)), camera=(45, -700, zs), look_at=(45, 0, zs),
                  palette=PALETTE, title='Section on the spindle axis: cap nut | rear plate | drum | front plate | '
                                         'backstop | spool | collar')


if __name__ == '__main__':
    render()
