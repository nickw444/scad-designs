"""Filling a reel: a commercial filler spool between the two cones, drag dial set."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(430, -330, 250), look_at=(45, -10, 25), load='commercial', crank=False,
                  dial=180.0, title='Filling a reel: filler spool on the cones, brake dial set')


if __name__ == '__main__':
    render()
