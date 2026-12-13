"""Parametric dimensions for the line spooler / de-spooler.

Assembly coordinates (millimetres)
----------------------------------
* +X is the spindle axis, pointing from the drive (drill / crank) end toward
  the spools. The rear plate's outer face is X = 0.
* The table edge is the line Y = 0, Z = 0. The table top is Z = 0 and the
  table occupies Y > 0.
* One spindle station sits beyond the table edge (Y < 0), so a drill handle
  can hang down past the edge and spools up to Ø115 clear the table top. The
  same station holds a fresh spool with drag (filling a reel) or a take-up
  spool driven by a drill or the crank (stripping a reel).

Stack along X (rear to front)
-----------------------------
crank / drill | cap nut | rear plate | gap: drum ring, brake arm, cam | front
plate | sleeve flange (spool backstop) | spool | collar

Every rotating part is keyed to the 8 mm across-flats hex spindle. The spool
clamp load (collar -> spool -> backstop -> sleeve -> spindle lugs -> spindle)
closes inside the rotating parts, so clamping a spool adds no drag.

Override any field from the command line: ``--set spool_flange_d=100``.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, replace
from math import sqrt


@dataclass(frozen=True)
class SpoolerParams:
    # Fixings: 'tapped' (M3 bolts cut their own thread in printed pilots) or
    # 'insert' (Ø4.4 heat-set inserts). The collar thumbscrew always uses an
    # insert: it is undone at every spool change.
    fixings: str = 'tapped'

    # PETG fits (per side unless noted) -------------------------------------
    hex_slide: float = 0.25          # drum ring on the journal (sliding fit)
    spindle_clearance: float = 0.35  # per side: hex bores that slide on the spindle (sleeve, spool, cam, collar)
    hex_snug: float = 0.15           # crank socket on the drive stub
    journal_clearance: float = 0.3   # running fit, sleeve journal in plate bore
    thread_clearance: float = 0.3    # radial, printed nut on printed thread
    axial_play: float = 0.2          # each thrust face (flange, cap nut)
    drum_side_clearance: float = 0.6 # drum ring to each plate face
    sweep_clearance: float = 0.8     # stationary part to anything that turns
    key_clearance: float = 0.2

    # Stand -----------------------------------------------------------------
    plate: float = 8.0               # each side plate
    gap: float = 22.0                # between plates (drum, arm, cam, nut)
    station_z: float = 64.0          # spindle axis height above the table
    station_y: float = -45.0         # spindle axis, beyond the table edge
    base_length: float = 60.0        # plate edge resting on the table
    boss_r: float = 20.0             # plate material around each bore
    table_min: float = 10.0          # clamp range (table thickness)
    table_max: float = 45.0
    jaw: float = 18.0                # lower clamp jaw depth
    spine: float = 24.0              # clamp spine width (Y)
    clamp_y: float = 30.0            # clamp screw position from the edge
    clamp_major_r: float = 8.0       # Ø16 printed screw
    clamp_pitch: float = 3.5
    clamp_depth: float = 1.2

    # Spindle and sleeve ------------------------------------------------------
    hex_af: float = 8.0              # spindle across flats (corners Ø9.24)
    lug_span: float = 13.6           # drive lugs across: corners (r 7.9) clear the cap nut thread crest (r 8.25)
    lug_length: float = 4.6
    stub_length: float = 34.0        # drive stub behind the lugs
    front_length: float = 110.0      # spindle in front of the backstop
    journal_r: float = 9.0           # Ø18 sleeve journal
    flange_r: float = 18.0           # Ø36 backstop
    flange_t: float = 5.0
    sleeve_tail: float = 10.0        # threaded tail behind the rear plate
    sleeve_pitch: float = 3.0
    sleeve_thread_depth: float = 1.0
    lug_slot_depth: float = 5.0
    keyway_w: float = 4.0
    keyway_d: float = 1.5
    cap_r: float = 14.0              # cap nut outer radius
    cap_wall: float = 3.0            # cap nut end wall

    # Brake -------------------------------------------------------------------
    drum_r: float = 22.0             # Ø44 drum ring
    arm_t: float = 3.5               # flexure thickness (in plane)
    arm_shoe: float = 36.0           # root to shoe centre
    arm_length: float = 60.0         # root to cam contact
    arm_gap0: float = 0.5            # shoe to drum at dial zero, rotor centred (CAD).
                                     # In use the shoe first takes up the journal
                                     # clearance, so the gap it closes is 0.8 mm.
    shoe_h: float = 2.0
    shoe_half_angle: float = 12.0    # shoe arc, degrees each side
    slot_w: float = 1.6              # cut around the arm
    cam_shaft_r: float = 5.0         # Ø10 dial shaft
    cam_r_min: float = 6.5
    cam_lift: float = 3.1            # total, dial 0 -> cam_sweep
    cam_close_lift: float = 1.9      # fast rise that closes the shoe gap...
    cam_close_deg: float = 60.0      # ...over the first 60° of the dial
    cam_sweep: float = 300.0         # usable dial range, degrees
    dial_r: float = 16.0             # Ø32 dial knob
    dial_t: float = 9.0

    # Collar, cones -----------------------------------------------------------
    collar_af: float = 22.0
    collar_length: float = 20.0
    thumb_knob_r: float = 8.5
    # Shop spools are centred by bore size. Bare hex: Ø9.4-11. Otherwise one
    # cone each side: a single shallow cone (30° off its base) spans Ø11.5-57,
    # and is short enough to leave room for wide spools on small bores.
    cone_base_r: float = 31.0
    cone_base_t: float = 3.0
    cone_big_r: float = 29.0         # bores up to Ø57
    cone_small_r: float = 5.4        # Ø10.8 tip: 0.6 mm wall at the hex corners
    cone_slope: float = 30.0         # flank angle from the base face, degrees

    # Printed line spool --------------------------------------------------------
    spool_flange_d: float = 80.0
    spool_core_d: float = 44.0
    spool_width: float = 24.0        # between flanges
    spool_flange_t: float = 3.5
    spool_thread_r: float = 15.0     # Ø30 cap thread on the barrel spigot
    spool_thread_pitch: float = 3.0
    spool_thread_depth: float = 1.0
    spool_rim_margin: float = 3.0    # keep line this far inside the rim

    # Traverse (level-wind) guide, for winding line onto a printed spool -------
    # A cam sleeve on the hex (between the spool and the collar) has a closed
    # V-groove; a slider on a rail above the spool follows it and carries the
    # eyelet across the barrel once out and back per spindle turn.
    guide_end_margin: float = 2.0    # eyelet stops this far inside each flange
    cam_r: float = 34.0              # cam sleeve outer radius
    cam_groove_depth: float = 3.5
    cam_groove_flat: float = 1.0     # flat at the groove bottom
    cam_wall: float = 3.0            # land beside the groove, and under it
    cam_blend: float = 0.06          # fraction of a turn spent on each reversal
    follower_clearance: float = 0.4  # normal to the groove flanks
    rail_af: float = 8.0             # twin hex guide bars (a printed fork)
    rail_spacing: float = 18.0       # bar centre to bar centre (the slider's fin runs between)
    rail_height: float = 63.0        # bar axes above the spindle axis
    rail_clearance: float = 0.3      # slider saddles on the bars (per side)
    fin_half: float = 3.5            # slider fin half-thickness (Y), between the bars
    eyelet_r: float = 2.5            # Ø5 line eyelet
    eyelet_height: float = 48.0      # eyelet axis above the spindle axis

    # Crank -------------------------------------------------------------------
    crank_radius: float = 55.0
    crank_arm_t: float = 7.0
    crank_arm_w: float = 15.0
    crank_hub_r: float = 10.0
    crank_hub_depth: float = 18.0
    crank_handle_r: float = 7.0      # fixed Ø14 handle peg
    crank_handle_len: float = 32.0

    # Derived -------------------------------------------------------------------
    @property
    def x_rear(self) -> float:
        return 0.0

    @property
    def x_gap0(self) -> float:            # rear plate inner face
        return self.plate

    @property
    def x_gap1(self) -> float:            # front plate inner face
        return self.plate + self.gap

    @property
    def x_front(self) -> float:           # front plate outer face
        return 2 * self.plate + self.gap

    @property
    def x_backstop(self) -> float:        # spool seat face
        return self.x_front + self.axial_play + self.flange_t

    @property
    def x_sleeve_end(self) -> float:      # sleeve rear end face
        return -self.sleeve_tail

    @property
    def x_lug_front(self) -> float:       # lug slot bottom
        return self.x_sleeve_end + self.lug_slot_depth

    @property
    def x_lug_rear(self) -> float:
        return self.x_lug_front - self.lug_length

    @property
    def x_cap_rear(self) -> float:
        return self.x_sleeve_end - self.cap_wall

    @property
    def x_stub_end(self) -> float:
        return self.x_lug_rear - self.stub_length

    @property
    def x_spindle_front(self) -> float:
        return self.x_backstop + self.front_length

    @property
    def x_drum(self) -> tuple[float, float]:
        return (self.x_gap0 + self.drum_side_clearance, self.x_gap1 - self.drum_side_clearance)

    @property
    def arm_x(self) -> tuple[float, float]:
        """The flexure stands on the front plate's outer face and reaches
        back into the gap, stopping short of the rear plate."""
        return (self.x_gap0 + 2.0, self.x_front)

    @property
    def hex_corner_r(self) -> float:
        return self.hex_af / sqrt(3)

    @property
    def axis(self) -> tuple[float, float]:
        return (self.station_y, self.station_z)

    @property
    def guide_stroke(self) -> float:
        return self.spool_width - 2 * self.guide_end_margin

    @property
    def spool_line_od(self) -> float:
        return self.spool_flange_d - 2 * self.spool_rim_margin

    # Housekeeping ----------------------------------------------------------------
    def changed(self) -> dict:
        base = SpoolerParams()
        return {f.name: getattr(self, f.name) for f in fields(self)
                if getattr(self, f.name) != getattr(base, f.name)}

    @classmethod
    def from_overrides(cls, items) -> 'SpoolerParams':
        p = cls()
        values = {}
        types = {f.name: f.type for f in fields(cls)}
        for item in items:
            name, _, value = item.partition('=')
            if name not in types:
                raise SystemExit(f'unknown parameter {name}')
            values[name] = value if isinstance(getattr(p, name), str) else float(value)
        return replace(p, **values)

    @property
    def fixing_pilot_r(self) -> float:
        from fasteners import M3_INSERT_PILOT_RADIUS, M3_TAP_PILOT_RADIUS
        return M3_TAP_PILOT_RADIUS if self.fixings == 'tapped' else M3_INSERT_PILOT_RADIUS

    def validate(self):
        if self.fixings not in ('tapped', 'insert'):
            raise ValueError("fixings must be 'tapped' or 'insert'")
        if self.station_z - self.spool_flange_d / 2 < 5.0:
            raise ValueError('printed spool would hit the table')
        if self.journal_r - self.sleeve_thread_depth <= self.hex_corner_r + self.spindle_clearance + 2.0:
            raise ValueError('sleeve wall too thin under the thread')
        if self.cam_r_min <= self.cam_shaft_r:
            raise ValueError('cam lobe must enclose the dial shaft')
        if self.spool_core_d / 2 <= self.spool_thread_r + 2.0:
            raise ValueError('spool cap thread too close to the barrel surface')
