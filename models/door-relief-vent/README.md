# Door relief vent — build123d project

This is a parametric through-door transfer/relief vent, in the style of an aluminium door relief grille. It supplies make-up air to a server cupboard exhausted by a ceiling fan.

The default is sized as **one of a pair**, one in each 400 mm cupboard door, feeding a **Fanco Quiet 150 on low speed**:
- **Cutout:** 233 × 100 mm per vent. The flange is 253 × 120 mm, so each side prints in one piece on a 255 mm bed.
- **Doors:** one print fits any door **33–45 mm** thick.
- **Airflow:** by 2D CFD, the pair delivers about **218 of the fan's 224 m³/h** free-air flow (−2.6 %).

![Room side, installed](views/assembly/installed_room.png)

Two parts clamp the door between them:

- **Louvre face (room side).** A 3 mm cover flange, a sleeve through the cut, 25° round-edged sight-blocking blades with a 4 mm centre mullion, and six bolt bosses (each corner and the centre of each long side).
- **Trim frame (cupboard side).** A 3 mm cover flange whose lip telescopes into the sleeve. M3 cap bolts pass through it and self-tap into printed pilot holes in the louvre's bosses. The heads are recessed 1 mm below the trim face, using the same counterbore as the Sonos mount's joints.

Both flanges extend 10 mm past the cut on every side and have a subtle 1 mm 45° chamfer on the outer edge. Each stands 3 mm proud of the door, and the bolt heads sit below the cupboard-side face.

| Part (per vent) | Size (X × Y × print height) |
| --- | --- |
| `louvre-face` | 253 × 120 × 35.2 mm |
| `trim-frame` | 253 × 120 × 19.8 mm |

![Exploded](views/assembly/exploded.png)

## Airflow

The fan's pressure curve is digitised from the Fanco datasheet into [`airflow.py`](airflow.py). The low-speed curve falls steeply near free air: 224 m³/h at 0 Pa and 212 m³/h at 9 Pa. Each pascal of vent resistance therefore costs only about 1.3 m³/h.

![Fan operating point](views/drawings/fan_curve.png)

### Aerodynamic model

[`aero.py`](aero.py) models the vent in two parts.

**Louvre bank (2D CFD).** A YZ section through the full bore height is simulated with [`tools/lbm2d.py`](../../tools/lbm2d.py), a NumPy lattice-Boltzmann solver.
- **Geometry:** it includes every blade and both sleeve walls, built from the same `VentParams` as the CAD.
- **Flow:** the real Reynolds number (about 970), with a Smagorinsky LES model, run periodic and body-force driven, and time-averaged because the blades shed vortices.
- **Validation:** the solver is within 1–3.5 % of the exact pressure gradient for laminar channel flow.
- **Grid:** 0.25 mm cells, scaled by a grid-convergence factor; on the cascade test, loss fell 0.68 → 0.55 → 0.51 at 40/60/80 cells per pitch.

**Duct losses (standard correlations).** These are based on bore velocity:
- **Entry from the room:** K = 0.5.
- **Contraction into the trim lip:** K = 0.08.
- **Exit jet dumped into the cupboard:** K = 1.15.

**Operating point.** The total system curve is intersected with the fan curve.

Treat absolute pressures as ±25 %. Differences between blade designs are more reliable than the absolute values. The model covers the vents only: the fan's own grille and duct and any door undercut are not included, and an undercut only adds make-up air.

The design study (`python aero.py --bore`, results in `build/reports/aero-bore-study.json`) compares blade shapes at equal sight-blocking (0.5 mm overlap) within the depth the door range allows:

| Blades | Pitch / gap | Louvre K | Pair ΔP | Delivered (low) |
| --- | --- | --- | --- | --- |
| 35°, square | 12.2 / 8.8 mm | 6.13 | 9.9 Pa | 211.6 m³/h |
| 30°, square (original) | 10.0 / 7.5 mm | 3.94 | 7.2 Pa | 214.9 m³/h |
| 30°, round | 9.4 / 6.9 mm | 2.79 | 5.7 Pa | 216.6 m³/h |
| 25°, square | 8.3 / 6.3 mm | 2.28 | 5.1 Pa | 217.4 m³/h |
| **25°, round (default)** | **7.7 / 5.8 mm** | **1.73** | **4.4 Pa** | **218.3 m³/h** |
| 20°, square | 6.6 / 5.0 mm | 1.49 | 4.1 Pa | 218.7 m³/h |
| 20°, round | 6.1 / 4.5 mm | 1.21 | 3.7 Pa | 219.1 m³/h |

