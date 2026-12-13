"""Part selection and colours for the view scripts."""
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
from params import SpoolerParams  # noqa: E402

PALETTE = {
    'rear-plate': '#3f7fbf',
    'front-plate': '#5b9bd5',
    'clamp-nut': '#2f5f8f',
    'clamp-screw': '#e07b39',
    'spindle': '#c0392b',
    'sleeve': '#e8a33d',
    'drum-ring': '#8e5bb5',
    'cap-nut': '#d4882a',
    'dial-cam': '#2ca58d',
    'dial-knob': '#27ae60',
    'collar': '#e8a33d',
    'thumb-knob': '#27ae60',
    'cone': '#f2c14e',
    'spool-core': '#ef6f6c',
    'spool-cap': '#f59c9a',
    'filler-spool': '#d9d9d9',
    'line': '#6fb7e9',
    'crank-arm': '#e07b39',
    'bolt': '#3a3f45',
    'insert': '#d4a843',
    'table': '#cbb89d',
    'cam-sleeve': '#9b59b6',
    'guide-rail': '#7f8c8d',
    'guide-bracket': '#34495e',
    'guide-slider': '#16a085',
}


def without(assembly: Assembly, *names) -> Assembly:
    return Assembly(tuple(c for c in assembly.components
                          if c.part_name not in names and c.name not in names))


def only(assembly: Assembly, keep) -> Assembly:
    return Assembly(tuple(c for c in assembly.components if c.part_name in keep or c.name in keep))


def assembly_view(script: str, *, camera, title, look_at=(40, 10, 40),
                  params: SpoolerParams | None = None, hide=(), assembly=None, **kwargs):
    assembly = assembly or make_assembly(params, **kwargs)
    assembly = without(assembly, *hide)
    return render_assembly_view(script, assembly, camera=camera, look_at=look_at,
                                title=title, palette=PALETTE)
