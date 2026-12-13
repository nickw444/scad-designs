"""Printable part registry: builder, quantity, and print pose.

Builders return parts in their own frames: plates, clamp and spindle in the
assembly frame; everything else in its local print frame (see placement.py).
``print_pose`` turns a part onto the bed face down, minimum Z at 0, centred.
"""
from __future__ import annotations

from build123d import Pos, Rot

from params import SpoolerParams
from parts.crank import crank_arm
from parts.guide import cam_sleeve, guide_bracket, guide_rail, guide_slider
from parts.rotor import (collar, cone, cap_nut, dial_cam, dial_knob, drum_ring, sleeve, spindle,
                         thumb_knob)
from parts.spool import spool_cap, spool_core
from parts.stand import clamp_nut, clamp_screw_local, front_plate, rear_plate

PARTS = {
    'rear-plate': rear_plate,
    'front-plate': front_plate,
    'clamp-nut': clamp_nut,
    'clamp-screw': clamp_screw_local,
    'spindle': spindle,
    'sleeve': sleeve,
    'drum-ring': drum_ring,
    'cap-nut': cap_nut,
    'dial-cam': dial_cam,
    'dial-knob': dial_knob,
    'collar': collar,
    'thumb-knob': thumb_knob,
    'cone': cone,
    'spool-core': spool_core,
    'spool-cap': spool_cap,
    'crank-arm': crank_arm,
    'cam-sleeve': cam_sleeve,
    'guide-rail': guide_rail,
    'guide-bracket': guide_bracket,
    'guide-slider': guide_slider,
}

# Copies for one complete spooler. Print as many spool core/cap pairs as you
# want lines to keep on hand.
QUANTITY = {name: 1 for name in PARTS} | {'cone': 2}

# What goes on the bed, in each builder's own frame.
_POSE = {
    'rear-plate': Rot(Y=-90),       # outer face (X = 0) down: grooves and bores open at the bed
    'front-plate': Rot(Y=90),       # outer face (X = 38) down: flexures stand up from it
    'collar': Rot(Y=-90),           # on a side flat, thumbscrew insert vertical
    'guide-bracket': Rot(Y=90),     # spool-side face (X = 46) down: socket and bolt holes vertical
    'guide-slider': Rot(X=180),     # upside down: bridge top on the bed, saddles, fin and cone rise
}

BED_FACE = {
    'rear-plate': 'outer face (cap-nut thrust face)',
    'front-plate': 'outer face (spool side); the brake leaves rise 28 mm',
    'clamp-nut': 'underside (the keys are flush with it)',
    'clamp-screw': 'handle underside',
    'spindle': 'a hex flat (lying down, layers along the axis)',
    'sleeve': 'backstop face',
    'drum-ring': 'either face',
    'cap-nut': 'end wall',
    'dial-cam': 'lobe end',
    'dial-knob': 'grip face',
    'collar': 'a side flat',
    'thumb-knob': 'base',
    'cone': 'flat face',
    'spool-core': 'flange outer face',
    'spool-cap': 'inner (line) face',
    'crank-arm': 'stand-side face of the arm (hub and handle rise from it)',
    'cam-sleeve': 'spool-side face (web)',
    'guide-rail': 'flat (the bars lie on hex flats)',
    'guide-bracket': 'spool-side face',
    'guide-slider': 'the bridge top (printed upside down)',
}


def print_pose(name: str, shape):
    if name in _POSE:
        shape = _POSE[name] * shape
    box = shape.bounding_box()
    return Pos(-box.center().X, -box.center().Y, -box.min.Z) * shape


def build_part(name: str, p: SpoolerParams):
    return PARTS[name](p)
