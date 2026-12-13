"""Part selection and colours for the individual view scripts."""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

import paths  # noqa: E402,F401
from assembly import make_assembly  # noqa: E402
from cad_assembly import Assembly  # noqa: E402
from cad_view_helpers import assembly_view as render_assembly_view  # noqa: E402
from params import GripperParams  # noqa: E402

PALETTE = {
    'frame': '#f0a03c',
    'lid': '#f6c66b',
    'upper-jaw': '#4f9fb8',
    'jaw-hub': '#7b6fc4',
    'jaw-spring': '#2ca02c',
    'thumb-slider': '#d8573f',
    'bolt': '#3a3f45',
    'insert': '#d4a843',
}


def without(assembly: Assembly, *names) -> Assembly:
    return Assembly(tuple(c for c in assembly.components
                          if c.part_name not in names and c.name not in names))


def assembly_view(script: str, *, camera, title, look_at=(-50, 0, 9),
                  params: GripperParams | None = None, hide=(), **kwargs):
    assembly = without(make_assembly(params, **kwargs), *hide)
    return render_assembly_view(script, assembly, camera=camera, look_at=look_at,
                                title=title, palette=PALETTE)
