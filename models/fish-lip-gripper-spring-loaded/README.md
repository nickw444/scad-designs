# Fish lip gripper, spring-loaded

A squeeze-to-open lip gripper that closes on its own, in the style of the floating plastic grips sold in tackle shops (for example the [Pryml Lip Grip](https://www.bcf.com.au/p/pryml-lip-grip/563999.html)). Squeeze the trigger to open the jaws; let go and a printed **TPU 95A band** snaps them shut. It prints **without supports** in PETG, plus the one TPU part, and assembles with **four M3 × 10 mm bolts and heat-set inserts**. No metal spring is needed.

It is the companion to the thumb-slide, cam-locking [fish lip gripper](../fish-lip-gripper/README.md). It reuses that design's slim square hook and ridge, and is checked with the same pinch, pull-out and interference tools. The tool is 186 mm long, weighs about 80 g, and only a **6 mm wide** upper jaw goes into the fish's mouth.

![Closed](views/assembly/closed.png)

| Trigger squeezed | Cover removed |
| --- | --- |
| ![Open](views/assembly/open.png) | ![Mechanism](views/assembly/mechanism.png) |

## Shape

The outline is built round the way the lever moves. Every point on the lever keeps its distance from the butt pivot, so the body's edges where the lever passes are arcs about the pivot:
- **the head's front and the loop's back wall:** one 115 mm arc, leaning back as it rises;
- **the head's back:** an 87 mm arc, just clear of the finger hook;
- **the heel:** a 15 mm arc round the pivot.

Arcs about the pivot are parallel to the motion everywhere, so nothing can shear across them. Between them, the domed head, the palm swell along the handle, the rounded butt, and the underside sweeping into the lower jaw are smooth curves.

The curves are drawn as splines but built from chains of tangent arcs (biarcs, within a fraction of a millimetre of the spline). OCCT reliably rounds edges along arcs, but not along long splines of varying curvature.

## How it works

![Motion sequence](views/drawings/motion_sequence.png)

- **One moving part.** The lever pivots on a pin at the butt of the handle. From there it runs forward under the handle as the trigger, rises through the head, and comes out over the loop as the upper jaw, which ends in a square hook. Squeezing the trigger up turns the lever 11°, which lifts the upper jaw about 32 mm at the tips.
- **The lower jaw is fixed.** It is part of the frame and sits under the fish's chin, so a hanging fish's weight bears on a rigid jaw, not on the spring.
- **The band closes it.** A loop of TPU 95A runs from a post on a horn above the pivot, forward along the inside of the handle, to a post on the frame. Opening swings the horn back and stretches the band; the band's pull, above the pivot, turns the lever closed. The lever rests on a closing stop under the riser, so the hook sits 1.2 mm above the lower jaw's ridge and the band stays stretched.
- **A pull can't open it.** The pivot is about 160 mm behind the hook and almost level with it. A fish pulling straight out of the loop pulls nearly through the pivot, so it has almost no leverage against the band: it would take about 380 N to open the jaws that way. In practice a chin can only get out by wedging the jaws apart (below).
- **Hard stops** at both ends: the riser's foot rests on a block in the head when closed, and the horn meets a block in the butt at full squeeze. The trigger then lies flat 1.5 mm under the handle.

![Spring](views/drawings/spring.png)

| | Closed (empty) | Fully open |
| --- | --- | --- |
| Band strain / stress | 13 % / 3.4 MPa | 20 % / 5.2 MPa |
| Clamp on a lip, mid-loop / at the hook | 11.6 / 9.9 N | 17.4 / 14.8 N |
| Squeeze on the trigger | 28 N | 42 N |

## Fit: small mouths and small hands

![Jaw tips](views/assembly/jaw_tips.png)

- **In the mouth:** only the upper jaw, the lever's 6 mm layer, goes into the mouth. It ends in a square hook 11.9 mm tall. The lower jaw stays outside under the chin and is 9.7 mm thick (the floor plus the mechanism layer); the tool is 9.7 mm thick across the jaws.
- **In the hand:** the trigger is the lever thickened to 11.25 mm where the fingers wrap it, with three shallow finger grooves and a finger hook at the front. The handle above it carries the palm. The grip span is 46 mm closed and 36 mm fully squeezed. The fingers travel 3.5–15 mm, about 11 mm at their centre.
- **Opening:** 32.5 mm at the tips, 35 mm at the mouth of the loop. The loop itself is 13 mm tall and 39 mm deep.

## Kind to the fish

- **No scissoring.** The hook's flat underside closes face to face onto the ridge on the lower jaw and stops 1.2 mm short of it. The jaws never pass each other.
- **No pinch points.** At every angle, nothing a lip can reach comes within **3.0 mm** of the moving jaw (3.0 mm measured), apart from that slot. Where the upper jaw comes out between the floor and cover plates at the head, the walls are cut back 3 mm from its sweep.
- **Limited clamp.** The band sets the force: 10–12 N on an empty jaw, and at most 17.4 N mid-loop on a lip thick enough to hold the jaws fully open. A squeeze on the trigger only ever opens the jaws.

## Holding small fish

![Retention](views/drawings/retention.png)

[`pullout.py`](pullout.py) models the chin as a rigid disc, frictionless, pulled straight out and 20° up and down. It steps the lever open against the band until the chin gets out, and reports the weakest of the three pulls:

| Chin | 3 mm | 4 mm | 5 mm | 6 mm | 7 mm | 8 mm | 10 mm | 12 mm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pull to escape (N) | 23.1 | 25.6 | 33.6 | 34.3 | 34.1 | 39.1 | 32.5 | 31.4 |

That is 1.5–2.5 times the 15 N target (about three times a 0.5 kg snapper's weight). These grips have no lock, so very large fish, or fish held vertically, rely on the band alone.

## Printed parts

| STL | Material | Print face down | Size (mm) | Notes |
| --- | --- | --- | --- | --- |
| [fish-lip-gripper-spring-loaded-frame.stl](build/fish-lip-gripper-spring-loaded-frame.stl) | PETG | Floor | 186 × 77 × 9.7 | Handle, head and fixed lower jaw; pivot pin, band post, insert posts |
| [fish-lip-gripper-spring-loaded-cover.stl](build/fish-lip-gripper-spring-loaded-cover.stl) | PETG | Inner (mating) face | 136 × 77 × 5 | Counterbores open upward |
| [fish-lip-gripper-spring-loaded-lever.stl](build/fish-lip-gripper-spring-loaded-lever.stl) | PETG | Frame-side face | 174 × 53 × 11.25 | Trigger, riser, upper jaw; the band post and thick trigger stand up |
| [fish-lip-gripper-spring-loaded-band.stl](build/fish-lip-gripper-spring-loaded-band.stl) (and the soft, firm and extra-firm options) | **TPU 95A** | Either face | 58 × 14 × 3.5 | Closed loop, 2.8 mm strands |

![Print layout](views/assembly/print_layout.png)

The support analysis finds no islands on any part. The largest overhang is 0.8 mm, on the frame's rounded bed edges.

| Part | Walls | Top/bottom | Infill |
| --- | --- | --- | --- |
| Lever | 6 | 6 | 40 % gyroid |
| Frame, cover | 4 | 5 | 10–15 % gyroid |
| Band (TPU 95A) | 3 | 3 | 100 %, 20–25 mm/s |

## Hardware

| Qty | Item | Where |
| ---: | --- | --- |
| 4 | M3 heat-set insert (Ø4.4 × 5.7 mm) | Top of the pivot pin, top of the band's frame post, two posts in the head |
| 4 | M3 × 10 mm cap-head bolt | Through the cover into the inserts |

Insert walls are at least 1.8 mm, and every counterbore is at least 7 mm from the cover's edge.

## Assembly

![Exploded](views/assembly/exploded.png)

1. Press the four inserts into the frame: the pivot pin, the band post, and the two head posts.
2. Drop the lever onto the pivot pin, frame side down, and let it rest closed.
3. Loop the band over the lever's horn post, stretch it forward about 8 mm, and drop it over the frame's post. It sits above the lever's thin horn plate.
4. Fit the cover and the four bolts.
5. Squeeze and release a few times. The jaws should snap shut, and the hook should come to rest just above the lower jaw's ridge.

## Validation

`validate.py` writes [build/reports/validation.json](build/reports/validation.json). With the default parameters:

| Check | Result |
| --- | --- |
| Interference, frame / cover / lever / band, 12 angles closed to the hard stop (exact B-rep) | none; running clearance 0.25 mm; the lever touches the frame only at its two stops |
| Stops: overlap 0.4° past each | 18 mm³ (closing), 6 mm³ (opening): both engage |
| Fish pinch: slot under the hook; nearest other reachable frame | 1.2 mm (face to face); 3.0 mm |
| Chin pull-out, 3–12 mm, worst of three pull angles | 23.1–39.1 N |
| Band: strain, stress, clamp, squeeze | see the table above; strain capped at 30 % |
| Strength, 4 kg × 2 at the hook | upper jaw 18.3 MPa, lower jaw 10.8 MPa (in-plane, vs ~40); pivot pin 1.6 MPa; horn plate 10.3 MPa; horn post 4.6 MPa (across layers, vs ~20) |
| STL meshes, supports | watertight; no islands; overhangs ≤ 0.8 mm |
| Mass vs displacement (15 % infill) | ≈80 g vs 83 g: floats with only ≈4 g reserve |

**These are simulations and hand calculations, not test results.** Two to watch:

- **The band will relax.** TPU held stretched loses some force over the first days and weeks, so the closing force will drop somewhat. The band is cheap and quick to swap (take the cover off), so print a spare. If it gets soft, print a shorter one: raise `band_preload`.
- **Buoyancy is marginal.** It only just floats. Print the frame and cover with 10 % infill and keep the perimeters sealed, or fit the lanyard.

## Band options

Four bands come with the build. They are the same loop printed at different lengths, so each goes on with a different stretch, and they fit the same parts. Swap them with the cover off.

| Band (STL) | Printed length | Stretch closed → open | Clamp at the hook | Clamp mid-loop | Squeeze on the trigger | Pull to free a 3 / 5 / 8 mm chin |
| --- | ---: | --- | --- | --- | --- | --- |
| `…-band-soft` | 59.7 mm | 10 → 17 % | 7.6 → 12.4 N | 8.9 → 14.6 N | 21 → 35 N | 18 / 26 / 30 N |
| `…-band` (standard) | 58.0 mm | 13 → 20 % | 9.9 → 14.8 N | 11.6 → 17.4 N | 28 → 42 N | 23 / 34 / 39 N |
| `…-band-firm` | 56.4 mm | 16 → 23 % | 12.1 → 17.2 N | 14.3 → 20.2 N | 34 → 49 N | 28 / 41 / 48 N |
| `…-band-extra-firm` | 54.9 mm | 19 → 27 % | 14.4 → 19.5 N | 17.0 → 23.0 N | 41 → 55 N | 34 / 49 / 57 N |

The first figure in each pair is with the jaws just closed on something; the second is with them held fully open.

- **Soft:** the gentlest on the fish and the easiest squeeze. Every chin still needs more than the 15 N target to pull free.
- **Standard:** the default.
- **Firm and extra-firm:** these go past the 20 N clamp limit used for the standard band when something holds the jaws fully open. They are meant for a TPU that turns out softer than the assumed 26 MPa, or for a band that has relaxed with use.

Tell them apart by length: about 1.5 mm between each. Measure across the loop with calipers, or print each in a different colour. The forces scale directly with the TPU's stiffness, so try the standard band first and check it with a luggage scale (see Validation).

## Tuning

Everything is in [params.py](params.py). Non-default builds go to `build/custom/<overrides>/`:

```sh
../../.venv/bin/python build.py band --set band_preload=0.16   # firmer grip (and squeeze), or a relaxed band
../../.venv/bin/python build.py band --set band_preload=0.10   # gentler
../../.venv/bin/python validate.py --set tpu_modulus=35         # predict forces for a stiffer TPU
```

`band_preload` only changes the band's printed length, so the other parts stay the same. Grip, clamp and squeeze all scale with it, and with the TPU's modulus.

## Project layout

| File | Role |
| --- | --- |
| [params.py](params.py) | Every dimension, fit and layer height |
| [kinematics.py](kinematics.py) | Lever rotation; band stretch, force and torque; clamp and trigger forces |
| [sweeps.py](sweeps.py) | Swept envelopes of the lever and band |
| [parts/](parts) | `lever.py`, `band.py`, `frame.py` (frame and cover), print poses in `__init__.py` |
| [assembly.py](assembly.py), [build.py](build.py), [validate.py](validate.py), [pullout.py](pullout.py) | Assembly, STL export, checks, chin pull-out |
| [render_views.py](render_views.py) | Every view under [views/](views) |

```sh
uv run regen fish-lip-gripper-spring-loaded
```
