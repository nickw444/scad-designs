"""Shared loading and styling for the CFD flow views (fields from aero.py --bore)."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

import paths  # noqa: E402
import aero  # noqa: E402
from params import VentParams  # noqa: E402

SURFACE, INK, INK2, MUTED, SOLID = '#fcfcfb', '#0b0b0b', '#52514e', '#898781', '#c3c2b7'


def study_rows() -> dict:
    path = paths.REPORTS / 'aero-bore-study.json'
    rows = json.loads(path.read_text()) if path.exists() else []
    return {r['name']: r for r in rows if 'system' in r}


def load(name: str):
    """(speed m/s masked to fluid, ux, uy in m/s, solid, dx) or None if not run."""
    path = aero.FLOW_FIELDS / f'{aero.field_slug(name)}.npz'
    if not path.exists():
        return None
    d = np.load(path)
    scale = aero.bore_velocity(VentParams()) / float(d['u_lattice'])
    ux, uy = d['ux'] * scale, d['uy'] * scale
    solid = d['solid']
    speed = np.ma.masked_where(solid, np.hypot(ux, uy))
    return speed, ux, uy, solid, float(d['dx'])


def label(row: dict) -> str:
    edge = 'round' if row['edge'] == 'round' else 'square'
    return f"{abs(row['angle_deg']):g}° {edge}, {row['pitch_mm']:g} mm pitch"


def style(ax):
    ax.set_facecolor(SOLID)
    ax.tick_params(colors=MUTED, length=0, labelsize=8)
    for side in ax.spines.values():
        side.set_visible(False)
