"""Project output locations and shared-tool import path."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / 'build'
for _path in (ROOT, ROOT.parents[1] / 'tools'):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
