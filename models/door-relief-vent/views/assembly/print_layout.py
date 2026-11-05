"""Every printable part in its print orientation (face-down on the bed)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from build123d import Pos  # noqa: E402
from views.common import PALETTE, VentParams, render_assembly_view  # noqa: E402
from cad_assembly import Assembly, Component  # noqa: E402
from parts import part_builders, print_pose  # noqa: E402


def render(params=None):
    p = params or VentParams()
    items, x = [], 0.0
    for name, (family, make) in part_builders(p).items():
        shape = print_pose(family, make(), p)
        box = shape.bounding_box()
        items.append(Component(name, family, Pos(x - box.min.X, -box.center().Y, 0) * shape))
        x += box.size.X + 25
    render_assembly_view(__file__, Assembly(tuple(items)), camera=(x / 2 - 200, -650, 700),
                         look_at=(x / 2, 0, 0), title=f'Print layout · {len(items)} parts, '
                         f'each within a {p.print_bed:g} mm bed ({p.bed_margin:g} mm margin), face down', palette=PALETTE)


if __name__ == '__main__':
    render()
