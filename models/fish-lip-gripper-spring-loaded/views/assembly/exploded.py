"""Exploded stack along Z."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(170, -300, 260), explode=22.0, look_at=(70, 0, 40),
                  title='Exploded: frame, lever, TPU band, cover, 4 x M3 x 10 + inserts')


if __name__ == '__main__':
    render()
