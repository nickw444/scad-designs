"""Regenerate the layer-by-layer print support maps (needs build.py exports)."""
from __future__ import annotations
import argparse
import importlib

MAPS = ('louvre_face', 'trim_frame')


def render(names):
    for name in names:
        importlib.import_module(f'views.print.{name}').render()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('maps', nargs='*', choices=MAPS)
    args = parser.parse_args()
    render(args.maps or MAPS)
