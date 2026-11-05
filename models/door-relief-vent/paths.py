"""Project output locations and shared-tool import path."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / 'tools'
BUILD = ROOT / 'build'
REPORTS = BUILD / 'reports'

for _path in (ROOT, TOOLS):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))


def build_dir(params) -> Path:
    """Default parameters export to build/; overrides go to a named subfolder."""
    # door_thickness only places the trim; it never changes the printed parts.
    changed = {k: v for k, v in params.changed().items() if k != 'door_thickness'}
    if not changed:
        return BUILD
    tag = '_'.join(f'{k}-{v:g}' if isinstance(v, float) else f'{k}-{v}'
                   for k, v in sorted(changed.items()))
    return BUILD / 'custom' / tag
