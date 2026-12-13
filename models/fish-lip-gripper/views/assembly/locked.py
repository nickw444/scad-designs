"""Locked (closed) gripper, lid side, three-quarter view."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(60, -260, 330), title='Locked: jaws closed, thumb slide forward')


if __name__ == '__main__':
    render()
