"""Measured sizes and design dimensions for the bike tablet and phone mount.

Assembly frame, millimetres: the handlebar axis is X through the origin, +Y
runs up the tablet's face away from the rider, and +Z points out of its screen.
Tilt is set by the size of the gate under the stem; see gate_tilt() in assembly.py.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / 'tools'))
BUILD = ROOT / 'build'
VIEWS = ROOT / 'views'
BED = 253.0

# --- Measure these on the bike and devices ---------------------------------
BAR_D = 31.8                    # Bontrager SSR VR clamp zone (published)
STEM_GAP = 48.0                 # clear width between the hooks, over the stem
STEM_HALF_H = 18.0              # assumed: stem centreline to its underside
STEM_RISE = 10.0                # assumed: forward rise from horizontal, degrees
STEM_LENGTH = 105.0             # stamped on the stem
STEM_CLAMP_W = 43.0             # about 40 in the fit photo, plus margin
STEM_BODY_W = 38.0              # estimated from the fit photo
TABLET = (243.1, 171.4, 7.9)    # SM-P605, landscape, no case (published)
TABLET_MASS = 0.547
PHONE = (71.9, 150.0, 8.75)     # iPhone 17 Pro, portrait (published)
PHONE_MASS = 0.206
CASE_SIDE = 1.5                 # assumed thin silicone case, per side
CASE_BACK = 1.5
CASE_FRONT = 0.8                # case rim standing above the glass
CAMERA_START = 97.0             # bottom of cased phone to the camera plateau

PHONE_SIDE = 1                  # +1: phone on the rider's right; -1: left

# --- M3 cap bolts, self-tapped (repo-wide sizes) ---------------------------
TAP_R, CLEAR_R, HEAD_R, HEAD_H, CBORE_R = 1.35, 1.65, 2.75, 3.0, 2.9
THREAD_R = 1.45
PLATE_BOLT = 10.0               # all bolts

# --- Gravity bar mount ------------------------------------------------------
# Two hooks drop over the bar. The weight in front tips the tails up, and a
# gate clamped across them, under the stem, stops them.
TOP_Z = 31.0                    # flat face under the cradle; prints on the bed
BORE_R = BAR_D / 2 + 0.2        # one wrap of electrical tape on the bar
HOOK_W = 13.0
HOOK_X = STEM_GAP / 2 + HOOK_W / 2
HOOK_BACK, HOOK_BOTTOM = -26.0, -8.0
# The brake housing runs along the front of the bar, so the hooks stop high there.
LIP_Z, LIP_Y = 5.0, 20.5
DECK_T, DECK_HALF_X = 16.0, 36.0          # deep, so the long arm stays stiff
DECK_Y0, DECK_Y1 = 46.0, 191.0
DECK_BOLT_X = 30.0
DECK_BOLT_V = (12.0, 72.0)      # above the tablet's lower edge

# Two printed thumb screws clamp a rigid gate to the back of the hooks, under the
# stem. The left one stays in as the gate's hinge.
SCREW_X, SCREW_Z = 35.0, 9.5
FACE_Y = -44.0                  # back of the mount, where the gate clamps
BLOCK_R = 10.0                  # half width of the threaded blocks
GATE_T = 10.0
GATE_REAR = FACE_Y - GATE_T
GATE_Y = -(FACE_Y + GATE_REAR) / 2
BAR_H = 16.0                    # crossbar depth
EYE_R, SHANK_R, HOLE_R = 11.2, 6.8, 7.0
STOP_T = 6.0                    # lip that stops the rising gate with its holes in line
# Height of the crossbar's front edge relative to the bar centre. Higher tilts more.
GATE_PADS = {'low': -9.5, 'mid': -2.5, 'high': 4.5}

# Coarse 45-degree thread, printable upright (screw) and sideways (mount).
THREAD_PITCH, THREAD_ROOT, THREAD_CREST = 3.5, 5.2, 6.5
THREAD_FIT = 0.3
SHANK_END = FACE_Y - 1.0        # stops short, so the knob always clamps the gate
SCREW_TIP = -30.0
KNOB_R, KNOB_T = 12.5, 10.0

# --- Tablet cradle; tray() maps tablet coordinates into the assembly --------
PLATE_T = 5.4
PLATE_Z0 = TOP_Z
TABLET_Z = PLATE_Z0 + PLATE_T   # tablet back
# Tablet positions: distance beyond the first design, which sat too close to the hands.
# Each uses the same-numbered hole in both groups on the deck.
REACHES = (30.0, 40.0, 50.0, 60.0, 70.0)
REACH = 60.0                    # the one shown in the views
FIRST_Y = 38.0
TABLET_Y = FIRST_Y + REACH      # tablet lower edge
TABLET_SHIFT = 48.0             # sideways shift that centres tablet + phone
LIP = 2.2
SIDE_FIT, SIDE_WALL, FOOT_WALL = 0.6, 3.2, 3.8
TABLET_SLOT = TABLET[2] + 0.5
CRADLE_HALF_X = TABLET[0] / 2 + SIDE_FIT + SIDE_WALL
LEAF_T, LEAF_X0, LEAF_X1 = 4.0, 38.0, 108.0
HOOK_FIT = 0.3
HOOK_TRAVEL = LIP - HOOK_FIT + 0.6

# Accessory port: the same 18 x 40 mm M3 pattern on both sides of the cradle.
PORT_X = (94.0, 112.0)
PORT_Y = (50.0, 90.0)           # above the tablet's lower edge
ARM_T = 8.0

# --- Phone cradle -----------------------------------------------------------
CASED = (PHONE[0] + 2 * CASE_SIDE, PHONE[1] + 2 * CASE_SIDE,
         PHONE[2] + CASE_BACK + CASE_FRONT)
PHONE_FIT = 1.55                # per side; the first print, at 0.55, was too tight
PHONE_HALF = CASED[0] / 2 + PHONE_FIT
PHONE_WALL_H = 10.0             # just below the cased phone's face; gravity holds it in
PHONE_WALL = 3.2
PHONE_GAP = 6.0                 # between the two cradles
PHONE_X = CRADLE_HALF_X + PHONE_GAP + PHONE_WALL + PHONE_HALF
PHONE_Y = 8.0                   # phone lower edge above the tablet's
PHONE_PLATE_TOP = 92.0          # stops below the camera plateau
PHONE_LIP_LEFT = 70.0           # stops below the volume buttons
PHONE_LIP_RIGHT = 36.0          # stops below Camera Control
