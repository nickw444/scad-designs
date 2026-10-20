"""The complete, locked three-stage telescopic alternative."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for path in (PROJECT, PROJECT.parents[1] / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cad_view_helpers import assembly_view
from telescopic_assembly import make_assembly
from pear_frame import SEGMENTS


def render():
    return assembly_view(
        __file__, make_assembly(), camera=(550, -650, 680),
        look_at=(0, -500, 0),
        title="Three-stage tapered telescopic handle extended · 0.66 m reach",
        palette={**{f"frame-pear-{i:02d}": "#25344a" for i in range(SEGMENTS)},
                 "telescopic-socket": "#d59254",
                 "telescopic-stage-0": "#ad7041",
                 "telescopic-stage-1": "#c78953",
                 "telescopic-stage-2": "#d7a66e"},
        width=1800, height=950)


if __name__ == "__main__":
    render()
