"""Tongue-and-groove seam between the two louvre halves."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import PALETTE, VentParams  # noqa: E402
from views.drawings.sheet import Panel, measure, write_sheet  # noqa: E402
from parts import louvre as lv  # noqa: E402

GROOVE = '#c3c9d1'


def render(params=None):
    p = params or VentParams()
    if not p.is_split:
        Path(__file__).with_suffix('.svg').unlink(missing_ok=True)  # no seam to draw
        return None
    groove, tongue = lv.louvre_face_left(p), lv.louvre_face_right(p)
    ry = lv.rib_positions(p)[1]
    zmid = (p.face_z + p.mullion_end_z) / 2
    plan = Panel('xy', zmid, (-9, 9, ry - 7, ry + 7), (40, 110, 700, 560),
                 title=f'Plan section · Z = {zmid:.1f}')
    side = Panel('xz', ry, (-9, 9, p.face_z - 2, p.mullion_end_z + 2), (800, 110, 760, 560),
                 title=f'Side section through the tongue · Y = {ry:.1f}')
    for panel in (plan, side):
        panel.part(groove, GROOVE)
        panel.part(tongue, PALETTE['louvre'])
    g = measure(groove, -6, 0.0, ry - 5, ry + 5, zmid - 0.1, zmid + 0.1)
    # Groove floor and walls: the void inside the groove half's mullion.
    t = measure(tongue, -5, -0.01, ry - 5, ry + 5, zmid - 0.1, zmid + 0.1)
    floor = measure(groove, -6, -0.01, ry - 0.5, ry + 0.5, zmid - 0.1, zmid + 0.1).max.X
    upper_wall = measure(groove, -1.5, -0.5, t.max.Y, ry + 5, zmid - 0.1, zmid + 0.1).min.Y
    plan.dim((floor, ry - 4), (t.min.X, ry - 4), 30, 'tip ')
    plan.dim((-3.5, t.max.Y), (-3.5, upper_wall), 120, 'side ')
    plan.dim((t.min.X, ry + 4.5), (0, ry + 4.5), -20, 'tongue ')
    plan.label((4, ry - 6), 'tongue half', anchor='middle')
    plan.label((-4.5, ry - 6), 'groove half', anchor='middle')
    roof = measure(groove, -1.0, -0.9, ry - 0.2, ry + 0.2, p.face_z + 1, p.mullion_end_z + 1)
    tongue_top = measure(tongue, -1.0, -0.9, ry - 0.2, ry + 0.2, p.face_z, p.mullion_end_z).max.Z
    side.dim((-0.95, tongue_top), (-0.95, roof.max.Z if roof.max.Z < p.mullion_end_z - 0.5 else roof.min.Z), 0, 'roof gap ')
    side.label((-8.5, p.face_z - 1.2), 'room face (print bed)')
    side.label((-8.5, p.mullion_end_z - 1.5), '45° groove roof blocks sight', dy=-6)
    write_sheet(__file__, title='Louvre seam · sliding tongue and groove',
                panels=[plan, side], height=760,
                legend=[('groove half', GROOVE), ('tongue half', PALETTE['louvre'])],
                notes=['Fit the groove half first, then slide the tongue half in from the room side; '
                       'the tongue is open only at the face end.',
                       f'Tongue {p.rib_depth:g} × {p.rib_width:g} mm with {p.rib_clearance:g} mm '
                       'clearance; the groove has a 45° roof so it prints face-down unsupported.'])


if __name__ == '__main__':
    render()
