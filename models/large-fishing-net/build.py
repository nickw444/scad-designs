"""Export printable individual parts from the large landing-net design."""

import argparse
from pathlib import Path

from build123d import export_stl
from design import BUILD_LIMIT, all_part_names, make_part, print_oriented
from telescopic import STAGE_COUNT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="*", help="part names; defaults to all")
    args = parser.parse_args()
    names = args.parts or all_part_names()
    unknown = set(names) - set(all_part_names())
    if unknown:
        parser.error(f"unknown parts: {', '.join(sorted(unknown))}")
    target = Path(__file__).parent / "build"
    target.mkdir(exist_ok=True)
    for name in names:
        print(f"Building {name}...", flush=True)
        part = print_oriented(name, make_part(name))
        expected_solids = (STAGE_COUNT if name == "telescopic-handle" else
                           2 if name in ("telescopic-taper-coupon",
                                         "net-hex-wall-pair") else 1)
        if not part.is_valid or len(part.solids()) != expected_solids:
            raise ValueError(f"{name}: expected {expected_solids} valid solids")
        size = part.bounding_box().size
        spans = (size.X, size.Y, size.Z)
        if any(d > BUILD_LIMIT for d in spans):
            raise ValueError(f"{name}: exceeds {BUILD_LIMIT} mm build envelope: {spans}")
        fine = name.startswith(("net-hex-", "slot-", "telescopic-"))
        export_stl(part, str(target / f"{name}.stl"),
                   tolerance=0.025 if fine else 0.07,
                   angular_tolerance=0.07 if fine else 0.15)
        print(f"  {spans[0]:.1f} x {spans[1]:.1f} x {spans[2]:.1f} mm; "
              f"{len(part.solids())} solid(s)",
              flush=True)


if __name__ == "__main__":
    main()
