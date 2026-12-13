"""The lever: trigger, riser and upper jaw in one piece on the butt pivot.

From the pivot at the butt it runs forward under the handle as the trigger,
rises through the head and comes out over the loop as the upper jaw, which
ends in a square hook. Squeezing the trigger up turns it counter-clockwise:
the upper jaw lifts. A horn above the pivot carries the band post.

Thicknesses (Z):

* the whole lever is the 6 mm mechanism layer, which is also what goes into
  the fish's mouth (the upper jaw);
* the horn under the band is a 2 mm plate with the Ø8 post standing up from it;
* the trigger, where the fingers wrap it, is thickened up through the cover
  layer, wherever its sweep stays clear of the cover.

Printed flat on its frame-side face; the post and the thick trigger stand up.
"""
from __future__ import annotations

from functools import lru_cache
from math import radians, tan

import numpy as np
from build123d import Face, Rot, fillet

from kinematics import horn_post
from params import GripperParams
from shapes import circle, grow, polygon, prism, rounded_polygon, soften


def grip_wave(x0: float, waves: int, edge_y: float, *, depth: float, wavelength: float,
              material_below: bool):
    """Cutter that turns a jaw's aperture edge into a smooth grip wave (see the
    first gripper): troughs on ``edge_y``, tangent to the plain edge."""
    from build123d import Line, Spline, Wire
    a, s, lam = depth / 2, (1 if material_below else -1), wavelength
    xa, xb = x0 - lam / 2, x0 + waves * lam + lam / 2
    xs = np.linspace(xa, xb, (waves + 1) * 12 + 1)
    pts = [(x, edge_y + s * (a - a * np.cos(2 * np.pi * (x - x0) / lam))) for x in xs]
    far = edge_y + s * 30
    return Face(Wire([Spline(*pts), Line(pts[-1], (xb, far)), Line((xb, far), (xa, far)),
                      Line((xa, far), pts[0])]))


def wave_span(x0: float, waves: int, wavelength: float) -> tuple[float, float]:
    return x0, x0 + waves * wavelength


def trigger_top(p: GripperParams, x: float) -> float:
    """Trigger's top edge: sloped so that at the hard stop it lies flat, a
    constant height under the handle (its envelope is a straight line)."""
    return p.trigger_top_rear - (x - 25.0) * tan(radians(p.stop_angle))


def handle_bottom(p: GripperParams) -> float:
    """Handle underside: the trigger's top at the hard stop, plus the gap."""
    a = radians(p.stop_angle)
    return (p.trigger_top_rear * np.cos(a) + 25.0 * np.sin(a)) + p.trigger_gap_open


def hook_bottom(p: GripperParams) -> float:
    return p.aperture_bottom + p.lower_ridge + p.tip_gap


def hub(p: GripperParams):
    return circle(0, 0, p.hub_radius)


def shank(p: GripperParams):
    """Full-thickness stem of the horn, up to just under the band."""
    top = shank_top(p)
    return rounded_polygon([(-6.0, 0.0), (6.0, 0.0), (6.0, top - 1.0), (-6.0, top)], [0, 0, 2.0, 2.0])


def shank_top(p: GripperParams) -> float:
    """1 mm under the band's lower strand."""
    return p.horn_radius - p.post_radius - p.band_width - 1.0


def horn_plate(p: GripperParams):
    """Thin plate under the band, from the shank to the post. 16 mm wide: it
    carries the band's pull in bending. It starts 1 mm above the trigger's
    top edge, so it never thins the trigger's root."""
    r, y0 = p.horn_radius, trigger_top(p, 8.0) + 1.0
    return rounded_polygon([(-8.0, y0), (8.0, y0), (8.0, r + 3.0), (4.0, r + 7.0),
                            (-4.0, r + 7.0), (-8.0, r + 3.0)], [0, 0, 3.0, 3.0, 3.0, 3.0])


def horn_post_disc(p: GripperParams):
    x, y = horn_post(p, 0.0)
    return circle(float(x), float(y), p.post_radius)


def plate_zone(p: GripperParams):
    """Where the lever is only the thin horn plate."""
    return horn_plate(p) - shank(p) - hub(p) - horn_post_disc(p)


def body_outline(p: GripperParams):
    """Trigger, riser, upper jaw and hook as one traced outline.

    Along the trigger's top, up the riser's back, along the upper jaw's top to
    the hook, back under the loop roof, down the riser's front to its foot,
    round the finger hook and back along the trigger's grooved underside."""
    at, tip = p.aperture_top, p.jaw_tip_x
    hb = hook_bottom(p)
    x1 = p.trigger_front_x
    t1 = trigger_top(p, x1)
    foot = t1 - 13.0
    d, g = p.trigger_depth, p.finger_groove_depth
    hook_low = t1 - d - p.finger_hook_drop
    # Underside: straight where the thick trigger ramps down (behind 23 and
    # ahead of 59, so the ramps cut plain flats), finger grooves between.
    base = lambda x, lift=0.0: (x, trigger_top(p, x) - d + lift)
    under = [(base(58.0), 6.0), (base(51.0, g), 14.0), (base(44.0), 14.0), (base(37.0, g), 14.0),
             (base(30.0), 12.0), (base(24.5, g * 0.6), 8.0)]
    pts_r = [((-2.0, trigger_top(p, -2.0)), 0), ((x1 - 4.0, trigger_top(p, x1 - 4.0)), 12.0),
             ((p.head_back_x + 6.0, p.upper_jaw_top), 6.0), ((p.throat_x, p.upper_jaw_top), 40.0),
             ((tip - 4.0, p.upper_tip_top), 4.0), ((tip + 2.0, p.upper_tip_top - 3.0), 3.0),
             ((tip + 1.5, hb + 3.0), 3.0), ((tip - 3.0, hb), 4.0), ((p.hook_back_x, hb), p.hook_corner),
             ((p.hook_back_x, at), 1.0), ((104.0, at), 3.0), ((x1 + 14.0, foot), 4.0),
             ((x1 + 6.0, foot), 3.0), ((x1 + 5.0, hook_low + 2.0), 3.5), ((x1 - 1.0, hook_low), 3.5),
             ((x1 - 4.0, t1 - d), 5.0), *under, ((12.0, trigger_top(p, 12.0) - d + 1.0), 4.0),
             ((3.0, -p.hub_radius + 0.5), 0)]
    face = rounded_polygon([q for q, _ in pts_r], [r for _, r in pts_r])
    wa, _ = wave_span(p.upper_wave_start, p.upper_waves, p.ridge_pitch)
    return face - grip_wave(wa, p.upper_waves, at, depth=p.ridge_height,
                            wavelength=p.ridge_pitch, material_below=False)


