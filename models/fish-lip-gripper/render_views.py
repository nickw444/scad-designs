"""Regenerate all or selected views (assembly renders and drawings).

Run ``build.py`` first only if you also want the print-check maps; the views
themselves build the parts directly.
"""
from __future__ import annotations

import argparse
import importlib

VIEWS = {
    'locked': 'views.assembly.locked',
    'open': 'views.assembly.open',
    'mechanism': 'views.assembly.mechanism',
    'jaw_tips': 'views.assembly.jaw_tips',
    'exploded': 'views.assembly.exploded',
    'print_layout': 'views.assembly.print_layout',
    'motion_sequence': 'views.drawings.motion_sequence',
    'cam_law': 'views.drawings.cam_law',
    'flex_beak': 'views.drawings.flex_beak',
    'retention': 'views.drawings.retention',
    'mouth_fit': 'views.drawings.mouth_fit',
    'layer_stack': 'views.drawings.layer_stack',
}


def render(names):
    for name in names:
        importlib.import_module(VIEWS[name]).render()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('views', nargs='*', choices=list(VIEWS))
    args = parser.parse_args()
    render(args.views or list(VIEWS))
