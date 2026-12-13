"""Brake leaf, shoe, drum ring and dial cam (slice through the plate gap)."""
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
    asm = make_assembly(p, load='printed', crank=False, hardware=True, table=False, dial=0.0)
    keep = box(4, 24, -300, 300, -300, 300)
    out = []
    for c in asm.components:
        if c.part_name in ('spool-core', 'spool-cap', 'collar', 'thumb-knob'):
            continue
        s = c.shape & keep
        if s is not None and s.solids():
            out.append(Component(c.name, c.part_name, s))
    assembly_view(__file__, Assembly(tuple(out)), camera=(700, -20, 25), look_at=(0, -20, 25), palette=PALETTE,
                  title='Inside the stand (slice between the plates): leaf, shoe, drum ring, dial cam, clamp nut')


if __name__ == '__main__':
    render()
