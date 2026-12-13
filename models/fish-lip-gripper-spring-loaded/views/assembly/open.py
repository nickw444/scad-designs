"""Trigger squeezed: jaws open."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import GripperParams, assembly_view


def render():
    p = GripperParams()
    assembly_view(__file__, camera=(130, -170, 260), deg=p.open_angle,
                  title=f'Trigger squeezed: upper jaw open {p.open_angle:g} degrees')


if __name__ == '__main__':
    render()
