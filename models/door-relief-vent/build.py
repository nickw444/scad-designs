"""Export printable STLs (face-down print orientation); optionally STEP.

Override any parameter with ``--set name=value``; non-default parameter sets
export to ``build/custom/<overrides>/``.
"""
from __future__ import annotations

import argparse

import paths
from build123d import export_step, export_stl
from params import VentParams
from parts import part_builders, print_pose

PREFIX = 'door-vent'


def build(p: VentParams, names=None, *, steps=False):
    out = paths.build_dir(p)
    out.mkdir(parents=True, exist_ok=True)
    builders = part_builders(p)
    for name in names or builders:
        family, make = builders[name]
        print(f'Building {name}...', flush=True)
        shape = print_pose(family, make(), p)
        if not shape.is_valid or len(shape.solids()) != 1:
            raise ValueError(f'{name}: expected one valid solid, got {len(shape.solids())}')
        box = shape.bounding_box()
        if max(box.size.X, box.size.Y) > p.usable_bed + 1e-3:
            raise ValueError(f'{name}: {box.size.X:.1f} x {box.size.Y:.1f} mm '
                             f'exceeds the {p.usable_bed:g} mm usable print bed')
        stl = out / f'{PREFIX}-{name}.stl'
        export_stl(shape, str(stl), tolerance=0.05, angular_tolerance=0.2)
        if steps:
            (out / 'step').mkdir(exist_ok=True)
            export_step(shape, str(out / 'step' / f'{PREFIX}-{name}.step'))
        print(f'{name}: {box.size.X:.2f} x {box.size.Y:.2f} x {box.size.Z:.2f} mm; '
              f'{shape.volume / 1000:.1f} cm³ -> {stl.relative_to(paths.ROOT)}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parts', nargs='*', help='part names; defaults to all')
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE',
                        help='override a VentParams value, e.g. door_thickness=40')
    parser.add_argument('--step', action='store_true', help='also export STEP')
    args = parser.parse_args()
    params = VentParams.from_overrides(args.set)
    unknown = set(args.parts) - set(part_builders(params))
    if unknown:
        parser.error(f"unknown parts: {', '.join(sorted(unknown))}")
    build(params, args.parts, steps=args.step)
