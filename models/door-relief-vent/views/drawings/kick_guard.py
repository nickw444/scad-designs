"""Kick protection: plan section through the guard bars with the toe probe."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import PALETTE, VentParams, make_assembly  # noqa: E402
from views.drawings.sheet import Panel, measure, write_sheet  # noqa: E402
from build123d import Compound  # noqa: E402
from parts.louvre import blades  # noqa: E402

TOE = '#e78d69'


def render(params=None):
    p = params or VentParams()
    if not p.kick_guarded:
        Path(__file__).with_suffix('.svg').unlink(missing_ok=True)  # guard disabled
        return None
    asm = make_assembly(p, door=True, hardware=False)
    louvre = Compound(children=[c.shape for c in asm.components if c.part_name == 'louvre'])
    door = asm.get('door')
    bars = sorted(p.mullion_xs)
    left, right = bars[len(bars) // 2 - 1], bars[len(bars) // 2]
    half = p.support_mullion_width / 2
    bay = (right - half) - (left + half)
    centre = (left + right) / 2
    r = p.kick_toe_radius
    pen = p.toe_penetration(bay)
    level = 0.0
    panel = Panel('xz', level, (centre - 75, centre + 75, p.face_z - 22, p.blade_end_z + 4),
                  (40, 110, 1520, 600), title=f'Horizontal section at mid-height (Y = {level:g})')
    panel.part(door, PALETTE['door'])
    panel.part(louvre, PALETTE['louvre'])
    cx, cz = panel.px(centre, p.face_z + pen - r)
    panel.items.append(f'<circle cx="{cx:.1f}" cy="{cz:.1f}" r="{r * panel.scale:.1f}" '
                       f'fill="{TOE}" fill-opacity="0.25" stroke="{TOE}" stroke-width="2" '
                       f'clip-path="url(#clip{id(panel)})"/>')
    bank = blades(p)
    blade_front = measure(bank, centre - 2, centre + 2, -60, 60, -50, 50).min.Z
    bar_face = measure(louvre, left - 0.5, left + 0.5, -1, 1, -50, 50).min.Z
    panel.dim((left - half - 3, bar_face), (left - half - 3, blade_front), -30, 'blade inset ')
    panel.dim((left + half, p.face_z - 6), (right - half, p.face_z - 6), 25, 'bay ')
    panel.dim((centre + 6, p.face_z), (centre + 6, p.face_z + pen), 70, 'toe reach ')
    panel.label((centre, p.face_z - 14), f'toe probe, R{r:g}', anchor='middle', cls='dimtext')
    panel.label((centre - 73, p.face_z - 2), 'room face', dy=-4)
    panel.label((right, p.blade_end_z + 2), 'guard bar', anchor='middle')
    write_sheet(
        __file__, title=f'Kick guard · blades {p.blade_inset:g} mm behind flush '
        f'{p.support_mullion_width:g} mm guard bars', panels=[panel], height=880,
        legend=[('louvre', PALETTE['louvre']), ('door', PALETTE['door']), ('toe probe', TOE)],
        notes=[f'{len(bars)} guard bars split the blades into {len(bars) + 1} bays of {bay:.1f} mm. '
               f'A R{r:g} mm toe stops after {pen:.1f} mm, {p.blade_inset - pen:.1f} mm short of the blades.',
               f'Blades are {p.louvre_blade_thickness:g} mm thick; their recessed front edges are '
               'bevelled 45° and bridge between the bars when printed face-down.',
               f'The {p.face_flange_thickness:g} mm face flange has a {p.face_edge_chamfer:g} mm 45° '
               'outer chamfer so a passing foot glances off.'])


if __name__ == '__main__':
    render()
