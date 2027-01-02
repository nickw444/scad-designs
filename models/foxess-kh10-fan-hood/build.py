"""Export printable STLs in print orientation."""
from build123d import export_stl

import paths
from params import BED
from parts import PARTS, print_pose

if __name__ == '__main__':
    paths.BUILD.mkdir(exist_ok=True)
    for name, (make, qty, _) in PARTS.items():
        s = print_pose(name, make())
        size = s.bounding_box().size
        if not s.is_valid or len(s.solids()) != 1:
            raise ValueError(f'{name}: expected one valid solid, got {len(s.solids())}')
        if max(size.X, size.Y) > BED:
            raise ValueError(f'{name}: {size.X:.1f} x {size.Y:.1f} exceeds the bed')
        export_stl(s, str(paths.BUILD / f'{name}.stl'), tolerance=0.05, angular_tolerance=0.2)
        print(f'{name} x{qty}: {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm, '
              f'{s.volume / 1000:.0f} cm3 each', flush=True)
