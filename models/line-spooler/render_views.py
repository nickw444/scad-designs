"""Regenerate all or selected views (assembly renders and drawings)."""
from __future__ import annotations

import argparse
import importlib

VIEWS = {
    'fill_reel': 'views.assembly.fill_reel',
    'strip_reel': 'views.assembly.strip_reel',
    'shop_spools': 'views.assembly.shop_spools',
    'level_wind': 'views.assembly.level_wind',
    'rear': 'views.assembly.rear',
    'exploded': 'views.assembly.exploded',
    'print_layout': 'views.assembly.print_layout',
    'section': 'views.drawings.section',
    'brake_slice': 'views.drawings.brake_slice',
    'drag_curve': 'views.drawings.drag_curve',
    'lay_pattern': 'views.drawings.lay_pattern',
    'guide': 'views.guide.steps',
}


def render(names):
    for name in names:
        importlib.import_module(VIEWS[name]).render()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('views', nargs='*', choices=list(VIEWS))
    args = parser.parse_args()
    render(args.views or list(VIEWS))
