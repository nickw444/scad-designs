"""Level-wind guide fitted for winding line onto a printed spool."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: F401
from assembly import make_assembly
from cad_view_helpers import assembly_view
from params import SpoolerParams
from parts.guide import eyelet_offset, pin_x, rail_axis, x_cam, cam_length
from views.common import PALETTE


def render():
    p = SpoolerParams()
    ys, zs = p.axis
    theta = 60.0
    asm = make_assembly(p, load='printed', crank=True, guide=True, theta=theta, table=False)
    xp = float(pin_x(p, theta))
    ry, rz = rail_axis(p)
    notes = [
        {'point': (xp + eyelet_offset(p), ys, zs + p.eyelet_height), 'offset': (-420, 30),
         'text': 'Eyelet: the line passes through here\nand is laid across the barrel'},
        {'point': (x_cam(p) + cam_length(p) / 2, ys - p.cam_r * 0.7, zs + p.cam_r * 0.7), 'offset': (120, 90),
         'text': 'Cam sleeve: its groove sweeps the\nslider 20 mm out and back per turn'},
        {'point': (xp, ys, zs + p.cam_r + 4), 'offset': (150, -60),
         'text': 'Follower in the groove\n(drives both ways, no spring)'},
        {'point': ((29 + 46) / 2, ry, rz + 6), 'offset': (-300, -60),
         'text': 'Bracket: 2 x M3 x 10 into the\nbrake-anchor block, holds the rail'},
    ]
    assembly_view(__file__, asm, camera=(330, -420, 300), look_at=(60, -40, 80), palette=PALETTE,
                  title='Level-wind guide: lays line evenly onto a printed spool',
                  subtitle='Crank or a slow drill (up to about 200 rpm). Unbolt the bracket for big shop spools',
                  annotations=notes)


if __name__ == '__main__':
    render()
