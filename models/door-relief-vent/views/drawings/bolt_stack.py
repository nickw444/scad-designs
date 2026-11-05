"""Bolt-stack sections on the thinnest and thickest supported doors.

The same printed parts are shown on both doors: the trim lip telescopes in
the sleeve bore and the bolt runs past the insert into a clearance hole.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import PALETTE, VentParams, make_assembly  # noqa: E402
from views.drawings.sheet import Panel, measure, write_sheet  # noqa: E402
from build123d import Compound  # noqa: E402


def bolt_xy(p):
    """A long-wall bolt clear of any mullion, so the section shows the sleeve."""
    clear = [(x, y) for x, y in p.bolt_positions if y > 0 and
             all(abs(x - m) > p.mullion_width_at(m) / 2 + 6 for m in p.mullion_xs)]
    return max(clear, key=lambda q: abs(q[0]))


def zoom_panel(p, t, rect, *, cover=False):
    q = p.with_(door_thickness=t)
    asm = make_assembly(q, door=True)
    louvre = Compound(children=[c.shape for c in asm.components if c.part_name == 'louvre'])
    trim = Compound(children=[c.shape for c in asm.components if c.part_name == 'trim'])
    door = asm.get('door')
    bx, by = bolt_xy(p)
    bolt = next(c.shape for c in asm.components if c.name.startswith('bolt-') and
                abs(c.shape.bounding_box().center().X - bx) < 0.1 and
                abs(c.shape.bounding_box().center().Y - by) < 0.1)
    inserts = [c.shape for c in asm.components if c.part_name == 'insert']
    fh = p.flange[1] / 2
    zmax = p.door_thickness_max + p.trim_flange_thickness + 4
    panel = Panel('yz', bx, (p.face_z - 4, zmax, by - 16, fh + 6), rect,
                  title=f'{t:g} mm door' + (' (thinnest)' if t == p.door_thickness_min
                                             else ' (thickest)'))
    shapes = [(door, PALETTE['door']), (louvre, PALETTE['louvre']), (trim, PALETTE['trim'])]
    if inserts:                                   # only with fixing='insert'
        shapes.append((Compound(children=inserts), PALETTE['insert']))
    shapes.append((bolt, PALETTE['bolt']))
    for shape, colour in shapes:
        panel.part(shape, colour)

    w = (bx - 0.05, bx + 0.05)
    cut_edge = measure(door, *w, 0, fh + 20, 5, 25).min.Y
    # Insert boss top (in the pad pocket) and the sleeve end away from the bolt.
    boss_top = measure(louvre, *w, by - 2.5, by - 1.0, 0, 60).max.Z
    away = bx - 20 if bx > 0 else bx + 20          # 20 mm inboard, clear of the pocket
    sleeve_end = measure(louvre, away - 0.05, away + 0.05, by - 1, by + 4, 0, 60).max.Z
    pad_bottom = measure(trim, *w, by - 2.5, by - 1.0, 0, t + 20).min.Z
    trim_face = measure(trim, *w, cut_edge + 1, fh - 3, t - 5, t + 20).max.Z
    head = bolt.bounding_box()
    # The lip is notched around each boss, so measure it 12 mm along the wall.
    inboard = bx - 12 if bx > 0 else bx + 12      # 12 mm along the wall, inside the bore
    lip_tip = measure(trim, inboard - 0.05, inboard + 0.05, 0, fh, 0, t).min.Z
    tip = head.min.Z
    face = measure(louvre, *w, cut_edge + 1, fh - 3, -20, 0).min.Z

    panel.dim((0, fh + 2), (t, fh + 2), -12, 'door ')
    if cover:
        flange_top = measure(louvre, *w, 0, fh + 5, p.face_z + 0.5, -0.5).max.Y
        panel.dim((-2, flange_top), (-2, cut_edge), 40, 'cover ')
        panel.dim((12, cut_edge), (12, measure(louvre, *w, by - 1, fh, 5, 25).max.Y),
                  -60, 'cut clearance ')
        panel.dim((head.max.Z, by - 6), (trim_face, by - 6), 30, 'head recess ',
                  decimals=1)
    panel.dim((boss_top, by - 10), (pad_bottom, by - 10), 40, 'pad gap ')
    panel.dim((lip_tip, by - 14), (sleeve_end, by - 14), 80, 'lip overlap ')
    panel.dim((tip, by + 3.2), (boss_top, by + 3.2), -45, 'bolt past boss top ')
    panel.label((face - 1, by - 15), 'room', anchor='end')
    panel.label((zmax - 1, by - 15), 'cupboard', anchor='end')
    return panel, min(boss_top - tip, p.thread_length)


def render(params=None):
    p = params or VentParams()
    thin, thin_thread = zoom_panel(p, p.door_thickness_min, (40, 110, 740, 640), cover=True)
    thick, thick_thread = zoom_panel(p, p.door_thickness_max, (820, 110, 740, 640))
    write_sheet(
        __file__, title=f'One print, {p.door_thickness_min:g}–{p.door_thickness_max:g} mm doors '
        f'· section through an M3 × {p.bolt_length:g} bolt',
        panels=[thin, thick], height=920,
        legend=[('louvre', PALETTE['louvre']), ('trim', PALETTE['trim']),
                ('door', PALETTE['door'])] + ([('insert', PALETTE['insert'])]
                                              if p.fixing == 'insert' else []),
        notes=[(f'Bolt self-taps into a Ø{p.tap_hole_diameter:g} × {p.tap_length:g} mm printed pilot'
                if p.fixing == 'tap' else f'Bolt threads into a {p.thread_length:g} mm brass insert') +
               f': {thin_thread:.1f} mm of thread (thinnest door), {thick_thread:.1f} mm (thickest). '
               f'Beyond it the bolt runs on into a Ø3.3 clearance hole.',
               f'The trim lip ({p.lip_height:.1f} mm) telescopes in the sleeve bore with '
               f'{p.lip_clearance:g} mm clearance per side; it is notched around each boss, so it '
               'is measured 12 mm along the wall.',
               f'Cap heads recess in Ø5.8 × {p.bolt_counterbore_depth:g} mm counterbores (as the Sonos '
               f'joints), {p.bolt_counterbore_depth - 3:g} mm below the trim face; a {p.trim_pad_depth:g} mm '
               'pad behind each keeps 2 mm under the head and sits in a pocket in the boss.',
               f'The flanges always clamp the door: the sleeve end stays at least '
               f'{p.min_clamp_gap:g} mm short of the cupboard face.'])


if __name__ == '__main__':
    render()