40° and 45° blades separated so heavily that the solver did not converge.

What the study found:

- **Turning costs more than gap width.** The sleeve walls force the deflected flow back to axial, so loss grows quickly with blade angle even though steeper blades have wider gaps.
- **Rounded blade ends** cut the louvre loss by about a quarter at the same angle.
- **The original vent was not badly restricted.** It cost about 4 % of the fan's low-speed flow. The 25° round blades cut its pressure drop by 40 % (7.2 → 4.4 Pa) and recover about 3.4 m³/h.
- **20° gains under 1 m³/h more,** which is within the model's uncertainty. It would leave a 4.5 mm gap that traps more dust, and 15 blades per vent instead of 12.
- **What remains is mostly the exit jet.** At 1.2 of K_total 3.5, it is unavoidable for a vent dumping into a cupboard.
- **Other changes gain 0.1–0.4 m³/h.** A thinner trim lip or a rounded entry edge is not worth weakening the parts.

![Blade study gallery](views/drawings/louvre_flow_study.png)

The gallery shows every converged design from the study on one colour scale, ordered from the lowest delivered airflow to the highest. Steep blades leave fast, narrow jets with large slow wakes behind them. Shallow, rounded blades spread the flow more evenly across each slot.

![Streamlines, original vs current](views/drawings/louvre_streamlines.png)

The streamline close-up shows why. The original's square ends shed separated, recirculating bubbles that fill about half of each slot, so the air squeezes through a jet half the slot wide. The 25° rounded blades leave only thin pockets.

![Air speed through the louvre](views/drawings/louvre_flow.png)

`aero.py --bore` saves each case's time-averaged field to `build/reports/flow/`. The three flow views render from those files, so `regen` redraws them without re-running the CFD.

### Size

For a pair of 233 mm wide vents with the default blades, on low speed (CFD-calibrated):

| Cutout height | Flange | Bore velocity | Vent ΔP | Delivered |
| --- | --- | --- | --- | --- |
| 80 mm | 253 × 100 | 1.85 m/s | 7.2 Pa | 214.9 m³/h (−4 %) |
| 90 mm | 253 × 110 | 1.62 m/s | 5.5 Pa | 216.9 m³/h (−3 %) |
| **100 mm** | **253 × 120** | **1.45 m/s** | **4.4 Pa** | **218.3 m³/h (−2.6 %)** |
| 110 mm | 253 × 130 | 1.31 m/s | 3.5 Pa | 219.3 m³/h (−2 %) |

With the optimised blades, an 80 mm cutout delivers what the original blades delivered at 100 mm. Set `cutout_height=80` for a slimmer vent at the same airflow. A single vent of the default size on its own would deliver about 198 m³/h.

The validator writes both the textbook estimate (`airflow.py`) and the CFD figures (`airflow.cfd`) to `build/reports/assembly-check.json`.

## Louvres

- **Blades:** 1.2 mm thick (three 0.4 mm lines), 25° from the door normal, at a 7.7 mm pitch, 16.1 mm deep, with semicircular ends (`louvre_edge='round'`).
- **Sight line:** neighbouring blades overlap by 0.5 mm when viewed head-on. Rounded ends narrow each blade's shadow, so the blade depth accounts for that. The validator casts rays through the vent; none pass straight through, and none pass at 15° downward.
- **Free gap:** 5.8 mm, measured normal to the blades.
- **Direction:** the slots rise toward the cupboard, so a standing person looking down at a low vent sees blades. For a vent above eye level, set `louvre_angle=-25`.

### Optional kick protection

The default has flush blades for maximum airflow. If the vents get knocked, the design has a kick guard: the blades recess behind the face and flush guard bars stop a shoe toe before it reaches them. Enable it with:

```sh
../../.venv/bin/python build.py --set blade_inset=5 --set face_flange_thickness=10 \
  --set kick_toe_radius=40 --set support_mullion_width=5 --set louvre_blade_thickness=1.6 \
  --set louvre_edge=square --set louvre_pitch=8.3 --set cutout_height=110
```

