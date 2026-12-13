# Fish lip gripper

A build123d fish lip gripper that prints **without supports**, in PETG plus one small TPU 95A spring. It assembles with **five M3 × 10 mm cap-head bolts and five heat-set inserts**; there are no nuts, metal springs or pins to buy. A thumb slide on top of the handle closes the jaws and then **locks them**: jaw load cannot push the slide back. The upper jaw is in two parts with a TPU strut between them. It holds firm, but **gives at about 13 N** instead of crushing a jaw that is too thick for it. A square hook on the upper jaw keeps **small fish** such as undersize snapper from pulling free, even though the jaw is sprung. The tool is 183 mm long and 20 mm thick, about the size of The Fish Grip Jr. It weighs about 103 g and should float. The part that goes into the fish's mouth is only **5 mm wide and 13 mm tall**.

It replaces the [MakerWorld fish lip gripper](https://makerworld.com/en/models/530147-fish-lip-gripper), which needs PVA supports, nuts and a spring. Background on the commercial tools this draws on (BogaGrip, Rapala Lock'n Weigh, The Fish Grip and the floating ABS grippers) is in [RESEARCH.md](RESEARCH.md).

![Locked](views/assembly/locked.png)

| Open (thumb back) | Mechanism, lid removed |
| --- | --- |
| ![Open](views/assembly/open.png) | ![Mechanism](views/assembly/mechanism.png) |

## Shape and fit

- **Slim where it enters the mouth.** Only the front of the upper jaw goes into the mouth. The lower jaw stays outside, under the chin. Ahead of a 45° ramp, the upper jaw is a single **5 mm** layer, down from the full 11.3 mm, ending in a square hook **13 mm** tall, down from 19 mm. The hook is shorter because the lower jaw rises 6 mm to meet it under the chin, outside the mouth. Across the tips the tool is 8.45 mm thick, which is all lower jaw: the blade sits within its thickness. The Fish Grip is about 20 mm.

![Jaw tips](views/assembly/jaw_tips.png)

![Mouth fit](views/drawings/mouth_fit.png)

- **A handle for small hands.** The grip behind the finger guard is 90 mm long, enough for a palm about 70 mm across, a small adult hand. The handle is 20 mm thick and about 33 mm tall, which works out to about a 32 mm diameter grip. The index finger sits behind the guard, the other three in shallow grooves at a 19 mm pitch, and the butt ends in a palm swell. `handle_rear` and `finger_pitch` in [params.py](params.py) resize it for bigger hands. The head is a round Ø82 boss centred on the jaw pivot. Its square back edge is the thumb stop. A finger guard sweeps down from the handle into the lower jaw.
- **No sharp edges you touch.** The lid has 3.5 mm top fillets. The frame has 2 mm fillets on its bed edges, which print with under 0.5 mm of overhang. The exposed jaw edges have 1.5 mm fillets, and the thumb pad has 1.2 mm fillets with a saddle and three broad grooves. Every outline corner is rounded, except the working stops.
- **Grip without teeth.** Both aperture edges carry a smooth 0.8 mm grip wave (7 mm wavelength) in place of ridges.

## Kind to the fish

The design avoids three ways a gripper can hurt a fish's mouth:

1. **No scissoring at the tips.** The upper jaw's hook closes face to face onto the lower jaw's ridge and stops **1.2 mm** short of it (1.3–1.5 mm along the hook). The two never pass each other, so they cannot cut a lip between them. Whatever is in that slot is squeezed by no more than the TPU cap (below).
2. **No pinch points behind the tips.** Apart from that slot, nothing a lip can reach comes within **3.0 mm** of the moving beak, at any angle from closed to fully sprung. That includes the frame, lid and floor edges. The edges of the lid and floor windows sit below the beak's lowest point, so the beak never shears past them. The throat stop is set 3 mm back, inside the head.
3. **Limited clamp force.** The beak is driven through a TPU 95A strut, not rigidly. If the locked jaws close on something too thick for the loop, the strut buckles and the beak gives. The clamp is capped at **about 13 N at mid-opening** (21 N at the back, 8.5 N at the tips). However hard you push the slide, it cannot go higher.

![Flexible beak](views/drawings/flex_beak.png)

## Holding small fish

A force-limited jaw has a catch: a fish pulling its chin out of the loop pushes on the upper jaw, and if that push can lever the jaw open, the TPU strut lets it. The first version of the flexible jaw had a sloped hook, about 35°. Pulling on it acted about 55 mm from the pivot. A simulation showed a 4–10 mm chin could get out with only **3–10 N** of pull, which a thrashing small snapper easily makes.

The upper jaw now ends in a **square hook**:
- **Its back face is vertical.** A chin pulled out against it pushes about level with the pivot, only 13–19 mm below it, so the same pull has about 3× less leverage to open the beak.
- **Its flat underside closes to 1.2 mm above a 6 mm ridge on the lower jaw.** The ridge's back face is also vertical. A chin too small to reach the hook meets the ridge, which is rigid. To get out it has to climb the ridge and wedge into the thin slot, which takes a large pull to force open.

[`pullout.py`](pullout.py) models the chin as a rigid disc with no friction, the conservative case. It pulls the chin out straight and at 20° up and down, and reports the weakest of the three. It steps the beak open against the strut until the chin gets out or the beak reaches its hard limit.

![Retention](views/drawings/retention.png)

| Chin thickness | Pull to escape (locked) |
| ---: | --- |
| 3 mm | 14.5 N |
| 4 mm | 16.5 N |
| 5 mm | 17.6 N |
| 6 mm | 18.4 N |
| 7 mm | 19.7 N |
| 7.5 mm and up | **held whatever the pull**: the beak meets its hard limit before the slot opens wide enough |

A 25–30 cm snapper weighs about 0.25–0.45 kg, so a 15 N pull is 3–6 times its weight. I estimate its chin at about 4–7 mm, but that is not measured. If you can, measure the chin thickness of a typical small fish with calipers. If it is under 5 mm, use the tuning in [Tuning for your printer](#tuning-for-your-printer) to hold harder.

## How it works

![Motion sequence](views/drawings/motion_sequence.png)

- **Six parts.** The lower jaw is part of the frame. The upper jaw is a **hub** and a **beak** on the same Ø10 pin, which is moulded into the frame. The hub carries the cam slot. The thumb slider carries a Ø10 pin that runs in that slot. A **TPU strut** sits in a channel in the hub's wing, behind the pivot, and bears on a lug at the back of the beak.
- **Opening is a Scotch yoke.** The slider's pin travels on a line 17 mm above the pivot, and the slot is radial. The hub therefore follows the pin's angle exactly: the [pressure angle](views/drawings/cam_law.png) is 0°. The jaw opens 50°, about 56 mm tip to tip. It swings through that over the first 17 mm of the 29 mm stroke.
- **Opening is rigid.** A catch face in the hub's pocket drives the beak's lug, so the hub lifts the beak open directly. The strut is not involved.
- **The lock is a straight dwell.** A smooth blend turns the slot into a 7 mm straight section parallel to the slide. While the pin is there, any torque on the hub reaches the pin as a force square to the slide, which the frame's guide takes. A thrashing fish cannot push the slider back, even with zero friction. The validator checks this back-drive figure is exactly zero.
- **Closing goes through the strut.** The beak lands on a throat stop at 2° open, before the hub reaches its closed angle. The last 2° of hub travel winds the strut, so when locked the beak is pressed onto its stop and the hub onto the cam pin. Nothing rattles. The strut is printed 0.6 mm longer than its gap, with a 0.6 mm outward bow, so it is preloaded even at rest.
- **The strut caps the force.** Below its buckling load the strut is stiff (about 28 N/mm), so the locked beak holds firm: it does not move until about **12 N** at mid-opening (7.7 N at the tips). Past that the pre-bowed strut buckles and pushes back at an almost constant force. The beak can then spring up to 7.95° open, which opens the slot under the hook to 8.9 mm. There, the beak's top meets the hub's hood, a rigid PETG-on-PETG stop. The lug never reaches the end of its pocket, and the strut is never squashed more than 34% at its ends.
- **A detent click holds the slide.** A 22 mm flexure beam in the slider carries a bump that drops into notches at both ends of travel: about 1.5 N preload and about 4 N to escape.
- **The jaws close into a loop.** The chin (the front of the fish's lower jaw) sits in a 13 mm × 45 mm opening with a gentle grip wave, closed at the front by the square hook. This follows the Boga principle: enclose the bone, don't crush it.

![Cam law](views/drawings/cam_law.png)

## Printed parts

| STL | Material | Print face down | Size (mm) | Notes |
| --- | --- | --- | --- | --- |
| [fish-lip-gripper-frame.stl](build/fish-lip-gripper-frame.stl) | PETG | Outer face (floor) | 183 × 75 × 15 | Handle, head and fixed lower jaw. Pivot pin and four insert posts |
| [fish-lip-gripper-lid.stl](build/fish-lip-gripper-lid.stl) | PETG | Inner (mating) face | 156 × 75 × 5 | Counterbores open upward, so there is no bridging. Filleted top edges |
| [fish-lip-gripper-upper-jaw.stl](build/fish-lip-gripper-upper-jaw.stl) | PETG | Layer-1 (frame-side) face | 89 × 24 × 11.3 | The beak: 5 mm blade and square hook at the front, pivot boss, arm and lug |
| [fish-lip-gripper-jaw-hub.stl](build/fish-lip-gripper-jaw-hub.stl) | PETG | Either face | 57 × 41 × 6 | Cam slot, pivot ring, lug pocket and strut channel |
| [fish-lip-gripper-thumb-slider.stl](build/fish-lip-gripper-thumb-slider.stl) | PETG | Frame-side face | 81 × 24 × 11.3 | Cam pin, thumb pad and detent beam stand up |
| [fish-lip-gripper-jaw-spring.stl](build/fish-lip-gripper-jaw-spring.stl) | **TPU 95A** | Either face | 3.5 × 9 × 5.6 | The bowed strut. Bends in the plane of its layers |

![Print layout](views/assembly/print_layout.png)

All six STLs are exported in print orientation. The layer-by-layer support analysis (`tools/cad_printability.py`) finds **no islands** on any part. The only overhangs are the rounded bed edges (at most 0.64 mm) and a 1 mm bridge in the frame. Every load in use runs in the plane of the layers. Only the two Ø10 pins carry load across layer lines, and they are short and lightly stressed (below).

Suggested settings: 0.2 mm layers, 0.4 mm nozzle.

| Part | Walls | Top/bottom | Infill | Why |
| --- | --- | --- | --- | --- |
| Upper jaw, jaw hub, thumb slider | 6 | 6 | 40% gyroid | Pins, slot and jaw close to solid |
| Frame, lid | 4 | 5 | 15% gyroid | Stiff, light. Sealed cells make it float |
| Jaw spring (TPU 95A) | 3 | 3 | 100% | Solid. Print slowly (20–25 mm/s), no retraction tuning needed for one part |

Keep the slider's detent beam (1.6 mm wide), the cam slot walls and the strut channel clean of stringing. Dry the PETG first.

## Hardware

| Qty | Item | Where |
| ---: | --- | --- |
| 5 | M3 heat-set insert (measured Ø4.4 body, 5.7 mm long) | Pivot-pin top and four frame posts, pressed in from the open (lid) face |
| 5 | M3 × 10 mm cap-head bolt | Through the lid into the inserts. Stainless for salt water |

The dimensions come from the measured inventory in `models/sonos-era-100-ceiling-mount` (see [fasteners.py](fasteners.py)). Each pilot is Ø4.0 × 9 mm. Each head sits flush in a Ø5.8 × 3 mm counterbore with 2 mm of lid under it. That leaves 8 mm of bolt in the frame: through the 5.7 mm insert and 1 mm short of the pilot bottom. The smallest insert wall is 2.8 mm, at the pivot pin. Every counterbore is at least 5 mm from the lid edge.

## Assembly

![Exploded](views/assembly/exploded.png)

1. Press the five inserts flush into the frame's open face: one in the top of the pivot pin and four in the posts.
2. Check fits before closing up. The beak and hub should each turn freely on the pivot pin, and the slider pin should run the length of the hub's slot. Remove any strings or elephant's-foot flare.
3. Drop the slider into its channel with the thumb pad through the top opening and the detent beam facing down onto the rib. Push it fully back to the open position.
4. Lower the beak (upper jaw) onto the pivot pin, boss first, and swing it open.
5. Lower the hub onto the pin over the beak's boss, with the beak's lug in the hub's pocket and the slider's pin in the slot. Every frame feature is a vertical extrusion, so each moving part drops straight in.
6. Press the TPU strut down into its channel between the lug and the hub, bow facing outward (away from the pivot, into the wide side of the channel). It is 0.6 mm longer than the gap on purpose, so it has to be bowed slightly to go in.
7. Fit the lid and the five M3 × 10 mm bolts. Don't overtighten: the bolts set the 11.8 mm gap the mechanism runs in.
8. Function test. Push the slide forward: the jaw closes over the first ~17 mm, then the beak lands on its stop and the detent clicks. With the jaws locked, push the beak tip open with a finger. It should feel firm, then give, then spring back. Pull the slide back to open.

A wrist lanyard goes through the Ø6 hole at the end of the handle. It also serves as the hang point for a hanging scale.

## Use

Open, place the lower (fixed) jaw under the fish's chin and the upper jaw inside the mouth over the tip of the lower jaw, then push the slide forward until it clicks. Seat the chin well back in the loop, behind the hook. Support the fish's body with your other hand and keep it horizontal. Do not hang a fish vertically by its jaw (see the welfare notes in [RESEARCH.md](RESEARCH.md)). Release by pulling the slide back, ideally with the fish in the water.

## Validation

`validate.py` simulates the full stroke and writes [build/reports/validation.json](build/reports/validation.json). With the default parameters:

| Check | Result |
| --- | --- |
| Interference at 31 slider positions including both stops, with the beak both resting and sprung to its limit. Frame, lid, hub, beak, strut and slider pairs (exact B-rep booleans) | **none**. Running clearances 0.25 mm on faces, 0.249 mm at the cam pin. Designed contacts only: beak on hub catch, beak on throat stop, strut preload |
| Back-drive of the slider by jaw torque in the dwell | **0 N per N·m** |
| Max cam pressure angle (blend only; 0° through the drive) | 48° |
| Slider hard stops 0.3 mm past each end; throat stop catches the beak at 2.0° | engaged, no overlap at the seat |
| Slot under the hook (closed); nearest other reachable frame surface; beak below the window edges | 1.28 mm (1.5 mm at the front); 3.0 mm; 0 mm², 1.4 mm clear |
| Chin pull-out (rigid disc, frictionless, worst of straight and ±20°): 3 / 4 / 5 / 6 / 7 mm; 7.5 mm and up | 14.5 / 16.5 / 17.6 / 18.4 / 19.7 N; held |
| In the mouth: blade width × hook height; tool thickness across the tips | 5.0 × 13 mm; 8.45 mm |
| TPU strut: buckling load, clamp cap (back / mid / tips), hold before giving at mid-opening | 29 N; 21 / 13.3 / 8.5 N; 12.0 N |
| Strut at the hard limit (7.95°): end strain, bow vs room, lug stress | 0.34; 3.0 mm in 3.5 mm; 2.6 MPa |
| Detent: deflection / preload / escape force / beam stress | 0.7 mm / 1.5 N / 4.0 N / 6.9 MPa |
| STL meshes; support analysis, all parts | watertight; 0 islands; overhangs ≤ 0.64 mm (rounded bed edges) |
| Thin frame walls | under 4 mm² of frame thinner than 1.6 mm |
| 4 kg fish × 2 dynamic factor, all prying the upper-jaw tip (beak on its hard limit) | cam pin 7.6 MPa, pivot pin 4.7 MPa (interlayer, vs ~20 MPa allowed); jaws 18.0 / 15.8 MPa at their weakest section, including the 5 mm blade (in-plane, vs ~40 MPa) |
| Mass (4 walls, 15% infill) vs displacement | ≈103 g vs 120 g: floats with ≈17 g reserve if the perimeters seal |

![Layer stack](views/drawings/layer_stack.png)

The section shows the stack:
- 3.2 mm frame floor;
- layer 1, 5 mm: the slider, the beak's pivot boss and arm, and the beak's front blade and hook;
- layer 2, 6 mm: the hub, the rear of the beak's jaw and its lug, the strut, and the cam pin;
- 5 mm lid.

The lower jaw is floor plus layer 1 only, rounded top and bottom.

The frame is generated as the **complement of the swept envelopes** of the moving parts, including the beak's whole spring range at every slider position. Where nothing moves in either layer it is solid to the lid; where only layer 2 moves it rises to layer-1 height; and the channel, thumb opening, jaw window and stops are exactly where the motion needs them. Around the closed beak the frame is cut back further, to the 3 mm pinch-relief distance. Slivers under 1.6 mm are removed.

**These are simulations and hand calculations, not test results.** The strut model in particular assumes a TPU 95A modulus of 26 MPa. Printed TPU varies by brand, so the real cap could be 30% either side. Before trusting the tool with a fish, print it and check:
- the slide action, the lock and the detent;
- the beak's give: hook a luggage scale on the beak tip with the jaws locked. It should start to move at roughly 8 N;
- the hold on a small fish: lock the jaws on a 5 mm dowel (or a small fish's chin) and pull it toward the tips with a luggage scale. It should take at least 15 N to get out;
- a static pull on the closed jaws, over grass.

## Tuning for your printer

Everything is parametric in [params.py](params.py). Override from the command line; non-default builds go to `build/custom/<overrides>/`:

```sh
../../.venv/bin/python build.py --set strut_width=1.8        # beak gives too hard: cap ~0.7x
../../.venv/bin/python build.py --set strut_width=2.2        # beak gives too easily: cap ~1.3x
../../.venv/bin/python build.py --set tip_gap=0.8            # very small chins (< 4 mm) slip out
../../.venv/bin/python validate.py --set tpu_modulus=35      # predict forces for a stiffer TPU
../../.venv/bin/python build.py --set slot_clearance=0.3 --set pivot_clearance=0.3   # tight printer
../../.venv/bin/python validate.py --set strut_width=1.8     # re-check any variant
```

The clamp cap, and the pull a small chin needs to escape, both scale roughly with `strut_width`³ and directly with the TPU's modulus. A wider strut (2.1 mm adds about 16%) holds small fish harder, but also squeezes harder. A smaller `tip_gap` holds small chins harder without changing the cap; it reshapes the upper jaw and the lower jaw, so reprint both the upper jaw and the frame. Only the spring STL changes with `strut_width`, so try a few widths with the same PETG parts. `beak_stop_angle` sets how hard the locked beak is pressed onto its stop. Other useful parameters are `open_angle`, `dwell_length`, `detent_bump` and `cam_pin_height`.

## Project layout

| File | Role |
| --- | --- |
| [params.py](params.py) | Every dimension, fit and layer height |
| [fasteners.py](fasteners.py) | M3 bolt and insert inventory |
| [kinematics.py](kinematics.py) | Cam law, stroke, slot path, hub, beak and stop angles, transmission |
| [sweeps.py](sweeps.py) | Swept 2D envelopes of the moving parts, in world and relative frames |
| [parts/](parts) | `jaw.py` (hub, beak, strut and the spring model), `slider.py`, `frame.py` (frame and lid), print poses and materials in `__init__.py` |
| [assembly.py](assembly.py) | Places parts and hardware at any slider position, with the beak resting or sprung |
| [build.py](build.py) | STL (and `--step`) export in print orientation |
| [validate.py](validate.py) | Motion simulation, stops, spring, pinch gaps, chin retention, fasteners, printability, strength, buoyancy |
| [pullout.py](pullout.py) | 2D chin pull-out simulation against the sprung beak |
| [render_views.py](render_views.py) | Renders every view under [views/](views) |
| `shapes.py`, `plot2d.py`, `raster.py` | Planar build123d helpers (corner softening, filleted prisms), matplotlib face drawing, raster wall-thickness queries |

Rebuild everything from the repository root:

```sh
uv run regen fish-lip-gripper            # build, checks, views
uv run regen fish-lip-gripper --only checks
```
