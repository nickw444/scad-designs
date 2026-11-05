"""Part selection and colours for the individual view scripts."""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

import paths  # noqa: E402,F401
from assembly import make_assembly  # noqa: E402
from build123d import Rot  # noqa: E402
from cad_assembly import Assembly, Component  # noqa: E402
from cad_view_helpers import assembly_view as render_assembly_view  # noqa: E402
from params import VentParams  # noqa: E402

PALETTE = {
    'louvre': '#d9dde2',
    'trim': '#6b95c8',
    'bolt': '#3a3f45',
    'insert': '#d4a843',
    'door': '#b98a5e',
}


# Stand the vent upright for viewing: assembly Y (up) -> world Z, and the
# room side (assembly -Z) -> world -Y, which the renderer lights.
UPRIGHT = Rot(Z=180) * Rot(X=90)


def upright(assembly: Assembly) -> Assembly:
    return Assembly(tuple(Component(c.name, c.part_name, UPRIGHT * c.shape)
                          for c in assembly.components))


def assembly_view(script: str, *, camera, title, look_at=(0, 17, 0),
                  params: VentParams | None = None, **kwargs):
    """Cameras are in upright world coordinates: room side is -Y, up is +Z."""
    assembly = upright(make_assembly(params, **kwargs))
    return render_assembly_view(script, assembly, camera=camera, look_at=look_at,
                                title=title, palette=PALETTE)