That spaces five 5 mm bars so a 40 mm-radius toe stops short of the blades. Recessed blades must use square ends: a rounded end would start in mid-air as an unsupported overhang. The bars and thicker blades cost throat area, so the command adds 10 mm of `cutout_height` to compensate. Use the same `--set` options with `validate.py`. The validator then checks the toe probe and draws `views/drawings/kick_guard.svg`. Recessed blades start in mid-air, so their flat fronts print as bridges between the bars; the print check below confirms those bridges are anchored and within 40 mm.

## Door thickness range

The same prints fit every door from `door_thickness_min` (33 mm) to `door_thickness_max` (45 mm):

- **Louvre sleeve.** It's sized for the thinnest door, so its end always stops at least 0.8 mm short of the cupboard face. The flanges therefore always clamp the door.
- **Trim lip.** It's 16.8 mm long and telescopes inside the sleeve bore. It overlaps the sleeve by 4 mm on a 45 mm door.
- **Bolts.** The M3 × 20 bolts take up the difference. Each boss has an 8 mm self-tapping zone, with a Ø3.3 mm clearance hole below it for the extra length on thinner doors.

| Door | Sleeve-end gap (and pad gap) | Lip overlap | Bolt past boss top | Thread engaged |
| --- | --- | --- | --- | --- |
| 33 mm | 0.8 mm | 16.0 mm | 17.2 mm | 8.0 mm (full tap zone) |
| 35 mm | 2.8 mm | 14.0 mm | 15.2 mm | 8.0 mm (full tap zone) |
| 45 mm | 12.8 mm | 4.0 mm | 5.2 mm | 5.2 mm |

![Bolt stack on 33 and 45 mm doors](views/drawings/bolt_stack.svg)

### Limits on the range

**Bolt length.** The range is `bolt_length` − 2 mm (trim under the head) − 5 mm (minimum self-tapped thread engagement) − 0.8 mm (minimum gap).

| Bolt | Maximum range |
| --- | --- |
| M3 × 10 | 2.2 mm |
| M3 × 16 | 8.2 mm |
| M3 × 20 | 12.2 mm (the default 33–45 mm) |
| M3 × 25 | 14.1 mm (33–47.1 mm); the bolts would allow 17.2 mm, but past that the trim lip reaches the blades on the thinnest door |

If you ask for a range the bolts can't cover, `build.py` stops and reports the bolt length you would need.

**Blade depth.** On the thinnest door the trim lip must also clear the blades, which needs 2 × `door_thickness_min` − `door_thickness_max` ≥ about 18.9 mm.

`door_thickness` (default 35 mm) only places the trim for the views and checks. It doesn't change the printed parts.

## Hardware (per vent; double it for the pair)

These are the same M3 parts as the Sonos Era 100 mount ([`fasteners.py`](fasteners.py) uses the values measured there):

- **6 × M3 × 20 mm cap-head bolts.** There is one near each corner (X = ±105.1 mm) and one at the centre of each long side (X = 0), all at Y = ±45 mm. Each head is recessed in a Ø5.8 × 4.0 mm counterbore, matching the Sonos mount's joints: 1 mm below the trim face with 2 mm of material under it. The 3 mm flange can't hold that recess alone, so a 3 mm pad behind each bolt makes up the depth. The pad sits in a matching pocket, 0.5 mm clear all round, in the top of the louvre's boss. That puts each boss top 3 mm deeper, so the pad gap equals the sleeve-end gap on every door. The centre bolts pull the flanges flat against a door that isn't perfectly flat, over what would otherwise be a 210 mm unsupported span; set `max_bolt_spacing=220` for corner bolts only. `bolt_counterbore_depth=0` seats the heads on the face instead (no pads); a uniformly thick trim also works, e.g. `trim_flange_thickness=6`.
- **No inserts.** Each bolt self-taps into the boss (`fixing='tap'`):
  - **Pilot:** Ø2.5 × 8 mm (`tap_hole_diameter`, `tap_length`), at the bottom of each boss pocket, with a 0.5 mm lead-in chamfer. It prints vertically, so the bore is round.
  - **Clearance below:** Ø3.3 mm, so a long bolt on a thin door cuts only 8 mm of thread.
  - **Boss wall:** the Ø8 mm boss leaves 2.75 mm of plastic around the pilot.
  - **Engagement:** at least 5 mm (`min_thread_engagement`), reached on the thickest door. If your bolts are hard to start, drive each one in and out once before final assembly; if they strip, try `tap_hole_diameter=2.4`.
  - **Inserts instead:** `fixing=insert` restores brass heat-set inserts (Ø4.0 × 6.7 mm pilots); use it with `min_thread_engagement=4.5`.

