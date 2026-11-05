"""Room-side louvre face: cover flange, through-door sleeve and blades.

Built in assembly coordinates (see ``params.py``). The flange's back face
sits on the room-side door face at Z = 0 and the sleeve runs through the cut
to ``sleeve_end_z`` (set by the thinnest supported door). Insert bosses at the
sleeve end receive the trim bolts; a clearance hole below each insert takes
the extra bolt length on thinner doors.

When the flange is wider than the print bed the part is split at a centre
mullion. The right half carries vertical tongues that slide in Z into
grooves in the left half, so the halves can be fitted through the door cut
one at a time.
"""
from __future__ import annotations

from functools import cache
from math import cos, pi, radians, sin

from build123d import Axis, Part, Plane, Polygon, Pos, chamfer, extrude, mirror

import paths  # noqa: F401  (adds tools/ to sys.path)
from cad_geometry import cone, cylinder, rectangular_prism, rounded_prism
from fasteners import M3_CLEARANCE_RADIUS
from params import VentParams

BIG = 2000.0


def _bore_prism(p: VentParams, z0: float, z1: float, grow: float = 0.0):
    w, h = p.bore
    return rounded_prism(w + 2 * grow, h + 2 * grow,
                         max(p.bore_radius + grow, 0.5), z0, z1)


def _yz_prism(points, half_length=BIG):
    """Polygon in (Y, Z) extruded symmetrically along X."""
    return extrude(Plane.YZ * Polygon(*points, align=None),
                   amount=half_length, both=True)


def _xz_prism(points, half_length=BIG):
    """Polygon in (X, Z) extruded symmetrically along Y."""
    return extrude(Plane.XZ * Polygon(*points, align=None),
                   amount=half_length, both=True)


def blades(p: VentParams):
    """Inclined blades rising toward the cupboard, recessed ``blade_inset`` behind
    the room face; they block level and downward sight."""
    _, bh = p.bore
    z0, z1 = p.blade_start_z, p.blade_end_z
    t, rise, pitch = p.blade_horizontal_thickness, p.blade_rise, p.louvre_pitch
    # Start low enough that the first blade's shadow covers the bottom wall.
    y = -bh / 2 - rise - t
    solids = []
    # Recessed blades start in mid-air: each one's flat front is a bridge of
    # the full blade thickness, anchored on the guard bars (or bore wall) at
    # both ends. Slicers lay it as straight lines across the bay.
    while y < bh / 2:
        if p.louvre_edge == 'round':
            outline = _stadium(y, z0, p)
        else:
            outline = [(y, z0 - 0.01), (y + t, z0 - 0.01), (y + t + rise, z1), (y + rise, z1)]
        solids.append(_yz_prism(outline, half_length=p.bore[0] / 2 + 1))
        # A blade ending just short of the top wall leaves a thin wedge slit at
        # the face (no useful airflow; prints as a groove): fill it flat.
        slit = bh / 2 - (y + t)
        if 0 < slit < p.min_face_slit:
            reach = (bh / 2 - (y + t / 2)) / (rise / (z1 - z0))
            solids.append(_yz_prism([(y + t / 2, z0 - 0.01), (bh / 2 + 0.06, z0 - 0.01),
                                     (bh / 2 + 0.06, z0 + reach)],
                                    half_length=p.bore[0] / 2 + 1))
        y += pitch
    result = Part(children=solids) & _bore_prism(p, z0, z1, grow=0.05)
    return result if p.louvre_angle > 0 else mirror(result, about=Plane.XZ)


def _stadium(y: float, z0: float, p: VentParams, segments: int = 10):
    """Blade with semicircular ends, on the same axis as the square blade.

    Matches aero.Blade.inside: the axis starts mid-thickness at the face and
    runs at the louvre angle; the end caps are the blade thickness across.
    """
    a = radians(abs(p.louvre_angle))
    t, th = p.louvre_blade_thickness, p.blade_horizontal_thickness
    length = p.blade_depth / cos(a)
    ay, az = sin(a), cos(a)                    # along the blade
    ny, nz = cos(a), -sin(a)                   # across the blade
    y0, r = y + th / 2, t / 2
    c0 = (y0 + r * ay, z0 + r * az)
    c1 = (y0 + (length - r) * ay, z0 + (length - r) * az)
    pts = []
    for centre, start, sweep in ((c1, -pi / 2, pi), (c0, pi / 2, pi)):
        for i in range(segments + 1):
            ang = start + sweep * i / segments
            # Unit circle in (along, across) coordinates mapped to (y, z).
            u, v = cos(ang), sin(ang)
            pts.append((centre[0] + r * (u * ay - v * ny), centre[1] + r * (u * az - v * nz)))
    return pts


def _boss_support_wedge(p: VentParams, side: str):
    """Region a wall boss may occupy: a 45 degree ramp so it prints face-down.

    ``d`` is depth from the sleeve outer face into the bore. The boss grows
    out of the bore wall from the room-side door face (Z = 0).
    """
    ow, oh = p.sleeve_outer
    w, end, zs = p.sleeve_wall, p.sleeve_end_z, 0.0
    dz = [(-1, zs - w - 1), (40, zs + 40 - w), (40, end + 1), (-1, end + 1)]
    if side in ('top', 'bottom'):
        edge = oh / 2
        sign = -1 if side == 'top' else 1
        return _yz_prism([(sign * d + (edge if side == 'top' else -edge), z)
                          for d, z in dz])
    edge = ow / 2
    sign = -1 if side == 'right' else 1
    return _xz_prism([(sign * d + (edge if side == 'right' else -edge), z)
                      for d, z in dz])


