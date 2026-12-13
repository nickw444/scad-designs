"""Fully open gripper, lid side, three-quarter view."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kinematics import stroke
from params import GripperParams
from views.common import assembly_view


def render():
    s_open = stroke(GripperParams())[0]
    assembly_view(__file__, camera=(60, -260, 330), s=s_open,
                  title='Open: thumb slide back, 50 degree jaw opening')


if __name__ == '__main__':
    render()
