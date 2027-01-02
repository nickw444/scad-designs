"""Export every part as a bed-oriented STL."""
from functools import partial

from build123d import Pos, Rot, export_stl

from params import BED, GATE_PADS, BUILD, PHONE_SIDE
from parts import bar_mount, phone_cradle, stem_gate, tablet_cradle, thumb_screw

PARTS = {
    'bar-mount': (bar_mount, Rot(X=180)),         # hooks open upward
    'thumb-screw': (thumb_screw, Rot(X=90)),      # knob down; print two
    'tablet-cradle': (tablet_cradle, Rot()),
    'phone-cradle': (lambda: phone_cradle(PHONE_SIDE), Rot()),
    **{f'stem-gate-{size}': (partial(stem_gate, pad), Rot(X=90))
       for size, pad in GATE_PADS.items()},
}


def print_pose(name):
    make, turn = PARTS[name]
    part = turn * make()
    b = part.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * part


def main():
    BUILD.mkdir(exist_ok=True)
    for name in PARTS:
        part = print_pose(name)
        size = part.bounding_box().size
        if not part.is_valid or len(part.solids()) != 1:
            raise ValueError(f'{name}: expected one valid solid, got {len(part.solids())}')
        if max(size.X, size.Y) > BED:
            raise ValueError(f'{name}: {size} exceeds the bed')
        if not export_stl(part, str(BUILD / f'{name}.stl'), tolerance=0.02, angular_tolerance=0.1):
            raise RuntimeError(f'Could not write {name}')
        print(f'{name}: {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm, {part.volume/1000:.1f} cm3')


if __name__ == '__main__':
    main()
