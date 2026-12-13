"""Stripping a reel: a printed take-up spool keyed to the hex, crank fitted."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(430, -330, 250), look_at=(35, -10, 25), load='printed', crank=True,
                  theta=30.0, title='Stripping a reel: printed take-up spool, crank (or drill) on the stub')


if __name__ == '__main__':
    render()
