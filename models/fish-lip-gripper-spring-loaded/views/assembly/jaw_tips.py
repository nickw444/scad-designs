"""Close-up of the closed jaws: the 6 mm upper jaw and hook that go into the
mouth, over the lower jaw and its ridge."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from views.common import assembly_view


def render():
    assembly_view(__file__, camera=(235, -110, 110), look_at=(138, 0, 4), hide=('bolt',),
                  title='Jaws closed: 6 mm upper jaw and square hook over the lower jaw\'s ridge')


if __name__ == '__main__':
    render()
