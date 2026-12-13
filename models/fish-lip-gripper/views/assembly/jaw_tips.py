"""Close-up of the locked jaws: the slim blade and square hook that go into
the fish's mouth, over the lower jaw that stays under its chin."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(150, -95, 95), look_at=(48, -12, 4), hide=('lid', 'bolt'),
                  title='Jaw tips, locked: 5 mm blade and square hook (lid hidden)')


if __name__ == '__main__':
    render()
