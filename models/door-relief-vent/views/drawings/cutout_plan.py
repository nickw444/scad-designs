"""Room-side elevation: door cutout, flange, seams and fixing positions."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import PALETTE, VentParams, make_assembly  # noqa: E402
from views.drawings.sheet import Panel, measure, write_sheet  # noqa: E402
from build123d import Compound  # noqa: E402


def render(params=None):
    p = params or VentParams()
    asm = make_assembly(p, door=True, hardware=False, door_margin=25)
    door = asm.get('door')
    louvre = Compound(children=[c.shape for c in asm.components if c.part_name == 'louvre'])
    trim = Compound(children=[c.shape for c in asm.components if c.part_name == 'trim'])
    fw, fh = p.flange
    t = p.door_thickness
    cut = Panel('xy', t / 2, (-fw / 2 - 30, fw / 2 + 30, -fh / 2 - 30, fh / 2 + 30),
                (40, 110, 740, 520), title='Door cutout (mid-door section) with sleeve')
    face = Panel('xy', -1.0, (-fw / 2 - 30, fw / 2 + 75, -fh / 2 - 30, fh / 2 + 30),
                 (820, 110, 740, 520), title='Trim flange (cupboard side) · bolts and seams')
    cut.part(door, PALETTE['door'])
    cut.part(louvre, PALETTE['louvre'])
    face.level = t + 2.0
    face.part(trim, PALETTE['trim'])
    left = measure(door, -fw, 0, -2, 2, 1, t - 1).max.X
    right = measure(door, 0, fw, -2, 2, 1, t - 1).min.X
    bottom = measure(door, -2, 2, -fh, 0, 1, t - 1).max.Y
    top = measure(door, -2, 2, 0, fh, 1, t - 1).min.Y
    cut.dim((left, bottom), (right, bottom), 60, 'cut ')
    cut.dim((right, bottom), (right, top), 60, 'cut ')
    tb = trim.bounding_box()
    face.dim((tb.min.X, tb.min.Y), (tb.max.X, tb.min.Y), 40, 'flange ')
    face.dim((tb.max.X, tb.min.Y), (tb.max.X, tb.max.Y), 40, 'flange ')
    for x, y in p.bolt_positions:
        face.label((x, y), '+', anchor='middle', dy=6, cls='dimtext')
    for s in p.trim_split_xs:
        face.label((s, tb.max.Y), f'seam X = {s:.1f}', anchor='middle', dy=-6)
    n = len(p.bolt_positions)
    write_sheet(__file__, title=f'Cutout {p.cutout_width:g} × {p.cutout_height:g} mm · '
                f'corner radius up to {p.cutout_corner_radius:g} mm',
                panels=[cut, face], height=760,
                legend=[('louvre', PALETTE['louvre']), ('trim', PALETTE['trim']),
                        ('door', PALETTE['door'])],
                notes=[f'Cut the door to the dimensions shown; drilled corners up to Ø'
                       f'{2 * p.cutout_corner_radius:g} mm are fine. The sleeve has '
                       f'{p.cut_clearance:g} mm clearance per side; the flanges cover '
                       f'{p.flange_overlap:g} mm beyond the cut.',
                       f'{n} × M3 × {p.bolt_length:g} cap bolts and {n} heat-set inserts; fits '
                       f'{p.door_thickness_min:g}–{p.door_thickness_max:g} mm doors. '
                       'Seams: louvre at X = 0, trim staggered so it bridges the louvre seam.'])


if __name__ == '__main__':
    render()
