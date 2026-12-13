# Fishing line spooler / stripper

A build123d spooler that clamps to a table edge and does two jobs on one spindle:

1. **Fill a reel.** A fresh filler spool sits on the spindle. A **brake dial** sets the drag, so the line feeds onto your reel under steady tension.
2. **Strip a reel.** Put a **printed take-up spool** on the spindle and drive it from behind with a **cordless drill** (8 mm hex stub) or the **printed crank**. With the bail open, the old line peels straight off the reel onto the spool.
3. **Keep line on printed spools, wound evenly.** An optional **level-wind guide** sweeps the line across the spool's barrel once out and back per turn (a cross-wind, like a factory spool). Used with step 2 it saves the line instead of piling it up; see [Level-wind guide](#level-wind-guide).

Shop spools are centred on the spindle by bore size: bores of 9.5–57 mm fit with no gaps in the range (see [Fitting shop spools](#fitting-shop-spools)). The printed spools key onto the spindle's hex and swap in seconds, so you can keep spare lines wound and labelled. Everything prints in PETG with **no supports**: 16 parts, 4 more for the level-wind guide, plus as many spools as you like. The only hardware is **eleven M3 bolts and one M3 heat-set insert**, all in the stand and guide. Ten bolts cut their own thread in printed pilot holes; the one insert is in the collar, whose thumbscrew you undo at every spool change. No springs, bearings, nuts or felt, and the spools and crank need no hardware at all.

![Filling a reel](views/assembly/fill_reel.png)

| Stripping a reel (crank or drill) | Drive side: stub, crank, brake dial |
| --- | --- |
| ![Strip](views/assembly/strip_reel.png) | ![Rear](views/assembly/rear.png) |

The commercial tools and printable designs this draws on, and the fit and strength data used, are in [RESEARCH.md](RESEARCH.md). To build one, follow the illustrated [assembly guide](ASSEMBLY.md).

## How it works

![Section](views/drawings/section.png)

**Stand.** Two 8 mm side plates, 22 mm apart, are one profile extruded across the spindle axis. Each prints flat on its outer face, so every bore is a vertical hole. Line pull, the clamp load and the brake load all bend the plates in the plane of their layers. A C-shaped lower jaw hooks under the table edge. A printed screw (Ø16, 45° flanks) runs in a printed nut block keyed into both plates and clamps tables 10–45 mm thick. The spindle sits 45 mm beyond the edge and 64 mm above the table. So a drill handle hangs down past the edge, the crank clears the table, and filler spools up to about Ø150 fit.

**Rotor.** These parts all turn together:

- **Spindle.** An 8 mm across-flats hex bar, printed lying on a flat so its layers run along the axis. It fits 10 mm spool bores bare, like Berkley filler spools. Its 9.24 mm across corners fit any 10 or 13 mm chuck.
- **Sleeve.** Prints flange-down. Its Ø36 flange is the spool backstop. Its Ø18 journal runs in both plates with 0.3 mm clearance. Its threaded tail takes the **cap nut**.
- **Lugs.** Two lugs on the spindle sit in a slot across the sleeve's tail. The cap nut screws over them, so the spindle can't move either way along its axis.
- **Clamp load.** The collar pushes the spool against the backstop, and that load closes through spindle → lugs → sleeve. Clamping a spool adds **no** drag.
- **Drum ring.** Keyed to the sleeve between the plates; it is the brake drum.

**Brake.**

![Brake](views/drawings/brake_slice.png)

- **The leaf.** The brake is a 3.5 mm PETG leaf cut free in the front plate. It stands 28 mm tall, reaching back into the gap. Its root is the anchor block near the table edge. Halfway along, a shoe sits 0.5 mm over the drum. That gap is 0.8 mm in use, once the shoe has pushed the rotor down through its journal clearance.
- **The dial.** A spiral cam on the end of the leaf is turned by the **brake dial** on the rear plate. The leaf bends in the plane of its layers, at no more than 8.7 MPa.
  - The cam rises fast over the first 60°, which closes the gap.
  - Over the next 240° it rises slowly, which sets the drag.
  - A lug on the dial runs in a 300° groove, so the dial stops at both ends of its range.
- **It holds its setting.** The spiral is shallow, so the leaf can't turn the dial back: the friction moment is 1.34× the back-driving moment even at μ = 0.2.
- **Dial 0 is free spin**, for stripping a reel with no drag.

![Drag curve](views/drawings/drag_curve.png)

| Dial | Line tension (full / nearly empty printed spool, μ 0.3) | Use |
| --- | --- | --- |
| 0–95° | 0 (free spin) | Stripping a reel with the drill or crank |
| ≈150° | 2.2 / 3.7 N | Mono and fluorocarbon (Shimano: 1.5–3 N) |
| ≈220° | 5 / 8.5 N | Braid (Shimano: 3.9–5.9 N) |
| 300° | 8.3 / 14 N | Heavy braid, or to lock the spool for face-feeding |

PETG-on-PETG friction has no reliable published value, so the curve shows μ 0.2–0.4 as a band. Read the dial as relative, and set it by feel: pull the line, then turn the dial up until the pull feels right. Line tension also rises as a spool empties, at the same drag, the same as on any drag spooler. Shimano suggests easing off for the last third of the spool.

## Fitting shop spools

![Shop spools](views/assembly/shop_spools.png)

A shop spool goes on between the backstop and the collar. A pair of identical cones, one from each side, wedges into its bore and centres it on the spindle. The cone is shallow, its flank 30° off its base, so one shape covers small and bulk bores and still leaves room for a wide spool. Pick by the bore:

| Bore | Adapter | Centring | Room for spool width | Typical spools |
| --- | --- | --- | --- | --- |
| 9.5–11 mm | None: the spool sits on the bare hex | Within 0.9 mm (the hex corners are Ø9.24) | Up to 88 mm | Small US filler spools (Berkley about 10 mm) |
| 11.5–57 mm | **Cones** ×2 | Within 0.15 mm (the cones are a snug fit on the hex) | 55 mm at an 11.5 mm bore, rising to about 81 mm at 57 mm | Filler and 300 yd spools, the Japanese Ø16 standard, bulk and 1/4–1 lb spools |

1. Slide on a cone, point first.
2. Push the spool onto it.
3. Slide the second cone on, point into the bore.
4. Push the collar up firmly and tighten its thumbscrew. The spool is driven only by friction on the cones, so firm matters.

The cone's tip is Ø10.8, the thinnest that still leaves a 0.6 mm wall over the spindle's hex corners. That is why bores under 11 mm sit on the bare hex instead. Spool flanges up to about Ø150 clear the table.

## Level-wind guide

![Level-wind guide](views/assembly/level_wind.png)

Winding line you want to keep onto a printed spool needs it laid evenly. Otherwise it piles into a hump in the middle of the 24 mm barrel, which costs capacity and lets braid bite into itself. The guide does this with four extra prints and two M3 × 10 bolts:

- **Cam sleeve.** It goes on the hex between the spool and the collar, so it turns with the spool. A closed V-groove round its Ø68 rim moves 20 mm out and back per turn. Each reversal is blended over 6% of a turn.
- **Twin-bar rail.** A printed fork of two 8 mm hex bars, 63 mm above the spindle, held in a bracket. The bracket bolts with 2 × M3 × 10 into the front plate's thick brake-anchor block, the one solid spot clear of every spool flange.
- **Slider.**
  - It bridges both bars on half-hex saddles. At its front, over the follower, two **lips** hook 3 mm under the outer lower faces of the bars, so it can lift only about 0.6 mm. The groove's 45° flanks push the cone up as well as sideways, and without the lips that lifted the slider off the rail.
  - A fin hangs between the bars. It carries a round 45° cone that runs in the groove, and the eyelet the line passes through. The cone drives the slider both ways, so no spring is needed.
  - **Release zone.** The last 13 mm of each bar is shaved on its outer side, so the lips can lift out there. To swap spools, take off the collar and slide the cam sleeve about 30 mm forward. The slider rides with it onto the bar tips. Lift it off there. To refit, set it on the tips with the cone in the groove, then push the cam sleeve home.

![Lay pattern](views/drawings/lay_pattern.png)

| Property | Value |
| --- | --- |
| Eyelet travel | 20 mm, stopping 2 mm inside each flange |
| Cross-wind angle | 17° on the bare barrel, 10° on a full spool |
| Groove pressure angle | 11.9° at most |
| Evenness | Flat across the middle. At each end there's a band about half a millimetre wide, roughly one line's width, where the eyelet turns round and lays about 3× as much |
| Follower clearance in the groove | At least 0.32 mm at every angle, with both turning directions the same |
| Slider force when it reverses | 0.13 N at 200 rpm, 1.1 N at 600 rpm |
| Follower sliding speed | 0.7 m/s at 200 rpm |

Use the crank, or a drill at no more than about 200 rpm, with the guide fitted. Above that the follower rubs fast in its groove and the slider hammers at each reversal. 300 m of line at 200 rpm takes about 8 minutes.

The guide only suits the printed spools. For big shop spools (filling a reel), unbolt the bracket: the rail sits 63 mm above the spindle, which is inside a big shop spool's flange.

## Using it

**Filling a reel.**

1. Fit the shop spool as above.
2. Set the dial to about 150° for mono or about 220° for braid.
3. Choose how the line feeds:
   - **Rotating supply:** reel off to the side, line leaving the top or bottom of the spool. Use this for baitcasters, and for spinning reels if you prefer.
   - **Face feed:** for spinning reels, many anglers prefer the spool to stay still and the line to peel off its face. Turn the dial to 300° to lock it. Stand along the spindle axis, about 1 m out.
4. Whichever you choose, wind 10–20 turns, then drop the slack. If the line twists, flip the spool.

**Stripping a reel or loading a printed spool.**

1. Put a printed spool on the hex. If you're keeping the line, add the [level-wind guide](#level-wind-guide): the cam sleeve goes on before the collar, and the slider goes on at the rail tips and rides home with the cam sleeve. Then tighten the collar.
2. Turn the dial to 0.
3. With the guide fitted, thread the line through the eyelet. Then tie or tape the line end through the hole in the spool flange.
4. Fit the crank, or chuck the stub in a drill. Use the **lowest clutch setting** and a slow speed (under about 600 rpm).
5. Hold the reel 0.5–1 m away with the bail open and its spool pointing at the take-up.
6. **Stop before the end of the line.** Line still tied to the reel arbor comes tight suddenly. 10 lb mono breaks at about 1.6 N·m of drive torque, and the printed stub is rated about 2.1 N·m.

**Clearing old line.** Unscrew the spool cap: about two turns of its Ø30 thread. The barrel tapers 0.4 mm toward the cap, so the coil slides off in one piece. The collar presses on the cap and the barrel's threaded end together, so the cap can't back off while it spins.

## Printed parts

| STL | Qty | Bed face | Size (mm) | Notes |
| --- | ---: | --- | --- | --- |
| [rear-plate](build/line-spooler-rear-plate.stl) | 1 | Outer face | 175 × 142 × 19 | Journal and dial bores, the dial stop groove (3.6 mm bridged ceiling), 7 bosses with self-tapping pilots, closed nut-block pocket |
| [front-plate](build/line-spooler-front-plate.stl) | 1 | Outer face | 175 × 142 × 28 | The brake leaf and its anchor stand up from the bed, cut free by a 1.6 mm slot |
| [spindle](build/line-spooler-spindle.stl) | 1 | A hex flat | 197 × 17 × 8 | **100% infill.** Lugs are flush with the flats |
| [sleeve](build/line-spooler-sleeve.stl) | 1 | Backstop face | Ø36 × 53 | Journal, keyway, 3 mm pitch tail thread, lug slot |
| [drum-ring](build/line-spooler-drum-ring.stl) | 1 | Either face | Ø44 × 21 | Brake drum, keyed to the sleeve |
| [cap-nut](build/line-spooler-cap-nut.stl) | 1 | End wall | 27 × 13 | Internal thread built from the sleeve's own helix |
| [dial-cam](build/line-spooler-dial-cam.stl) | 1 | Lobe end | 35 long | **100% infill** |
| [dial-knob](build/line-spooler-dial-knob.stl) | 1 | Grip face | Ø32 × 12 | Hex socket and stop lug face up |
| [collar](build/line-spooler-collar.stl) | 1 | A side flat | 22 AF × 20 | Thumbscrew insert vertical |
| [thumb-knob](build/line-spooler-thumb-knob.stl) | 1 | Base | Ø17 × 15 | An M3 cap head is heat-set into its undersized Ø5.1 pocket |
| [cone](build/line-spooler-cone.stl) | 2 | Flat face | Ø62 × 16.6 | Centring cone, 30° flank: Ø11.5–57 bores. Snug on the hex. 3 walls, 15% infill is plenty |
| [spool-core](build/line-spooler-spool-core.stl) | 1+ | Flange | Ø80 × 34 | Ø44 barrel ending in a Ø30 × 3 mm pitch spigot thread (45° flanks); tie hole, rim line keeper |
| [spool-cap](build/line-spooler-spool-cap.stl) | 1+ | Inner (line) face | Ø80 × 6.5 | Screws onto the spigot; internal thread printed upright |
| [clamp-screw](build/line-spooler-clamp-screw.stl) | 1 | Handle | 72 × 20 × 74 | Ø16 × 3.5 thread with 45° flanks, printed upright |
| [clamp-nut](build/line-spooler-clamp-nut.stl) | 1 | Underside | 28 × 20 × 15 | Keys 3 mm into a closed pocket in each plate, so both plates hold it up and down |
| [crank-arm](build/line-spooler-crank-arm.stl) | 1 | Arm face | 73 × 20 × 39 | One piece: 55 mm throw, hex socket hub and a fixed Ø14 handle with a rounded tip rise from the arm |
| [cam-sleeve](build/line-spooler-cam-sleeve.stl) | 1 | Spool-side face (web) | Ø68 × 34 | *Level wind.* V-groove with 45° flanks; 3 walls, 15% infill |
| [guide-rail](build/line-spooler-guide-rail.stl) | 1 | Flat | 99 × 37 × 8 | *Level wind.* Twin 8 mm hex bars on a block with a rear lip; bar tips shaved on the outside (release zone) |
| [guide-bracket](build/line-spooler-guide-bracket.stl) | 1 | Spool-side face | 85 × 57 × 15 | *Level wind.* 4 mm pad and arc arm, through-pocket for the rail block |
| [guide-slider](build/line-spooler-guide-slider.stl) | 1 | Bridge top (upside down) | 46 × 33 × 39 | *Level wind.* Saddles with lips that hook under the bars, fin, cone follower, teardrop eyelet bore; 100% infill |

![Print layout](views/assembly/print_layout.png)

Every STL is exported in its print orientation. The support analysis (`tools/cad_printability.py`) finds **no islands on any part**. The only overhangs are:

- the 3.6 mm bridged ceiling of the dial stop groove;
- the bed-side counterbore ceilings, 1.3 mm;
- a 5 mm bridge over the collar's bore.

Every bore that turns or carries load is vertical in print, so it comes out round. Threads use 45° flanks so they print upright without support.

Suggested settings: 0.2 mm layers, 0.4 mm nozzle, dry PETG.

| Part | Walls | Infill | Why |
| --- | --- | --- | --- |
| Spindle, dial cam | – | 100% | Torsion and the cam load |
| Sleeve, cap nut, drum ring, collar, cones, crank arm | 5 | 40% gyroid | Threads, journals and hex bores close to solid |
| Plates | 4 | 20% gyroid | Stiff and light; the brake leaf is only 3.5 mm thick, so it prints as solid perimeters |
| Spool core and cap | 3 | 15% | About 42 g a pair |

Fits used (per side): hex bores that slide on the spindle +0.35 mm (the spindle also has a 0.4 mm chamfer on its bed-side edges); drum ring on the journal +0.25 mm; journals +0.3 mm (running); threads 0.3 mm radial with 45° flanks; 0.2 mm axial play at each thrust face; 0.4 mm elephant-foot chamfers on bed edges and bore mouths; Ø2.7 self-tapping pilots (Ø4.0 for the insert). If your printer runs tight, see [Tuning](#tuning).

Total PETG is about **270 g** for the stand, crank, both cones and one printed spool. The level-wind guide adds about 50 g, most of it the cam sleeve.

## Hardware

| Qty | Item | Where |
| ---: | --- | --- |
| 7 | M3 × 20 cap head, self-tapping | Join the plates. Six go through bosses; one goes through the brake anchor block, the leaf's root. They tap into the rear plate |
| 1 | M3 × 20 + heat-set insert | Collar thumbscrew. Its head is heat-set into the thumb knob; the insert, in the collar, is the one insert in the design |
| 1 | M3 × 10, self-tapping | Dial knob onto the cam shaft |
| 2 | M3 × 10, self-tapping | Level-wind guide bracket, into the brake-anchor block (optional) |

Spools and the crank need no hardware.

Standard M3 cap-head bolts cut their own thread in PETG. The pilots are Ø2.7 as modelled; printed holes come out about 0.2 mm small, so the real hole is about Ø2.5:

- **Thread length.** Each self-tapped bolt gets at least 6 mm of thread: 6.0 mm at the plate joints and the guide bracket, 7.8 mm at the anchor (its counterbore is deep for this) and 7.2 mm in the dial shaft.
- **Walls.** There is at least 3.1 mm of plastic around each pilot.
- **Depth.** No bolt reaches the bottom of its pilot.

If a thread ever strips, drill that pilot out to Ø4.0 and fit an M3 heat-set insert (Ø4.4, as in [fasteners.py](fasteners.py), from the `models/sonos-era-100-ceiling-mount` inventory). Every pilot has room for that. To print insert pilots everywhere from the start, build with `--set fixings=insert`.

## Assembly

**Step-by-step illustrated guide: [ASSEMBLY.md](ASSEMBLY.md)**, also as a printable A4 PDF: [line-spooler-assembly-guide.pdf](line-spooler-assembly-guide.pdf). It has an annotated picture for every step, plus first use, troubleshooting and storage.

![Exploded](views/assembly/exploded.png)

In short:

1. Tap the plate threads.
2. Fit the collar insert and thumb knob.
3. Fit the brake dial through the rear plate.
4. Lay the drum ring and clamp nut in place.
5. Bolt on the front plate.
6. Slide the sleeve in from the front.
7. Slide the spindle in after it.
8. Screw on the cap nut.
9. Clamp the stand to a table edge.
10. Optional: fit the level-wind guide (assembly guide steps 13 and 14).

## Validation

`validate.py` writes [build/reports/validation.json](build/reports/validation.json). With the default parameters there are **0 failures**:

| Check | Result |
| --- | --- |
| Shop-spool bores Ø9–60 in 0.5 mm steps | Adapter, centring and width for each: continuous from 9.5 to 57 mm, worst centring 0.88 mm (bare hex) or 0.15 mm (cones), at least 55 mm of spool width at every bore |
| Static fit, four loads (printed spool + crank; shop spools with Ø10, Ø16 and Ø45 bores): every touching pair intersected as exact B-rep, including the screw-on spool cap | **No overlaps.** The only exemptions are designed interference fits: a bolt cutting its thread in its pilot, the collar insert, the cap head heat-set into the thumb knob |
| Rotation: rotor turned 360° in 15° steps; exact minimum distance from every moving part to every fixed part | Thrust faces 0.2 mm; journals 0.3 mm; drum to shoe 0.5 mm, drum to plate 0.6 mm (all as designed). Crank to dial knob 3.8 mm; nothing else under 4.6 mm |
| Dial swept 0–300° | Cam and knob clear everything but the leaf; the CAD overlap with the rigid leaf equals the designed lift. The stop lug is free in range and blocked at −12° and 312° |
| Drill: Ø45 chuck plus Ø65 gearbox envelope on the stub | 5.0 mm clear (nearest: dial knob); 30.6 mm of stub to grip |
| Threads: cap nut on the sleeve; clamp screw at 10 / 25 / 45 mm tables; clamp nut moved up and down in its pockets | No overlap; 0.3 mm clearance; 15 / 15 / 9.7 mm of thread engaged. The nut can move only 0.2 mm either way before both plates stop it |
| Thread presence: each threaded part (sleeve, cap nut, spool core, spool cap, clamp screw, clamp nut) probed along its axis at mid thread depth | Solid for 0.37–0.53 of every pitch, so the ridge is really there. (OCCT can silently drop a helical ridge from a union; an earlier cap nut had lost its thread this way) |
| Brake (beam model + cam support function) | Shoe meets the drum at about 97°; at 300°, 33 N shoe force, 0.31 N·m drag, 8.3 N on a full spool; leaf ≤ 8.7 MPa; self-locking ×1.34 at μ 0.2 |
| Spindle and stub | 15.8 MPa bending at an abuse load of 20 N line pull on the widest test spool (in plane, SF ≈ 2.5). Stub torsion about 2.1 N·m, vs 0.18 N·m to strip at 5 N |
| Sleeve (printed upright; bending across layers) at 20 N | 3.7 MPa against about 19 MPa |
| Clamp at 300 N | Spine 8.2 MPa, jaw 10.4 MPa (in plane) |
| Brake heat: braid at 5 N, 0.8 m/s, 3 minutes (lumped, drum only, no conduction) | About 35 K rise, under PETG's Tg (about 80 °C). Pause between braid fills |
| Spool capacity (78% packing) | 431 yd of 20 lb mono, 924 yd of 30 lb braid. Larger than any 6000-size reel's capacity |
| Level-wind guide, swept through a turn in 7.5° steps; the slider is driven along the rail by the cam | Follower at least 0.32 mm from the groove; saddles and lips 0.3 mm from the bars; everything else at least 1.8 mm apart. **Captured:** anywhere in the stroke the slider lifts at most 0.6 mm before its lips meet the bars (the cone needs about 3 mm to escape). **Released:** with the follower carried into the release zone, the slider lifts clear of rail and bracket by at least 0.4 mm, while the cam sleeve still has 9.5 mm of spindle left |
| Support analysis, 20 parts | 0 islands |

**These are simulations and hand calculations, not test results.** Before trusting it with a full fill, print it and check:

- **The drag.** Hang a luggage scale on the line and read the tension at a few dial settings.
- **The drive.** Turn the stub with the crank: the rotor should spin freely at dial 0.
- **The clamp.** Tighten it on your table and pull the line sideways.

## Tuning

Everything is in [params.py](params.py). Override it from the command line; non-default builds go to `build/custom/<overrides>/`:

```sh
uv run python build.py dial-cam --set cam_lift=3.4                   # more maximum drag: reprint only the dial cam
uv run python build.py dial-cam --set cam_lift=2.8                   # less maximum drag / dial engages later
uv run python validate.py --set cam_lift=3.4                          # predict the new drag curve
uv run python build.py --set journal_clearance=0.35 --set spindle_clearance=0.45   # tight printer
uv run python build.py spool-core spool-cap --set spool_width=30 --set spool_flange_d=90   # bigger printed spool
uv run python build.py spindle --set front_length=80                  # shorter spindle (narrower shop spools only)
uv run python build.py cone --set cone_slope=25                        # flatter cones: even more room for wide spools
```

The brake's printed shoe gap is what varies most from printer to printer. ±0.2 mm moves the point where the shoe meets the drum between about 45° and 190°, and the full-spool maximum between 4.5 and 12 N. `cam_lift` changes only the dial cam, so tune the drag by reprinting that one 5 g part. `arm_gap0` changes the front plate.

## Project layout

| File | Role |
| --- | --- |
| [params.py](params.py) | Every dimension and fit |
| [fasteners.py](fasteners.py) | M3 bolt, self-tapping pilot and insert dimensions |
| [parts/](parts) | `stand.py` (plates, brake leaf, clamp), `rotor.py` (spindle, sleeve, drum, cap nut, collar, cone, dial), `spool.py` (screw-cap spool), `crank.py` (one-piece crank), `guide.py` (level-wind: traverse law, cam sleeve, rail, bracket, slider); print poses in `__init__.py` |
| [placement.py](placement.py), [assembly.py](assembly.py) | Local part frames → assembly; both loads, any rotor angle and dial setting |
| [brake.py](brake.py) | Cam support function, leaf beam model, drag and self-locking |
| [shapes.py](shapes.py) | Helpers, including 45° printable threads with in-phase nut threads |
| [build.py](build.py) | STL (and `--step`) export in print orientation |
| [validate.py](validate.py) | Fits, rotation and dial sweeps, drill envelope, threads, brake, strength, fasteners, capacity, printability |
| [make_guide_pdf.py](make_guide_pdf.py) | Prints ASSEMBLY.md to the A4 PDF with headless Chrome: `uv run --with markdown python make_guide_pdf.py` |
| [render_views.py](render_views.py) | Renders every view under [views/](views), including the assembly-guide steps in [views/guide/](views/guide) (`render_views.py guide`) |

Rebuild everything from the repository root:

```sh
uv run regen line-spooler               # build, checks, views
uv run regen line-spooler --only views
```
