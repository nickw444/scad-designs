"""Every dimension of the spring-loaded lip gripper.

Coordinates (mm): the lever's pivot pin is the origin, X runs forward to the
jaw tips, Y up (handle on top, trigger underneath), Z through the tool from
the frame's floor (Z < 0) to the cover. The lever turns counter-clockwise
(+) to open; 0 is closed.

Layer stack (Z):

* frame floor, ``[-floor, 0]``;
* mechanism layer, ``[0, gap]``: the lever (``[l_bottom, l_top]``), the TPU
  band and the frame's walls;
* cover, ``[gap, gap + cover]``.

The trigger, where the fingers wrap it, is the lever thickened up through the
cover layer (``[l_bottom, gap + cover]``), clear of the cover's outline.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, replace

from fasteners import M3_BOLT_LENGTH, M3_INSERT_PILOT_DEPTH


@dataclass(frozen=True)
class GripperParams:
    # Layer stack ----------------------------------------------------------
    floor: float = 3.2
    lever_thickness: float = 6.0
    face_gap: float = 0.25          # lever to floor and to cover
    cover: float = 5.0
    counterbore_depth: float = 3.0  # leaves 2 mm of cover under each bolt head

    # Fits (PETG) ----------------------------------------------------------
    pivot_clearance: float = 0.25   # radial, lever bore on the frame pin
    sweep_clearance: float = 0.6    # frame walls to the lever's swept envelope
    band_clearance: float = 0.5     # channel around the stretched band

    # Lever and its motion --------------------------------------------------
    pivot_pin_radius: float = 5.0   # Ø10 frame pin with an M3 insert in its top
    hub_radius: float = 9.5
    open_angle: float = 11.0        # deg: jaws fully open (trigger squeezed)
    stop_overtravel: float = 0.5    # deg beyond open to the hard stop

    # Jaws (closed pose) ----------------------------------------------------
    throat_x: float = 115.0         # back of the loop (frame wall)
    hook_back_x: float = 154.0      # vertical back face of the upper hook
    jaw_tip_x: float = 163.0
    aperture_top: float = 7.0       # upper jaw's underside
    aperture_bottom: float = -6.0   # lower jaw's top (the loop is 13 mm tall)
    lower_ridge: float = 6.0        # ridge on the lower jaw under the hook
    tip_gap: float = 1.2            # hook underside to ridge top when closed
    hook_corner: float = 2.0        # hook's back-bottom corner radius
    upper_jaw_top: float = 22.0     # upper jaw's top edge at the head
    upper_tip_top: float = 13.0     # ... and near the tip
    lower_jaw_bottom: float = -20.0 # lower jaw's underside at the throat
    lower_tip_bottom: float = -15.0 # ... and at the tip
    ridge_pitch: float = 7.0        # grip wave on both aperture edges
    ridge_height: float = 0.8
    upper_wave_start: float = 124.0
    upper_waves: int = 3
    lower_wave_start: float = 120.5
    lower_waves: int = 4
    pinch_gap: float = 3.0          # nothing a lip can reach comes closer (but the slot)

    # Head ------------------------------------------------------------------
    head_back_x: float = 84.0       # riser's back edge reference (lever)
    head_back_radius: float = 87.0  # head's back: arc about the pivot just outside the
                                    # finger hook's reach (lever points keep their radius)
    head_back_angle: float = -10.0  # where that arc meets the underside (deg)
    head_front_angle: float = 24.0  # head front arc runs up to here, past the jaw's sweep
    head_dome_x: float = 94.0       # crown of the domed head
    head_top: float = 49.0
    head_bottom: float = -27.0
    heel_radius: float = 15.0       # heel round the pivot, where the trigger leaves

    # Handle and trigger -----------------------------------------------------
    butt_x: float = -22.0
    handle_top: float = 34.0
    trigger_start_x: float = 18.0   # thick trigger begins (ahead of the butt)
    trigger_front_x: float = 78.0   # finger hook at the front of the trigger
    trigger_top_rear: float = 6.0   # trigger's top edge at x = 25
    trigger_depth: float = 12.0
    finger_groove_depth: float = 1.6
    finger_hook_drop: float = 8.0   # finger hook below the trigger's underside
    trigger_gap_open: float = 1.5   # trigger to handle at the hard stop

    # TPU band spring -------------------------------------------------------
    horn_radius: float = 22.0       # band post on the lever, straight above the pivot
    horn_plate: float = 2.0         # the horn is a thin plate under the band (Z), with
                                    # the post standing up from it: the band loops the
                                    # post above the plate, so nothing crosses a strand
    post_radius: float = 4.0        # both band posts (Ø8)
    band_post_x: float = 52.0       # frame post, band runs forward along the handle
    band_width: float = 3.0         # each strand, in plane
    band_height: float = 3.5        # Z, above the horn plate
    band_preload: float = 0.13      # strain of the closed band
    tpu_modulus: float = 26.0       # MPa, printed TPU 95A (estimate; varies by brand)

    # Edges and walls -------------------------------------------------------
    floor_fillet: float = 2.0
    cover_fillet: float = 3.5
    jaw_edge_fillet: float = 1.5
    trigger_fillet: float = 2.0
    min_wall: float = 1.6

    # Derived ---------------------------------------------------------------
    @property
    def gap(self) -> float:
        return self.lever_thickness + 2 * self.face_gap

    @property
    def l_bottom(self) -> float:
        return self.face_gap

    @property
    def l_top(self) -> float:
        return self.face_gap + self.lever_thickness

    @property
    def top(self) -> float:
        return self.gap + self.cover

    @property
    def total_thickness(self) -> float:
        return self.floor + self.top

    @property
    def stop_angle(self) -> float:
        return self.open_angle + self.stop_overtravel

    @property
    def band_z(self) -> tuple[float, float]:
        z0 = self.l_bottom + self.horn_plate + 0.35
        return z0, z0 + self.band_height

    @property
    def bolt_engagement(self) -> float:
        return M3_BOLT_LENGTH - (self.cover - self.counterbore_depth)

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
        if self.band_z[1] > self.gap - 0.2 or self.band_z[0] < self.l_bottom + self.horn_plate + 0.2:
            raise ValueError('band does not fit between the horn plate and the cover')
