"""Lid removed: the cam slot, pin, slider channel and detent, half-way through the stroke."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kinematics import stroke
from params import GripperParams
from views.common import assembly_view


def render():
    s0, s1 = stroke(GripperParams())
    assembly_view(__file__, camera=(-50, -60, 400), s=0.5 * (s0 + s1), hide=('lid', 'bolt'),
                  title='Lid removed, mid-stroke: cam pin in the hub slot, TPU strut behind the pivot')


if __name__ == '__main__':
    render()
