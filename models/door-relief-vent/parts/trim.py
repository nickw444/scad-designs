"""Cupboard-side trim frame: cover flange, locating lip and bolt counterbores.

Built in assembly coordinates. The flange's back face sits on the cupboard
door face at Z = ``door_thickness``; its locating lip telescopes in the louvre
sleeve bore across the supported door range. M3 cap bolts pass through the counterbored ears into heat-set
inserts in the sleeve-end bosses.

When split, the trim seam is staggered from the louvre seam so the long trim
piece bridges, and bolts to, both louvre halves.
"""
from __future__ import annotations

from functools import cache

from build123d import Axis, chamfer

import paths  # noqa: F401
from cad_geometry import cylinder, rectangular_prism, rounded_prism
from fasteners import M3_CLEARANCE_RADIUS, M3_COUNTERBORE_RADIUS
from params import VentParams
from parts.louvre import seam_vgroove_xz

LIP_BOSS_CLEARANCE = 0.5   # radial gap from the lip notch to a sleeve boss
BRIDGE_LAYER = 0.4         # two 0.2 mm layers per bridging step


def counterbored_hole(x, y, z0, z1, depth):
    """Bolt clearance hole, with a head counterbore opening at ``z1`` if ``depth``.

    The trim prints face-down, so a counterbore floor is an overhang. A
    rectangular then square step above it lets each layer bridge between
    supported edges ("sacrificial-free" counterbore bridging). With depth 0
    the cap heads sit on the trim face and the hole is a plain through-hole.
    """
    hole = cylinder(x, y, M3_CLEARANCE_RADIUS, z0 - 1, z1 + 1)
    if depth <= 0:
        return hole
    cb_floor = z1 - depth
    d, cd = 2 * M3_CLEARANCE_RADIUS, 2 * M3_COUNTERBORE_RADIUS
    return (hole + cylinder(x, y, M3_COUNTERBORE_RADIUS, cb_floor, z1 + 1) +
            rectangular_prism(cd, d, cb_floor - BRIDGE_LAYER, cb_floor + 0.01, x, y) +
            rectangular_prism(d, d, cb_floor - 2 * BRIDGE_LAYER, cb_floor + 0.01, x, y))


@cache
def trim_frame_full(p: VentParams):
    fw, fh = p.flange
    z0, z1 = p.door_thickness, p.trim_face_z
    frame = rounded_prism(fw, fh, p.flange_corner_radius, z0, z1)
    frame = chamfer(frame.edges().group_by(Axis.Z)[-1], p.face_edge_chamfer)
    lw, lh = p.lip_outer
    iw, ih = p.lip_inner
    lip_r = max(p.bore_radius - p.lip_clearance, 0.5)
    inner_r = max(lip_r - p.lip_wall, 0.5)
    lip = (rounded_prism(lw, lh, lip_r, z0 - p.lip_height, z0 + 0.5) -
           rounded_prism(iw, ih, inner_r, z0 - p.lip_height - 1, z1 + 1))
    for x, y in p.bolt_positions:
        lip -= cylinder(x, y, p.boss_radius + LIP_BOSS_CLEARANCE,
                        z0 - p.lip_height - 1, z0 + 0.6)
    body = frame - rounded_prism(iw, ih, inner_r, z0 - 1, z1 + 1)
    for x, y in p.bolt_positions:
        body += cylinder(x, y, p.trim_ear_radius, z0, z1)
        if p.trim_pad_depth > 0:            # backs the recessed head; sits in the boss pocket
            body += cylinder(x, y, p.pad_radius, z0 - p.trim_pad_depth, z0 + 0.5)
    body += lip
    for x, y in p.bolt_positions:
        body -= counterbored_hole(x, y, z0 - p.trim_pad_depth, z1, p.bolt_counterbore_depth)
    if p.seam_vgroove > 0:
        for xs in p.trim_split_xs:
            body -= seam_vgroove_xz(xs, z1, p.seam_vgroove, facing=+1)
    return body


def trim_piece_bounds(p: VentParams) -> list[tuple[float, float]]:
    edges = [-1e4, *p.trim_split_xs, 1e4]
    return list(zip(edges, edges[1:]))


@cache
def trim_frame_pieces(p: VentParams) -> tuple:
    """Each connected solid between seams; a centre section is two bars."""
    full = trim_frame_full(p)
    pieces = []
    for lo, hi in trim_piece_bounds(p):
        cut = full & rectangular_prism(hi - lo, 4000, -200, 400, cx=(lo + hi) / 2)
        pieces.extend(cut.solids())
    key = lambda s: (round(s.center().X, 1), round(s.center().Y, 1))  # noqa: E731
    return tuple(sorted(pieces, key=key))