## Fit and tolerances

| Interface | Clearance | Why |
| --- | --- | --- |
| Sleeve to door cut | 1.0 mm per side | Allows for hand-cut openings. With the sleeve pushed fully to one side, the flange still covers 9 mm |
| Cut corners | Sleeve corner R5 | Drilled corners up to Ø10 mm, or square corners |
| Sleeve end to cupboard face (`min_clamp_gap`) | ≥ 0.8 mm | On the thinnest door; the flanges clamp the door before the sleeve bottoms out |
| Trim lip in bore | 0.3 mm per side, ≥ 4 mm overlap | Sliding fit across the door range; notched 0.5 mm clear of each boss |
| Bolt clearance / head recess | Ø3.3 / Ø5.8 × 4.0 mm | For a Ø2.9 mm thread and a Ø5.5 × 3.0 mm cap head (Sonos joint sizes) |
| Bolt pad in boss pocket | 0.5 mm radial | The pad never bears on the boss; the gap below it equals the sleeve-end gap |

The [cutout plan](views/drawings/cutout_plan.svg) gives the hole to cut. On a 400 mm door, a 233 mm cutout leaves 83 mm of door on each side.

## Printing

Both parts print face-down with no supports, so the bed forms the room and cupboard faces:

- **Orientation:** the room or cupboard face sits on the bed; the sleeve or lip builds upward.
- **Blades:** these are 25° overhangs. Their rounded ends start on the bed.
- **Boss undersides:** these are 45° overhangs.
- **Head recesses:** the counterbore opens on the bed. Its floor uses a two-step bridging layer (rectangle, then square) so nothing is unsupported. The bolt pads build upward off the back of the flange.
- **Boss pockets and tap holes:** these open at the top of the louvre print. The only overhangs are 0.4 mm ledges where each tap zone steps out to the clearance hole below it.
- **Flat top edge:** a blade ending within `min_face_slit` (2 mm) of the top bore wall would leave a sub-millimetre wedge slit at the face. That passes no useful air and prints as a groove across the face, so the gap is filled flat.

### Print check

The validator slices each exported part into 0.2 mm layers, as a slicer would, using [`tools/cad_printability.py`](../../tools/cad_printability.py). It rasterises every layer, discards anything narrower than one 0.4 mm extrusion line (which a slicer cannot print), and flags material not resting on the layer below within a 45° step. Each flagged region is classified:

- **Island:** touches nothing below; needs support.
- **Bridge:** anchored on two or more sides; its span is measured.
- **Cantilever:** anchored on one side; its reach is measured.

| Part | Islands | Bridges | Worst cantilever |
| --- | --- | --- | --- |
| `louvre-face` | 0 | 0 | none |
| `trim-frame` | 0 | 0 | 1.3 mm (head-recess bridging steps) |

The check fails on any island, any cantilever over 2 mm, or any bridge over 40 mm. Support maps are drawn in `views/print/` (run `render_print_checks.py` after `build.py`).

The validator also checks that each part fits the 255 mm bed with a 1 mm margin (`print_bed`, `bed_margin`). That margin leaves no room for a brim, so prefer PETG, which prints flat without one. PETG or ASA is also preferable to PLA when the cupboard runs warm. Orient the bridging and perimeter seams wherever suits your slicer; the face is the bed surface.

![Print layout](views/assembly/print_layout.png)

## Installation (each door)

1. Cut the door to the [cutout plan](views/drawings/cutout_plan.svg), 233 × 100 mm. Any door from 33 to 45 mm thick works.
2. Optionally, run each bolt into its boss once to cut the thread, then back it out.
3. From the room side, push the louvre face into the cut.
4. From the cupboard side, fit the trim so its lip enters the sleeve. Fit the six bolts and tighten them evenly, corners first.

## Parameters

All dimensions are in [`params.py`](params.py) (`VentParams`). Override any value from the command line:

```sh
cd models/door-relief-vent
../../.venv/bin/python build.py --set cutout_height=100
../../.venv/bin/python build.py --set cutout_width=300 --set cutout_height=150   # splits into 4 parts
../../.venv/bin/python validate.py --set door_thickness=44 --no-sweep          # check fit on a 44 mm door
```

