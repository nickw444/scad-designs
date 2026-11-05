"""Shared: layer-by-layer support map of an exported part in its print pose."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import paths  # noqa: E402,F401
from build import PREFIX  # noqa: E402
from cad_printability import analyse  # noqa: E402
from params import VentParams  # noqa: E402


def support_map(script, part: str, params=None):
    p = params or VentParams()
    stl = paths.build_dir(p) / f'{PREFIX}-{part}.stl'
    if not stl.exists():
        raise FileNotFoundError(f'{stl} missing; run build.py first')
    out = Path(script).with_suffix('.png')
    analyse(stl, png=out)
    print(out)
    return out
