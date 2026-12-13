"""Export every printable part as an STL in its print orientation.

Override any parameter with ``--set name=value``; non-default parameter sets
export to ``build/custom/<overrides>/``. ``--step`` also writes STEP files.
"""
from __future__ import annotations

import argparse

import paths
from build123d import export_step, export_stl
from params import SpoolerParams
from parts import PARTS, QUANTITY, print_pose

PREFIX = 'line-spooler'
BED = 256.0


def build(p: SpoolerParams, names=None, *, steps=False):
    p.validate()
    out = paths.build_dir(p)
    out.mkdir(parents=True, exist_ok=True)
    for name in names or PARTS:
        shape = print_pose(name, PARTS[name](p))
        if not shape.is_valid or len(shape.solids()) != 1:
            raise ValueError(f'{name}: expected one valid solid, got {len(shape.solids())}')
        box = shape.bounding_box()
        if max(box.size.X, box.size.Y) > BED:
            raise ValueError(f'{name}: {box.size.X:.1f} x {box.size.Y:.1f} mm exceeds the bed')
        stl = out / f'{PREFIX}-{name}.stl'
        export_stl(shape, str(stl), tolerance=0.02, angular_tolerance=0.1)
        if steps:
            (out / 'step').mkdir(exist_ok=True)
            export_step(shape, str(out / 'step' / f'{PREFIX}-{name}.step'))
        print(f'{name} x{QUANTITY[name]}: {box.size.X:.1f} x {box.size.Y:.1f} x {box.size.Z:.1f} mm; '
              f'{shape.volume / 1000:.1f} cm³ -> {stl.relative_to(paths.ROOT)}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parts', nargs='*', help='part names; defaults to all')
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--step', action='store_true', help='also export STEP')
    args = parser.parse_args()
    params = SpoolerParams.from_overrides(args.set)
    unknown = set(args.parts) - set(PARTS)
    if unknown:
        parser.error(f"unknown parts: {', '.join(sorted(unknown))}")
    build(params, args.parts, steps=args.step)
