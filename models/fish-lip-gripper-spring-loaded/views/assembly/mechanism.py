"""Cover removed: lever, band and frame."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(70, -40, 320), hide=('cover', 'bolt'),
                  title='Cover removed: the lever on its butt pivot and the TPU band in the handle')


if __name__ == '__main__':
    render()
