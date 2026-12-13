"""Parametric dimensions for the fish lip gripper.

Assembly coordinates (millimetres)
----------------------------------
* XY is the mechanism plane, seen from the frame side. +X points from the
  handle toward the jaws, +Y is up when the tool is held level.
* The upper-jaw pivot ``A`` is the origin.
* Z = 0 is the inner face of the frame floor. The floor occupies
  ``[-floor, 0]`` and the lid ``[gap, gap + lid]``.

Layers
------
Moving parts live in two stacked layers between floor and lid:

* layer 1, ``[l1_bottom, l1_top]``: thumb slider plate, upper-jaw hub boss.
* layer 2, ``[l2_bottom, l2_top]``: upper-jaw plate with the cam slot, the
  slider's cam pin, and the slider's rear (handle) section.

Frame material fills every region of a layer that no moving part sweeps.
Where layer 2 above is swept but layer 1 is free, the frame is layer-1 high.

Every builder takes a ``GripperParams``. Override values from the command line
with ``--set open_angle=45 --set slot_clearance=0.3``.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, replace
from math import radians

from fasteners import (M3_BOLT_LENGTH, M3_COUNTERBORE_RADIUS, M3_HEAD_HEIGHT,
                       M3_INSERT_PILOT_DEPTH)


@dataclass(frozen=True)
class GripperParams:
    # Layer stack ----------------------------------------------------------
    floor: float = 3.2              # frame floor under the mechanism
    lid: float = 5.0                # cap-head counterbore 3.0 + 2.0 under the head
    slide_thickness: float = 5.0    # layer 1 parts (slider plate)
    jaw_thickness: float = 6.0      # layer 2 parts (upper-jaw plate)
    face_gap: float = 0.25          # moving part to floor / lid, each face
    layer_gap: float = 0.3          # between layer-1 and layer-2 parts

    # PETG fits (per side unless noted) -------------------------------------
    pivot_clearance: float = 0.25   # radial, jaw bore on the frame pin (layer-1 boss)
    insert_relief: float = 0.1      # extra bore clearance in layer 2, beside the pin's
                                    # heat-set insert, in case pressing it bulges the pin
    slot_clearance: float = 0.25    # radial, cam pin in the jaw slot
    slide_clearance: float = 0.3    # slider to its guide faces
    sweep_clearance: float = 0.6    # frame to any swept moving part
    seam_chamfer: float = 0.4       # elephant-foot chamfer on bed edges

    # Pivot and cam ---------------------------------------------------------
    pivot_pin_radius: float = 5.0   # Ø10 frame pin at A, M3 insert in its top
    jaw_hub_radius: float = 10.0    # layer-2 hub ring
    jaw_boss_radius: float = 8.0    # layer-1 hub boss under the jaw plate
    cam_pin_radius: float = 5.0     # Ø10 pin on the slider
    cam_pin_height: float = 17.0    # pin line above the pivot (Y)
    open_angle: float = 50.0        # upper-jaw opening, degrees
    blend_start: float = 4.0        # slider X where the yoke blends to the dwell
    blend_length: float = 12.0
    dwell_length: float = 7.0       # straight lock dwell at the closed end
    slot_wall: float = 3.5          # jaw material around the cam slot
    slot_end_margin: float = 0.6    # slot ends never act as stops
    beak_stop_angle: float = 2.0    # throat stop holds the beak this far open of the
                                    # cam's closed angle (deg), so the hub always winds
                                    # the TPU spring a little when locked: no rattle

    # Flexible beak (TPU "flexheart") --------------------------------------
    # The upper jaw is a hub (cam slot, locked by the cam) and a beak (the
    # jaw) on the same pin. A short TPU 95A strut between a lug on the beak
    # and the hub stays nearly rigid until it buckles, then yields at an
    # almost constant force: the beak holds firm up to that force and only
    # then springs open (up to ``beak_travel``), which caps the clamp on a
    # jaw too thick for the loop.
    beak_travel: float = 7.5        # deg the beak can spring open of the hub; just past
                                    # this its top meets the hub's hood (the hard limit)
    beak_top_lift: float = 0.5      # raises the beak's top edge: brings its hard limit
                                    # against the hood to about ``beak_travel``
    lug_angle: float = 180.0        # deg, beak lug position behind the pivot (closed)
    lug_width: float = 5.0          # tangential, at mid radius
    lug_r_in: float = 11.0
    lug_r_out: float = 20.0
    strut_radius: float = 15.5      # strut axis from the pivot (at the lug face)
    strut_length: float = 8.2       # free length between lug and hub face
    strut_width: float = 2.0        # in-plane: sets the buckling force (~ width^3)
    strut_preload: float = 0.6      # printed this much longer than its gap (mm)
    strut_bow: float = 0.6          # printed pre-bow, outward: it buckles that way
    strut_room: float = 3.5         # pocket space beside the strut for its bow
    strut_end_factor: float = 0.7   # effective-length factor of its seated ends
    spring_clearance: float = 0.3   # strut to its channel
    hub_wing_wall: float = 2.5
    tpu_modulus: float = 26.0       # MPa, printed TPU 95A (estimate; varies by brand)

    # Slider ----------------------------------------------------------------
    slider_bottom: float = 10.0     # bottom guide face (Y)
    slider_top: float = 24.0        # top guide face (Y)
    slider_rear_gap: float = 8.0    # layer-2 rear section starts this far behind J's sweep
    slider_length: float = 74.0     # pin to rear end
    thumb_pad_length: float = 18.0
    thumb_pad_height: float = 6.0   # above the handle top
    pad_edge_fillet: float = 1.2
    detent_beam_length: float = 22.0
    detent_beam_width: float = 1.6
    detent_bump: float = 1.6        # bump below the slider's bottom face
    detent_from_pin: float = 58.0   # beam centre, behind the pin

    # Outline ---------------------------------------------------------------
    handle_top: float = 27.5
    handle_bottom: float = -6.0
    handle_rear: float = -115.0     # butt: a 90 mm grip behind the finger guard (small hands)
    finger_pitch: float = 19.0      # finger groove spacing under the handle
    head_radius: float = 41.0      # round head about the jaw pivot
    head_rear: float = -22.0        # back face of the head hump (thumb stop)
    jaw_tip_x: float = 66.0
    aperture_top: float = -8.0      # upper-jaw lower edge when closed
    aperture_bottom: float = -21.0  # lower-jaw upper edge
    lower_jaw_bottom: float = -34.0  # at the root; tapers toward the tip
    throat_x: float = 12.0          # back of the lip aperture
    upper_root_end: float = 50.0    # upper jaw's layer-1 root stops 4 mm short of this X
    hook_back_x: float = 57.0       # the upper jaw's hook: a square tooth whose back face
                                    # is vertical at this X (closed pose). A chin pulled
                                    # out against it pushes almost straight at the pivot's
                                    # level, so it barely levers the beak open
    hook_corner: float = 2.0        # radius of the hook's back-bottom corner: small, so a
                                    # chin meets the face rather than wedging under it
    tip_gap: float = 1.2            # slot between the hook's flat underside and the lower
                                    # jaw's flat top with the beak on its stop. The jaws
                                    # meet face to face here and never pass, so they cannot
                                    # scissor; the TPU strut caps what the slot can squeeze
    lower_ridge: float = 6.0        # lower jaw rises this much under the hook (0, or >= 5),
                                    # so the hook inside the mouth can be shorter
    beak_slim_x: float = 46.0       # ahead of this X the beak is layer 1 only (5 mm
                                    # wide): the part that goes into the fish's mouth
    pinch_gap: float = 3.0          # everywhere else nothing reachable comes this close
    cover_edge_clearance: float = 0.4  # floor/lid window edge below the jaw's lowest point
    ridge_pitch: float = 7.0        # grip wave along each aperture edge (wavelength)
    ridge_height: float = 0.8       # wave depth, crest to trough
    lower_wave_start: float = 21.5
    lower_waves: int = 4
    upper_wave_start: float = 25.0  # half a wave out of step with the lower jaw
    upper_waves: int = 3
    finger_groove_depth: float = 2.0

    # Fasteners ---------------------------------------------------------------
    post_radius: float = 4.5
    lanyard_radius: float = 3.0
    lid_fillet: float = 3.5         # top edges of the lid
    floor_fillet: float = 2.0       # bed edges of frame (prints: <1 mm beyond 45 deg)
    jaw_edge_fillet: float = 1.5    # exposed jaw edges
    jaw_layer_inset: float = 2.4    # upper jaw's layer-1 root set in from its layer-2 edge (clears the scallops)
    min_wall: float = 1.6              # frame slivers thinner than this are removed

    # Analysis ----------------------------------------------------------------
    sweep_steps: int = 50           # jaw/slider poses used to carve the frame

    # Derived ----------------------------------------------------------------
    @property
    def l1_bottom(self) -> float:
        return self.face_gap

    @property
    def l1_top(self) -> float:
        return self.face_gap + self.slide_thickness

    @property
    def l2_bottom(self) -> float:
        return self.l1_top + self.layer_gap

    @property
    def l2_top(self) -> float:
        return self.l2_bottom + self.jaw_thickness

    @property
    def gap(self) -> float:
        return self.l2_top + self.face_gap

    @property
    def total_thickness(self) -> float:
        return self.floor + self.gap + self.lid

    @property
    def counterbore_depth(self) -> float:
        return M3_HEAD_HEIGHT

    @property
    def bolt_engagement(self) -> float:
        """Bolt length below the lid, into the frame pin or post."""
        return M3_BOLT_LENGTH - (self.lid - self.counterbore_depth)

    @property
    def open_rad(self) -> float:
        return radians(self.open_angle)

    @property
    def cover_edge(self) -> float:
        """Y of the floor and lid edges over the jaw window, below the upper
        jaw's lowest aperture point so the jaw never passes them."""
        return self.aperture_top - self.ridge_height - self.cover_edge_clearance

    @property
    def thumb_pad_front(self) -> float:
        """Pad front face behind the pin: it meets the head hump's back face at
        the forward overtravel, so the hump is the forward stop and the whole
        pad stays exposed."""
        return self.stroke_end + 0.3 - self.head_rear

    @property
    def stroke_end(self) -> float:
        """Slider X (pin centre) at the locked end."""
        return self.blend_start + self.blend_length + self.dwell_length

    # Overrides ---------------------------------------------------------------
    def changed(self) -> dict:
        default = GripperParams()
        return {f.name: getattr(self, f.name) for f in fields(self)
                if getattr(self, f.name) != getattr(default, f.name)}

    @classmethod
    def from_overrides(cls, items) -> 'GripperParams':
        params = cls()
        kinds = {f.name: f.type for f in fields(cls)}
        values = {}
        for item in items:
            name, _, value = item.partition('=')
            if name not in kinds:
                raise SystemExit(f'unknown parameter: {name}')
            values[name] = int(value) if kinds[name] in (int, 'int') else float(value)
        return replace(params, **values)

    def validate(self) -> None:
        if self.bolt_engagement > M3_INSERT_PILOT_DEPTH:
            raise ValueError('M3 x 10 bolt would bottom in the insert pilot')
        if 2 * M3_COUNTERBORE_RADIUS >= 2 * self.post_radius:
            raise ValueError('posts too small for the counterbore')
