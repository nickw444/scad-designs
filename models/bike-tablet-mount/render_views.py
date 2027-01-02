"""Shaded views, tilted as installed: the rider looks along +Y."""
from concurrent.futures import ProcessPoolExecutor
import os

from build123d import Rot

from assembly import gate_tilt, make
from params import GATE_PADS, VIEWS
from cad_assembly import Assembly, Component
from cad_render_shaded import render_assembly

TILT = gate_tilt(GATE_PADS['mid'])
PALETTE = {'bar mount': '#e08a3c', 'stem gate': '#4f9d69', 'thumb screw': '#c9b13b',
           'tablet cradle': '#5b8fc7', 'phone cradle': '#a274c4', 'M3 bolt': '#30363d',
           'tablet': '#59636e', 'phone': '#7d6a5a', 'handlebar': '#9aa2ab', 'stem': '#b9bfc6'}


def tilted(assembly):
    return Assembly(tuple(Component(c.name, c.part_name, Rot(X=TILT) * c.shape)
                          for c in assembly.components))


JOBS = {
    'rider': ({}, (-120, -420, 520), 'Rider view, tablet and phone fitted'),
    'empty': ({'devices': False}, (-160, -380, 480), 'Cradles empty'),
    'side': ({}, (900, 0, 60), f'Side view at {TILT:.0f} degrees'),
    'behind': ({}, (-300, 420, -260), 'From behind and below'),
    'gate-open': ({'devices': False, 'swing': 75}, (-330, -330, -150),
                  'Gate open, hanging from the left screw'),
    'gate-closed': ({'devices': False}, (-330, -330, -150), 'Gate closed under the stem'),
    'cable-side': ({'devices': False}, (900, 60, -40), 'Clear space in front of the bar'),
    'exploded': ({'devices': False, 'bike': False, 'explode': 45}, (-330, -420, 330), 'Exploded'),
}


def render(name):
    options, camera, title = JOBS[name]
    render_assembly(tilted(make(**options)), VIEWS / f'{name}.png', camera=camera,
                    look_at=(0, 60, 30), title=title, palette=PALETTE, width=1300, height=950)


if __name__ == '__main__':
    VIEWS.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=min(len(JOBS), os.cpu_count() or 1)) as pool:
        list(pool.map(render, JOBS))
