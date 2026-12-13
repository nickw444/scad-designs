"""Regenerate all or selected views (assembly renders and drawings)."""
from __future__ import annotations

import argparse
import importlib

VIEWS = {
    'closed': 'views.assembly.closed',
    'open': 'views.assembly.open',
    'mechanism': 'views.assembly.mechanism',
    'jaw_tips': 'views.assembly.jaw_tips',
    'exploded': 'views.assembly.exploded',
    'print_layout': 'views.assembly.print_layout',
    'motion_sequence': 'views.drawings.motion_sequence',
    'spring': 'views.drawings.spring',
    'retention': 'views.drawings.retention',
}


def render(names):
    for name in names:
        importlib.import_module(VIEWS[name]).render()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('views', nargs='*', choices=list(VIEWS))
    args = parser.parse_args()
    render(args.views or list(VIEWS))
