"""Export the bushing as a bed-oriented STL."""
from build123d import export_stl

from design import BUILD, STL, print_pose


def main():
    part = print_pose()
    if not part.is_valid or len(part.solids()) != 1:
        raise ValueError(f'Expected one valid solid, got {len(part.solids())}')
    BUILD.mkdir(exist_ok=True)
    if not export_stl(part, str(STL), tolerance=0.01, angular_tolerance=0.05):
        raise RuntimeError(f'Could not write {STL}')
    size = part.bounding_box().size
    print(f'{STL.name}: {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm, {part.volume/1000:.1f} cm3')


if __name__ == '__main__':
    main()
