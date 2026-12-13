"""Exploded along the spindle axis."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(380, -420, 230), look_at=(40, -20, 30), load='printed', crank=True,
                  explode=22.0, hide=('table',), title='Exploded: stand, rotor stack, spool, crank and dial')


if __name__ == '__main__':
    render()