def _wall_side(p: VentParams, x: float, y: float) -> str:
    ow, oh = p.sleeve_outer
    if abs(abs(y) - (oh / 2 - p.boss_inset)) < 1e-6:
        return 'top' if y > 0 else 'bottom'
    return 'right' if x > 0 else 'left'


def bosses(p: VentParams):
    groups: dict[str, list] = {}
    for x, y in p.bolt_positions:
        groups.setdefault(_wall_side(p, x, y), []).append(
            cylinder(x, y, p.boss_radius, -p.sleeve_wall - 1, p.sleeve_end_z))
    parts = [Part(children=cyls) & _boss_support_wedge(p, side)
             for side, cyls in groups.items()]
    return Part(children=parts)


def seam_vgroove_xz(x: float, face_z: float, depth: float, *, facing: int):
    """Triangular decorative groove on a face; ``facing`` -1 = face toward -Z."""
    zf = face_z + facing * 0.01
    return _xz_prism([(x - depth, zf), (x + depth, zf), (x, face_z - facing * depth)])


def rib_positions(p: VentParams) -> tuple[float, ...]:
    _, bh = p.bore
    return (-bh / 4, bh / 4)


@cache
def louvre_face_full(p: VentParams):
    fw, fh = p.flange
    flange = rounded_prism(fw, fh, p.flange_corner_radius, p.face_z, 0)
    flange = chamfer(flange.edges().group_by(Axis.Z)[0], p.face_edge_chamfer)
    ow, oh = p.sleeve_outer
    sleeve = rounded_prism(ow, oh, p.sleeve_outer_radius, p.face_z + 1, p.sleeve_end_z)
    body = (flange + sleeve) - _bore_prism(p, p.face_z - 1, p.sleeve_end_z + 1)
    body += blades(p)
    _, bh = p.bore
    for mx in p.mullion_xs:
        body += rectangular_prism(p.mullion_width_at(mx), bh + 0.4, p.face_z,
                                  p.blade_end_z, cx=mx)
        if p.mullion_tail_effective > 0:
            # Seam-mullion tail for the tongue/groove, stopped short of the
            # walls so it clears the trim lip that runs along them.
            body += rectangular_prism(p.mullion_width_at(mx), p.mullion_tail_height,
                                      p.blade_end_z - 0.01, p.mullion_end_z, cx=mx)
    body += bosses(p)
    for x, y in p.bolt_positions:
        if p.trim_pad_depth > 0:            # pocket for the trim's bolt pad
            body -= cylinder(x, y, p.pad_radius + p.bolt_pad_clearance,
                             p.boss_top_z, p.sleeve_end_z + 1)
        top = p.boss_top_z
        body -= cylinder(x, y, p.thread_zone_radius, top - p.thread_zone_depth, top + 0.01)
        if p.fixing == 'tap' and p.tap_chamfer > 0:    # lead-in for the self-tapping bolt
            r = p.thread_zone_radius
            body -= cone(x, y, r, r + p.tap_chamfer, top - p.tap_chamfer, p.tap_chamfer + 0.01)
        body -= cylinder(x, y, M3_CLEARANCE_RADIUS, top - p.bolt_hole_depth,
                         top - p.thread_zone_depth + 0.01)
    if p.is_split and p.seam_vgroove > 0:
        body -= seam_vgroove_xz(0.0, p.face_z, p.seam_vgroove, facing=-1)
    return body


def _half_space(x_split: float, side: int, z0=-200.0, z1=400.0):
    return rectangular_prism(BIG, BIG, z0, z1, cx=x_split + side * BIG / 2)


def _rib(p: VentParams, y: float, grow: float = 0.0):
    """Vertical tongue on the mullion seam, open at the face end only.

    The groove (``grow`` > 0) has a 45 degree ramped roof so it prints
    face-down without support and blocks sight through its clearance. The
    tongue stops 1 mm short of that roof with a matching ramp.
    """
    depth = p.rib_depth + grow
    roof = p.mullion_end_z - p.rib_depth - 2.0 - (0 if grow else 1.0)
    bottom = p.face_z - (1.0 if grow else 0.0)
    profile = [(-depth, bottom), (0, bottom), (0, roof + depth), (-depth, roof)]
    return Pos(0, y, 0) * _xz_prism(profile, half_length=p.rib_width / 2 + grow)


@cache
def louvre_face_left(p: VentParams):
    part = louvre_face_full(p) & _half_space(0.0, -1)
    for y in rib_positions(p):
        part -= _rib(p, y, grow=p.rib_clearance)
    return part


@cache
def louvre_face_right(p: VentParams):
    part = louvre_face_full(p) & _half_space(0.0, +1)
    for y in rib_positions(p):
        part += _rib(p, y)
    return part