def trigger(p: GripperParams):
    """The trigger: the body outline behind the finger hook's front."""
    return body_outline(p) & polygon([(-30, -60), (p.trigger_front_x + 6.0, -60),
                                      (p.trigger_front_x + 6.0, trigger_top(p, p.trigger_front_x) + 1.0),
                                      (-30, 30)])


@lru_cache(maxsize=4)
def lever_outline(p: GripperParams):
    """Plan of the whole lever (all layers), closed pose, bore included."""
    face = body_outline(p) + hub(p) + shank(p) + horn_plate(p) + horn_post_disc(p)
    face = soften(face, 2.5, min_radius=2.0)
    return face - circle(0, 0, p.pivot_pin_radius + p.pivot_clearance)


def lever_parts(p: GripperParams):
    """Simple pieces whose union is the lever's plan (for sweeps)."""
    return [hub(p), shank(p), horn_plate(p), horn_post_disc(p), body_outline(p)]


def thick_face(p: GripperParams):
    """Where the trigger is full thickness, between its ramps (plan)."""
    xa, xb = thick_span(p)
    return trigger(p) & polygon([(xa, -60), (xb, -60), (xb, 60), (xa, 60)])


def thick_span(p: GripperParams) -> tuple[float, float]:
    """X range where the trigger is full thickness (45 deg ramps beyond)."""
    return p.trigger_start_x + 3.0, p.trigger_front_x - 18.0


@lru_cache(maxsize=4)
def lever(p: GripperParams):
    """Solid, closed pose, rounded where hands and fish touch it.

    One full-height prism of the outline is cut by a single keep-solid: the
    6 mm layer everywhere, the trigger full height between two 45 degree
    ramps, the horn a thin plate with its post. Then every exposed edge is
    rounded except the ramps' top edges (already 135 degrees; rounding them
    leaves OCCT corner patches it cannot close). The ramps sit where the
    trigger's top and underside are straight, so they cut plain flats."""
    from build123d import Box, Plane, Polygon, Pos, extrude
    z0, z1, ztop = p.l_bottom, p.l_top, p.top
    rise = ztop - z1
    xa, xb = thick_span(p)

    def at(solid, z):
        return [e for e in solid.edges() if all(abs(v.Z - z) < 0.01 for v in e.vertices())]

    def ramp_top(e):
        return (all(abs(v.Z - ztop) < 0.01 for v in e.vertices())
                and min(abs(e.center().X - xa), abs(e.center().X - xb)) < 0.05)

    # Thick zone: the trigger (below a line just above its top edge) between
    # the ramps, in side view (XZ) a trapezoid.
    trap = extrude(Plane.XZ * Polygon((xa - rise, z1), (xb + rise, z1), (xb, ztop + 0.01),
                                      (xa, ztop + 0.01), align=None), amount=200, both=True)
    trap = trap + Pos((xa + xb) / 2, 0, (z0 - 3 + z1) / 2) * Box(xb - xa + 2 * rise + 2, 400, z1 - z0 + 3)
    slab = Pos(0, 0, (z0 - 3 + z1) / 2) * Box(600, 400, z1 - z0 + 3)
    thin = prism(grow(horn_plate(p), 0.5) - shank(p) - hub(p) - horn_post_disc(p), z0 + p.horn_plate, z1 + 1)
    keep = (slab - thin) + trap
    body = prism(lever_outline(p), z0, ztop) & keep
    if len(body.solids()) != 1:
        raise RuntimeError(f'lever came out as {len(body.solids())} solids')
    not_bore = lambda e: np.hypot(e.center().X, e.center().Y) > p.pivot_pin_radius + 1.0
    try:
        body = fillet([e for e in at(body, z0) if not_bore(e)], 1.0)
    except Exception:  # noqa: BLE001  OCCT raises several types here
        print('  note: lever bottom rounding skipped')
    def ramp_bottom(e):
        return (all(abs(v.Z - z1) < 0.01 for v in e.vertices())
                and min(abs(e.center().X - (xa - rise)), abs(e.center().X - (xb + rise))) < 0.05)

    ramps = [f for f in body.faces() if f.geom_type.name == 'PLANE' and 0.5 < abs(f.normal_at().Z) < 0.9]
    edges = ([e for e in at(body, z1) if not_bore(e) and not ramp_bottom(e)]
             + [e for e in at(body, ztop) if not ramp_top(e)]
             + [e for f in ramps for e in f.edges() if not ramp_top(e) and not ramp_bottom(e)])
    try:
        body = fillet(list({id(e): e for e in edges}.values()), p.jaw_edge_fillet)
    except Exception:  # noqa: BLE001
        print('  note: lever top rounding skipped')
    return body.clean()


def placed(p: GripperParams, deg: float):
    return Rot(Z=deg) * lever(p)
