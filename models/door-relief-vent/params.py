"""Parametric dimensions for the door relief vent.

Assembly coordinates: X is the cutout width, Y is the cutout height (up when
installed) and Z runs through the door. Z = 0 is the room-side door face and
Z = ``door_thickness`` is the cupboard-side face. All values are millimetres.

One print fits every door from ``door_thickness_min`` to ``door_thickness_max``:
the louvre sleeve is sized for the thinnest door, the trim lip telescopes in
the sleeve bore, and the bolts take up the difference past the inserts.
``door_thickness`` is only where the trim is placed for views and checks; it
does not change the printed parts.

Every builder takes a ``VentParams``. Override values from the command line
with ``--set door_thickness=40 --set cutout_width=250``.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, replace
from functools import cached_property
from math import ceil, cos, radians, sin, sqrt, tan

from fasteners import (M3_COUNTERBORE_DEPTH, M3_COUNTERBORE_RADIUS, M3_INSERT_LENGTH,
                       M3_INSERT_PILOT_RADIUS, M3_UNDER_HEAD_MIN)


@dataclass(frozen=True)
class VentParams:
    # Door and cutout -------------------------------------------------------
    # One of a pair (one per 400 mm cupboard door) feeding a Fanco Quiet 150 on
    # low speed. 233 mm is the widest cutout whose flange fits a 255 mm bed in
    # one piece; 100 mm tall is the knee of the airflow curve (airflow.py).
    cutout_width: float = 233.0
    cutout_height: float = 100.0
    vents_in_parallel: float = 2        # identical vents sharing the fan's flow
    # Largest corner radius the cut may have (10 mm drilled corners = 5 mm).
    # The sleeve uses this radius, so square-cut corners also clear.
    cutout_corner_radius: float = 5.0
    door_thickness_min: float = 33.0    # supported door range (one print)
    door_thickness_max: float = 45.0
    door_thickness: float = 35.0        # installed door for views/checks only
    cut_clearance: float = 1.0          # per side, sleeve to cut edge

    # Flanges ---------------------------------------------------------------
    flange_overlap: float = 10.0        # flange beyond the cut edge, per side
    flange_corner_radius: float = 6.0
    face_flange_thickness: float = 3.0  # room side, carries the louvres
    trim_flange_thickness: float = 3.0  # cupboard side
    # Cap-head recess in the trim face (Sonos joint: Ø5.8 x 4.0, head 1 mm
    # below the face, 2 mm of material under it). Where the flange is thinner
    # than recess + 2 mm, a pad behind each bolt makes up the difference; it
    # sits in a matching pocket in the top of the louvre's insert boss. 0
    # seats the heads on the face instead.
    bolt_counterbore_depth: float = M3_COUNTERBORE_DEPTH
    bolt_pad_clearance: float = 0.5     # radial, pad to its boss pocket
    face_edge_chamfer: float = 1.0      # 45 degrees on both flanges' outer edges, prints on the bed

    # Sleeve through the door -----------------------------------------------
    sleeve_wall: float = 2.4
    # On the thinnest door the sleeve still stops this far short of the
    # cupboard face, so the bolts always clamp the flanges onto the door.
    min_clamp_gap: float = 0.8

    # Trim locating lip, plugs into the sleeve bore ---------------------------
    lip_engagement: float = 4.0         # minimum overlap with the sleeve (thickest door)
    lip_wall: float = 2.0
    lip_clearance: float = 0.3          # per side, lip to bore

    # Louvre blades -------------------------------------------------------------
    # Blades chosen by the 2D CFD study in aero.py (aero-bore-study.json):
    # 25 degrees, round ends, 7.7 mm pitch halves the louvre loss of 30/square/10.
    louvre_pitch: float = 7.7
    louvre_blade_thickness: float = 1.2   # three 0.4 mm lines
    # From the door normal. Positive: slots rise toward the cupboard, hiding the
    # interior from a viewer looking down (vent low in the door). Negative
    # flips them for a vent above eye level. |angle| <= 45 prints unsupported.
    louvre_angle: float = 25.0
    louvre_sight_overlap: float = 0.5   # projected blade overlap, blocks line of sight
    louvre_edge: str = 'round'          # 'square' or 'round' (semicircular blade ends)
    max_bay_width: float = 150.0        # blade span between mullions
    # Optional kick protection, off by default (blades flush, maximum airflow).
    # To enable: recess the blades blade_inset behind the face (thicken
    # face_flange_thickness by the same amount) and set kick_toe_radius; guard
    # bars are then spaced so a toe of that radius stops kick_margin short of
    # the blades. e.g. blade_inset=5 face_flange_thickness=10 kick_toe_radius=40.
    blade_inset: float = 0.0
    kick_toe_radius: float = 0.0
    kick_margin: float = 1.0
    mullion_width: float = 10.0         # seam mullion of a split vent (carries the tongue)
    support_mullion_width: float = 4.0  # stiffening mullions / guard bars
    mullion_tail: float = 4.0           # split vents: seam mullion continues past the blades

    # Fixings -------------------------------------------------------------------
    # One-piece vents: a bolt near each corner, plus infill where corners are
    # further apart than this (default: centre of each long side, 6 bolts). Split vents: an even count per long wall
    # plus one per short wall, so each half has three (6 for 300 x 150).
    max_bolt_spacing: float = 110.0
    corner_bolt_inset: float = 8.0      # corner boss centre from the bore end
    min_seam_stagger: float = 30.0      # trim seam distance from the louvre seam
    boss_radius: float = 4.0            # 2 mm wall around the Ø4 insert pilot
    boss_inset: float = 4.0             # boss centre from the sleeve outer face
    bolt_length: float = 20.0           # M3 cap bolt, under head
    # Fixing in the louvre bosses: 'tap' = the M3 bolt cuts its own thread in
    # a printed pilot; 'insert' = brass heat-set inserts.
    fixing: str = 'tap'
    tap_hole_diameter: float = 2.5      # M3 self-tapping pilot in printed PETG
    tap_length: float = 8.0             # threaded zone; Ø3.3 clearance below it
    tap_chamfer: float = 0.5            # lead-in at the boss top
    min_thread_engagement: float = 5.0  # at the thickest door (plastic: ~1.7 x diameter)
    # Blade-to-wall slits narrower than this at the face are filled flat: they
    # pass no useful air and print as a groove across the face.
    min_face_slit: float = 2.0
    trim_ear_radius: float = 4.6        # trim material around each bolt

    # Printing / splitting ------------------------------------------------------
    print_bed: float = 255.0
    bed_margin: float = 1.0             # per side, kept clear on the bed
    split: str = 'auto'                 # 'auto', 'always' or 'never'
    seam_vgroove: float = 0.8           # decorative V on the face at each seam
    rib_width: float = 4.0              # sliding tongue between louvre halves
    rib_depth: float = 2.0
    rib_clearance: float = 0.25

    # ---------------------------------------------------------------------------
    def __post_init__(self):
        if self.fixing not in ('tap', 'insert'):
            raise ValueError("fixing must be 'tap' or 'insert'")
        if self.louvre_edge not in ('square', 'round'):
            raise ValueError("louvre_edge must be 'square' or 'round'")
        if self.split not in ('auto', 'always', 'never'):
            raise ValueError("split must be 'auto', 'always' or 'never'")
        if not 0 < abs(self.louvre_angle) <= 45:
            raise ValueError('louvre_angle must be in (0, 45] to print without supports')
        if self.kick_guarded and self.blade_inset <= self.kick_margin:
            raise ValueError('kick guard needs blade_inset greater than kick_margin')
        if self.bolt_counterbore_depth > 0 and self.pad_radius < M3_COUNTERBORE_RADIUS + 0.8:
            raise ValueError('bolt pad too small around the head recess; raise boss_inset')
        if self.lip_engagement < 1.0:
            raise ValueError('lip_engagement must be at least 1 mm')
        lo, hi = self.door_thickness_min, self.door_thickness_max
        if not lo <= self.door_thickness <= hi:
            raise ValueError(f'door_thickness {self.door_thickness:g} is outside the '
                             f'supported range {lo:g}-{hi:g} mm')
        if self.penetration_at(hi) < self.min_thread_engagement:
            raise ValueError(
                f'M3 x {self.bolt_length:g} bolts support at most a '
                f'{self.max_door_range:.1f} mm door range; {lo:g}-{hi:g} mm needs '
                f'{self.bolt_length + (hi - lo) - self.max_door_range:.1f} mm bolts')
        if lo - self.lip_height < self.blade_end_z + 1.0:
            raise ValueError('door range too wide: on the thinnest door the trim lip '
                             'would reach the louvre blades')
        if self.sleeve_end_z < self.blade_end_z + self.mullion_tail_effective + 2:
            raise ValueError('door too thin for the louvre depth; reduce louvre_pitch')

    @classmethod
    def from_overrides(cls, items: list[str] | None) -> 'VentParams':
        """Parse ``key=value`` strings into a parameter set."""
        types = {f.name: f.type for f in fields(cls)}
        values = {}
        for item in items or ():
            key, _, raw = item.partition('=')
            key = key.strip().replace('-', '_')
            if key not in types or not raw:
                raise ValueError(f'unknown or empty parameter: {item!r}')
            values[key] = raw if types[key] == 'str' else float(raw)
        return cls(**values)

    def with_(self, **changes) -> 'VentParams':
        return replace(self, **changes)

    def changed(self) -> dict[str, object]:
        default = VentParams()
        return {f.name: getattr(self, f.name) for f in fields(self)
                if getattr(self, f.name) != getattr(default, f.name)}

    # Derived sizes -------------------------------------------------------------
    @property
    def sleeve_outer(self) -> tuple[float, float]:
        c = 2 * self.cut_clearance
        return self.cutout_width - c, self.cutout_height - c

    @property
    def sleeve_outer_radius(self) -> float:
        return max(self.cutout_corner_radius, self.sleeve_wall + 1.0)

    @property
    def bore(self) -> tuple[float, float]:
        w, h = self.sleeve_outer
        return w - 2 * self.sleeve_wall, h - 2 * self.sleeve_wall

    @property
    def bore_radius(self) -> float:
        return self.sleeve_outer_radius - self.sleeve_wall

    @property
    def flange(self) -> tuple[float, float]:
        o = 2 * self.flange_overlap
        return self.cutout_width + o, self.cutout_height + o

    @property
    def face_z(self) -> float:
        """Room-facing surface of the louvre flange."""
        return -self.face_flange_thickness

    @property
    def sleeve_end_z(self) -> float:
        return self.door_thickness_min - self.min_clamp_gap

    @property
    def clamp_gap(self) -> float:
        """Sleeve end to cupboard door face on the installed door."""
        return self.door_thickness - self.sleeve_end_z

    @property
    def trim_face_z(self) -> float:
        return self.door_thickness + self.trim_flange_thickness

    @property
    def lip_height(self) -> float:
        """Long enough to overlap the sleeve on the thickest door."""
        return self.door_thickness_max - self.sleeve_end_z + self.lip_engagement

    @property
    def lip_outer(self) -> tuple[float, float]:
        w, h = self.bore
        c = 2 * self.lip_clearance
        return w - c, h - c

    @property
    def lip_inner(self) -> tuple[float, float]:
        w, h = self.lip_outer
        return w - 2 * self.lip_wall, h - 2 * self.lip_wall

    # Louvres ---------------------------------------------------------------------
    @property
    def blade_horizontal_thickness(self) -> float:
        return self.louvre_blade_thickness / cos(radians(abs(self.louvre_angle)))

    @property
    def blade_depth(self) -> float:
        """Blade depth (Z) so neighbouring blades overlap by the sight overlap."""
        return ((self.louvre_pitch + self.louvre_sight_overlap - self.blade_shadow_ends)
                / tan(radians(abs(self.louvre_angle))))

    @property
    def blade_shadow_ends(self) -> float:
        """Head-on shadow width a blade adds beyond its axial rise.

        Square ends: the horizontal thickness. Round ends lose their corners,
        so the blade must be deeper for the same sight overlap.
        """
        if self.louvre_edge == 'round':
            return self.louvre_blade_thickness * (1 - sin(radians(abs(self.louvre_angle))))
        return self.blade_horizontal_thickness

    @property
    def blade_rise(self) -> float:
        return self.blade_depth * tan(radians(abs(self.louvre_angle)))

    @property
    def blade_start_z(self) -> float:
        return self.face_z + self.blade_inset

    @property
    def blade_end_z(self) -> float:
        return self.blade_start_z + self.blade_depth

    @property
    def blade_normal_gap(self) -> float:
        """Clear airflow gap measured normal to the blades."""
        return self.louvre_pitch * cos(radians(abs(self.louvre_angle))) - self.louvre_blade_thickness

    @property
    def mullion_end_z(self) -> float:
        return self.blade_end_z + self.mullion_tail_effective

    @property
    def mullion_tail_height(self) -> float:
        """Tail height: clear of the trim lip band along the bore walls."""
        return self.bore[1] - 2 * (self.lip_clearance + self.lip_wall + 1.0)

    @property
    def mullion_tail_effective(self) -> float:
        """Only a split vent's seam mullion needs the tail (it holds the tongue)."""
        return self.mullion_tail if self.is_split else 0.0

    # Splitting ---------------------------------------------------------------------
    @property
    def is_split(self) -> bool:
        if self.split == 'auto':
            return max(self.flange) > self.usable_bed
        return self.split == 'always'

    @property
    def usable_bed(self) -> float:
        return self.print_bed - 2 * self.bed_margin

    def mullion_width_at(self, x: float) -> float:
        return self.mullion_width if self.is_split and abs(x) < 1e-6 else self.support_mullion_width

    @property
    def mullion_total_width(self) -> float:
        return sum(self.mullion_width_at(x) for x in self.mullion_xs)

    @cached_property
    def mullion_xs(self) -> tuple[float, ...]:
        w = self.bore[0]
        bays = max(1, ceil(w / self.max_bay_width))
        while (self.kick_guarded and self.toe_penetration(self._widest_bay(w, bays)) >
               self.blade_inset - self.kick_margin):
            bays += 1
            if bays > 40:
                raise ValueError('cannot space guard bars to keep a toe off the blades')
        if self.is_split and bays % 2:
            bays += 1
        bar = self.support_mullion_width
        clear = self._widest_bay(w, bays)
        # Equal clear bays; symmetric, so an even bay count puts a bar on X = 0.
        return tuple(round(-w / 2 + k * clear + (k - 0.5) * bar, 6) for k in range(1, bays))

    @property
    def kick_guarded(self) -> bool:
        return self.kick_toe_radius > 0

    def _widest_bay(self, w: float, bays: int) -> float:
        return (w - (bays - 1) * self.support_mullion_width) / bays

    @property
    def bay_widths(self) -> list[float]:
        """Clear blade spans between walls and guard bars."""
        w = self.bore[0]
        edges = [-w / 2]
        for x in self.mullion_xs:
            half = self.mullion_width_at(x) / 2
            edges += [x - half, x + half]
        edges.append(w / 2)
        return [b - a for a, b in zip(edges[::2], edges[1::2])]

    def toe_penetration(self, bay: float) -> float:
        """How far a toe sphere pushes into a bay before touching its sides."""
        r = self.kick_toe_radius
        return r if bay >= 2 * r else r - sqrt(r * r - bay * bay / 4)

    # Fixings ---------------------------------------------------------------------
    @cached_property
    def bolt_positions(self) -> tuple[tuple[float, float], ...]:
        """Bolt/insert centres, on the long walls and then the short walls."""
        ow, oh = self.sleeve_outer
        bw, bh = self.bore
        y_long = oh / 2 - self.boss_inset
        x_short = ow / 2 - self.boss_inset
        if self.is_split:
            n_long = 2 * max(1, ceil(bw / (2 * self.max_bolt_spacing)))
            n_short = max(1, ceil((bh - 60) / self.max_bolt_spacing))
            xs = [-bw / 2 + (i + 0.5) * bw / n_long for i in range(n_long)]
            ys = [-bh / 2 + (i + 0.5) * bh / n_short for i in range(n_short)]
        else:
            # One piece: corner bolts on the long walls, infill if far apart.
            xc = bw / 2 - self.corner_bolt_inset
            n_long = 1 + max(1, ceil(2 * xc / self.max_bolt_spacing))
            n_short = max(0, ceil(2 * y_long / self.max_bolt_spacing) - 1)
            xs = [-xc + i * 2 * xc / (n_long - 1) for i in range(n_long)]
            ys = [-y_long + (i + 1) * 2 * y_long / (n_short + 1) for i in range(n_short)]
        return (tuple((x, sy * y_long) for sy in (-1, 1) for x in xs) +
                tuple((sx * x_short, y) for sx in (-1, 1) for y in ys))

    @property
    def long_wall_bolt_xs(self) -> list[float]:
        y = self.sleeve_outer[1] / 2 - self.boss_inset
        return sorted({round(x, 6) for x, by in self.bolt_positions if abs(by - y) < 1e-6})

    @cached_property
    def trim_split_xs(self) -> tuple[float, ...]:
        """Trim seams, staggered from the louvre seam so the lip spans it.

        Each seam is placed as far as possible from both the louvre seam and
        the nearest bolt, within the print bed. One seam if both pieces fit,
        otherwise a seam either side of the louvre seam.
        """
        if not self.is_split:
            return ()
        half, bed = self.flange[0] / 2, self.usable_bed
        keep_clear = self.trim_ear_radius + 3
        xs = [x for x, _ in self.bolt_positions]

        def best(lo, hi):
            best_s, best_score = None, -1.0
            steps = max(1, int((hi - lo) / 0.05))
            for i in range(steps + 1):
                s = lo + (hi - lo) * i / steps
                bolt_gap = min(abs(s - x) for x in xs)
                if bolt_gap < keep_clear:
                    continue
                score = min(s, bolt_gap)
                if score > best_score:
                    best_s, best_score = s, score
            return best_s

        lo = max(self.min_seam_stagger, half - bed)
        s = best(lo, bed - half) if lo <= bed - half else None
        if s is not None:
            return (round(s, 2),)
        s = best(max(self.min_seam_stagger, half - bed), bed / 2)
        if s is None:
            raise ValueError('cannot place staggered trim seams within the print bed')
        return (-round(s, 2), round(s, 2))

    # Bolt stack ------------------------------------------------------------------
    @property
    def bolt_under_head_material(self) -> float:
        return self.trim_flange_thickness + self.trim_pad_depth - self.bolt_counterbore_depth

    def penetration_at(self, door: float) -> float:
        """Bolt length past the sleeve end (into the insert and beyond) for a door."""
        # Pad and boss pocket are the same depth, so the gap at the bolt is
        # the sleeve-end gap.
        return (self.bolt_length - self.bolt_under_head_material -
                (door - self.sleeve_end_z))

    @property
    def trim_pad_depth(self) -> float:
        """Pad behind each bolt so the recessed head keeps 2 mm under it."""
        if self.bolt_counterbore_depth <= 0:
            return 0.0
        return max(0.0, self.bolt_counterbore_depth + M3_UNDER_HEAD_MIN -
                   self.trim_flange_thickness)

    @property
    def boss_top_z(self) -> float:
        """Insert boss top: the sleeve end, lowered by the pad pocket."""
        return self.sleeve_end_z - self.trim_pad_depth

    @property
    def pad_radius(self) -> float:
        return self.boss_inset          # flush with the sleeve's outer face

    @property
    def bolt_penetration(self) -> float:
        return self.penetration_at(self.door_thickness)

    @property
    def max_door_range(self) -> float:
        """Widest door range these bolts allow at the minimum engagement."""
        return (self.bolt_length - self.bolt_under_head_material -
                self.min_thread_engagement - self.min_clamp_gap)

    @property
    def insert_pilot_depth(self) -> float:
        """Ø4 pilot for the insert; the step below stops it sinking too far."""
        return M3_INSERT_LENGTH + 1.0

    @property
    def bolt_hole_depth(self) -> float:
        """Hole below the boss top for the bolt on the thinnest door."""
        return self.penetration_at(self.door_thickness_min) + 1.0

    @property
    def thread_length(self) -> float:
        """Length of thread available to the bolt below the boss top."""
        return self.tap_length if self.fixing == 'tap' else M3_INSERT_LENGTH

    @property
    def thread_zone_depth(self) -> float:
        """Depth of the threaded (tap) or insert pilot zone below the boss top."""
        return self.tap_length if self.fixing == 'tap' else self.insert_pilot_depth

    @property
    def thread_zone_radius(self) -> float:
        return self.tap_hole_diameter / 2 if self.fixing == 'tap' else self.insert_pilot_radius

    @property
    def insert_pilot_radius(self) -> float:
        return M3_INSERT_PILOT_RADIUS
