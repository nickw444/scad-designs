"""Support map for the trim-frame STL as printed (face down on the bed)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.print.support_map import support_map  # noqa: E402


def render():
    support_map(__file__, 'trim-frame')


if __name__ == '__main__':
    render()