Non-default parameter sets export to `build/custom/<overrides>/`, which git ignores.

| Group | Parameters |
| --- | --- |
| Size | `cutout_width`, `cutout_height`, `cutout_corner_radius`, `flange_overlap` |
| Airflow | `vents_in_parallel`, plus the fan curve, `DESIGN_SPEED` and targets in `airflow.py` |
| Door range | `door_thickness_min`, `door_thickness_max`, `bolt_length`, `min_thread_engagement` |
| Fit | `cut_clearance`, `min_clamp_gap`, `lip_clearance`, `lip_engagement`, `rib_clearance` |
| Louvres | `louvre_pitch`, `louvre_angle`, `louvre_edge`, `louvre_blade_thickness`, `louvre_sight_overlap` |
| Kick guard | `blade_inset`, `face_flange_thickness`, `support_mullion_width`, `kick_toe_radius`, `kick_margin`, `face_edge_chamfer` |
| Printing | `print_bed`, `bed_margin`, `split` (`auto`/`always`/`never`) |

**Larger vents.** If the flange won't fit the usable bed, the louvre face splits at a centre mullion into two halves joined by a sliding tongue and groove. The [seam joint drawing](views/drawings/seam_joint.py) shows that joint, but only renders for split variants. The trim splits at a seam offset from the louvre seam, so its lip spans and aligns the halves.

**Bolt layout.**
- One-piece vents get a bolt near each corner, plus extra bolts where corners are more than `max_bolt_spacing` (220 mm) apart.
- Split vents get an even number of bolts per long wall plus one per short wall, so each half has at least three.

**Validation coverage.**
- Every door-dependent check is run on the thinnest, installed and thickest door: interference, clamp gap, lip overlap, bolt clash and bottoming, and thread engagement.
- The parameter sweep also covers a 31–41 mm door range, M3 × 10 bolts on a 34–36 mm range, 200 × 100 to 400 × 200 mm cutouts (including split variants), inverted blades and the original 45° blades.

## Project layout

| Location | Responsibility |
| --- | --- |
| `params.py` | `VentParams` dataclass, derived geometry, fixing and seam layout |
| `airflow.py` | Fan curve, throat area, textbook pressure-drop estimate and operating point |
| `aero.py` | 2D CFD louvre model (full bore height), duct losses, fan operating point and blade design study |
| `fasteners.py` | M3 bolt, counterbore and heat-set insert sizes |
| `parts/louvre.py` | Louvre face: flange, sleeve, blades, mullions, bosses, optional split and tongue/groove |
| `parts/trim.py` | Trim frame: flange, telescoping lip, bolt ears, optional bridged counterbores and staggered seams |
| `parts/__init__.py` | Part registry for a parameter set and print orientation |
| `assembly.py` | Installed placement with bolts (and inserts when used) and a door dummy |
| `build.py` | STL (optional STEP) export with print-bed checks |
| `validate.py` | Interference, fit, door-range, fixing, kick-guard, sight-line, overhang, airflow and export checks plus parameter sweep; writes `build/reports/assembly-check.json` |
| `views/assembly/` | Shaded views, one script per PNG |
| `views/drawings/` | Section drawings measured from CAD, the fan-curve chart and the CFD flow field |
| `views/print/` | Layer-by-layer print support maps (`render_print_checks.py`) |

Parts are modelled in installed coordinates: X is width, Y is up, Z = 0 is the room-side door face, and +Z points into the cupboard. `print_pose()` turns each part face-down for export.

## Rebuild

```sh
uv run regen door-relief-vent            # build, checks, views
uv run regen door-relief-vent --only checks
../../.venv/bin/python aero.py --bore        # CFD design study (~20 min in parallel); not part of regen
```

## Not yet verified physically

- **Self-tapping fit.** The Ø2.5 pilot is the usual size for M3 into printed PETG, but printers vary. Check the first boss before tightening the rest.
- **M3 × 20 bolts.** These are assumed to be on hand, since the Sonos README mentions 20 mm bolts.
- **Fits and strength.** The printed fits (lip in bore), the 3 mm flanges and the 1.2 mm flush blades have not been test-printed or load-tested.
- **Airflow.** The fan curve is read off the datasheet chart. The vent losses come from a 2D CFD model plus standard duct correlations, not a measured pressure drop. The model ignores the end walls in the width direction and the fan's own duct.
