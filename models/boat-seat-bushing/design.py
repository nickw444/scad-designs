"""Pivot bushing between a boat seat's fixed post and the seat tube.

Installed frame, millimetres: Z = 0 is the open end, pushed down over the post.
The lip at Z = HEIGHT rests on top of the post, and the seat tube slides over
the outside.
"""
from pathlib import Path
import sys

from build123d import Align, Axis, Box, Cylinder, Plane, Polygon, Pos, Rot, revolve

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / 'tools'))
BUILD = ROOT / 'build'
VIEWS = ROOT / 'views'
STL = BUILD / 'boat-seat-bushing.stl'

# --- Measured on the boat and the old bushing -------------------------------
POST_D = 73.3                   # fixed post, outside
SEAT_D = 80.8                   # seat tube, inside
HEIGHT = 70.0                   # overall, measured (about)
OPENING_D = 57.5                # hole through the lip, 57.55 on the calipers

LIP_T = 4.0                     # end thickness, between post top and seat (about)

# Outside diameter of the old bushing at heights above the open end. Calipers
# read 80.5 at the open end, 79.35 midway and 78.0 near the lip; the heights
# between come from the scan.
OLD_OUTSIDE = ((0, 80.4), (20, 80.4), (40, 79.2), (HEIGHT, 78.0))

# --- Fit --------------------------------------------------------------------
BORE_D = POST_D + 0.2           # straight all the way up
TAPER_L = 30.0                  # top of the outside, where the old one binds
TAPER_D = 2.0                   # extra diameter taken off the old shape at the top


def outside_d(z):
    """New outside diameter at height z, ignoring the end chamfers."""
    for (z0, d0), (z1, d1) in zip(OLD_OUTSIDE, OLD_OUTSIDE[1:]):
        if z <= z1:
            old = d0 + (d1 - d0) * (z - z0) / (z1 - z0)
            return old - TAPER_D * max(0, z - (HEIGHT - TAPER_L)) / TAPER_L
    raise ValueError(f'{z} is above the bushing')


# --- Clamp slots in the open end --------------------------------------------
# The original has about four on one side. Evenly spaced, any rotation works.
SLOTS = 8
SLOT_W = 3.0
SLOT_L = 18.0                   # including the round end

TOP_CHAMFER = 2.0               # leads the seat tube on
BORE_CHAMFER = 1.0              # leads the bushing onto the post
FOOT_CHAMFER = 0.5


def bushing():
    bore, body, top, hole = (d / 2 for d in (BORE_D, outside_d(0), outside_d(HEIGHT), OPENING_D))
    bends = sorted({z for z, _ in OLD_OUTSIDE[1:-1]} | {HEIGHT - TAPER_L, HEIGHT - TOP_CHAMFER})
    profile = Plane.XZ * Polygon(
        (bore + BORE_CHAMFER, 0), (body - FOOT_CHAMFER, 0), (body, FOOT_CHAMFER),
        *((outside_d(z) / 2, z) for z in bends),
        (top - TOP_CHAMFER, HEIGHT), (hole, HEIGHT), (hole, HEIGHT - LIP_T),
        (bore, HEIGHT - LIP_T), (bore, BORE_CHAMFER), align=None)
    part = revolve(profile, Axis.Z)

    straight = SLOT_L - SLOT_W / 2
    slot = (Box(POST_D, SLOT_W, straight, align=(Align.MIN, Align.CENTER, Align.MIN))
            + Pos(0, 0, straight) * Rot(Y=90)
            * Cylinder(SLOT_W / 2, POST_D, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    for i in range(SLOTS):
        part -= Rot(Z=360 / SLOTS * i) * slot
    return part


def print_pose():
    """Lip on the bed, open end up: no supports."""
    return Pos(0, 0, HEIGHT) * Rot(X=180) * bushing()
