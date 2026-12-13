"""Drive side: drill stub, cap nut, crank and the brake dial."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(-380, -300, 260), look_at=(10, -20, 30), load='printed', crank=True,
                  theta=-40.0, dial=150.0, title='Drive side: 8 mm hex drill stub, crank, brake dial (0-300°)')


if __name__ == '__main__':
    render()
