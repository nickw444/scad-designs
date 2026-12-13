"""Exploded stack along Z."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(150, -330, 260), explode=25.0, look_at=(-50, 0, 45),
                  title='Exploded: frame, slider, jaw hub + TPU strut + beak, lid, 5 x M3 x 10 + inserts')


if __name__ == '__main__':
    render()
