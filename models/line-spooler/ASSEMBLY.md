# Line spooler: assembly guide

Twelve steps, about 30 minutes once the parts are printed, plus an optional 13th for the level-wind guide. Each picture shows the parts fitted in earlier steps in grey, this step's parts in colour, and dark arrows for the way each part goes in. The design and the checks behind it are in the [README](README.md).

![What you need](views/guide/step-00-parts.png)

## Before you start

**Hardware.** 8 × M3 × 20 cap-head bolts, 3 × M3 × 10 (two of them only for the level-wind guide), and 1 M3 heat-set insert (Ø4.4 × 5.7 mm). Spools and the crank need no hardware.

**Tools.**
- 2.5 mm hex key.
- Soldering iron, for the one insert.
- Deburring tool or craft knife.
- Optional: dry PTFE spray, for the bearing surfaces.

**Prints.** All PETG, all support-free, each STL already in its print orientation. Download them from `build/`.

| Part | Qty | Notes |
| --- | ---: | --- |
| `rear-plate`, `front-plate` | 1 each | 4 walls, 20% gyroid |
| `spindle` | 1 | **100% infill**, lying flat. Add a brim if your bed lifts long thin parts |
| `dial-cam` | 1 | **100% infill**. A brim helps; it is 35 mm tall on a small base |
| `sleeve`, `drum-ring`, `cap-nut`, `collar` | 1 each | 5 walls, 40% gyroid |
| `cone` | 2 | 3 walls, 15% |
| `dial-knob`, `thumb-knob`, `clamp-nut`, `clamp-screw`, `crank-arm` | 1 each | 5 walls, 40% |
| `spool-core` + `spool-cap` | 1 pair per spool | 3 walls, 15% |
| `cam-sleeve`, `guide-rail`, `guide-bracket`, `guide-slider` | 1 each | *Optional: level-wind guide.* Cam sleeve 3 walls, 15%; slider 100%; rail and bracket 5 walls, 40% |

**Clean the parts first.** PETG strings. Before you assemble:

- Clear any stringing or elephant's-foot flare from:
  - the round journal on the sleeve, and both plate bores;
  - every hex hole, and all four threads (sleeve tail and cap nut, clamp screw and clamp nut);
  - the slot around the brake leaf in the front plate.
- Then test-fit two things:
  - The sleeve should turn freely in each plate's bore on its own.
  - The spindle should slide through the sleeve's hex.

## Building the stand

### 1. Tap the plate threads

![Step 1](views/guide/step-01-tap-threads.png)

The seven joining bolts cut their own threads in 2.7 mm pilot holes in the rear plate's bosses, so you need no inserts there.

- Drive an M3 × 20 into each pilot with the hex key, slowly and square, until it bottoms. Then back it out.
- One pilot is in the low boss under where the brake leaf's anchor block will sit. Don't miss it.
- Cut the thread in the **dial cam's** shaft end the same way, using the M3 × 10.

> Tapping before assembly means the bolts at step 5 turn easily and pull the plates square. If a thread ever strips, drill that pilot out to Ø4.0 and fit an M3 heat-set insert.

### 2. Collar insert and thumbscrew

![Step 2](views/guide/step-02-collar.png)

- Press the heat-set insert into the hole in the collar's flat face with a soldering iron, flush with the surface. This is the only insert in the build. The thumbscrew is undone at every spool change, and a tapped PETG thread would wear out.
- **Heat-set the thumbscrew's head into the thumb knob**, just like an insert:
  1. Stand the knob on its base and drop an M3 × 20 in from the top, shank first. Its head rests on the mouth of the pocket, which is deliberately 0.4 mm too small.
  2. Heat the head with the soldering iron (PETG temperature, about 230–250 °C) and let it sink in straight.
  3. Press it home with something flat until it sits just below the top. The knurl on the head locks into the melt.
  4. Hold it square while it cools, about 10 seconds.
  5. Check it: the knob must turn the bolt without slipping.
- Screw the thumbscrew into the collar insert for safe keeping.

### 3. Fit the brake dial

![Step 3](views/guide/step-03-dial.png)

1. Push the **dial cam** shaft-first through the small bore near the rear plate's top corner. It goes in **from the inside face**, the face with the bosses. The spiral lobe stays on the inside.
2. On the outside, fit the **dial knob** onto the cam's hex end. Turn the knob so its pointer groove is at the start of the curved groove in the plate, and its small lug drops into that groove.
3. Fit the **M3 × 10** through the knob into the cam (the thread is already cut).
4. Check that the knob turns about 300° from stop to stop.

### 4. Drum ring and clamp nut

![Step 4](views/guide/step-04-drum-and-nut.png)

- Lay the **drum ring** on the rear plate's inside face, over the large journal bore. It isn't fixed yet: the sleeve passes through it at step 6.
- Set the **clamp nut** block's key into the closed pocket in the C-shaped jaw. The pocket has a floor and a ceiling: the nut must sit right in it, not on top of it.

Both are trapped once the front plate goes on.

### 5. Close up the stand

![Step 5](views/guide/step-05-front-plate.png)

1. Lower the **front plate** on, inside face down. The thin **brake leaf** (part of the front plate) sits just above the drum ring. The bosses meet, and the clamp nut's other key goes into the front plate's pocket. If the plates won't close flat, the nut isn't seated in both pockets. Once closed, the nut can't move up or down, and that is what lets the screw clamp.
2. Fit the **7 × M3 × 20** through the front plate into the threads you cut. Six go through the bosses; the seventh goes through the solid **anchor block** at the leaf's root, down a deep counterbore.
3. Tighten them **snug, not hard**. A tapped PETG thread strips well before an insert would.
4. **Check:**
   - Turn the dial from 0 to 300°. You should see the leaf tip move down as the cam turns.
   - At 0 the leaf must be clear of the drum ring.

### 6. Sleeve

![Step 6](views/guide/step-06-sleeve.png)

The sleeve is the bearing: its round journal runs in both plates.

1. From the front (spool side), turn the sleeve so its **keyway** lines up with the **key tab** inside the drum ring.
2. Push it through the front plate, the drum ring and the rear plate until its flange meets the front plate.

If it stops halfway, the keyway isn't lined up with the tab. Rotate it slightly and push again; don't force it.

### 7. Spindle

![Step 7](views/guide/step-07-spindle.png)

1. Work from the **back** (the drive side, behind the rear plate). Feed the hex **spindle** in long end first through the sleeve's threaded tail. The lugs are wider than the hex hole, so it only goes in from this side.
2. Turn it until the hex enters, then push until its two **drive lugs** drop into the slot across the sleeve's tail.
3. The 8 mm hex **drive stub** stays sticking out behind the stand. It is what the crank or a drill grips.

It should slide through by hand. If it binds, trim any elephant's foot off the spindle's bed-side edges, or clear stringing from the sleeve's bore. Don't force it.

### 8. Cap nut

![Step 8](views/guide/step-08-cap-nut.png)

1. Screw the **cap nut** onto the sleeve's threaded tail at the back, over the lugs.
2. Tighten it by hand until it seats on the end of the sleeve.

**Spin check:** turn the stub by hand with the dial at 0. Everything should turn together freely: spindle, sleeve, drum ring and cap nut. There should be about 0.4 mm of end float. If it's stiff, look for stringing in the bores, or a cap nut that isn't fully seated.

Optional: a light mist of dry PTFE on the journal and the two end faces before this step. Don't use grease.

### 9. Clamp it to a table edge

![Step 9](views/guide/step-09-clamp.png)

1. Hook the stand over the edge of a table or bench 10–45 mm thick. The spindle points along the edge and hangs beyond it.
2. Thread the **clamp screw** up through the clamp nut from below, and tighten it by hand against the underside of the table.

With the spindle beyond the edge, a drill's handle hangs down freely and spools up to about Ø150 clear the table top.

## Using it

### 10. Load a printed spool (stripping a reel)

![Step 10](views/guide/step-10-printed-spool.png)

1. **Screw the cap onto the spool core**: two turns. To strip a reel, tie or tape the line end through the small hole in the spool's flange first.
2. Slide the spool onto the hex, flange against the sleeve's flange (the backstop).
3. Slide the **collar** up to the spool and tighten its thumbscrew onto a flat of the hex.
4. Set the brake dial to **0** for free spin.
5. Fit the **crank** on the drive stub, or chuck the stub in a cordless drill:
   - use the **lowest clutch setting**;
   - keep it slow (under about 600 rpm), in short bursts.
6. Hold the reel 0.5–1 m away with the bail open, its spool pointing at the take-up spool. The line peels straight off.
7. **Stop before the end of the line.** Line still tied to the reel's arbor comes tight suddenly.

**Keeping the line?** Fit the level-wind guide (steps 13 and 14) so it's laid evenly across the spool.

To clear old line, unscrew the spool cap. The barrel tapers slightly toward the cap, so the coil slides off in one piece.

### 11. Or a shop spool (filling a reel)

![Step 11](views/guide/step-11-shop-spool.png)

| Spool bore | What to use |
| --- | --- |
| 9.5–11 mm | No cones: the spool sits on the bare hex, between the backstop and the collar |
| 11.5–57 mm | A cone on each side, point into the bore |

1. Slide on a cone, point first toward the spool.
2. Push the spool onto it.
3. Add the second cone, point into the bore.
4. Push the collar **firmly** against it and tighten the thumbscrew. The spool is driven only by friction on the cones, so firm matters.

### 12. Set the drag and fill your reel

![Step 12](views/guide/step-12-drag.png)

The brake dial on the back of the stand sets the drag:

| Dial | Line tension (full spool) | Use |
| --- | --- | --- |
| 0–95° | free spin | Stripping a reel with a drill or the crank |
| about 150° | about 2 N | Mono and fluorocarbon |
| about 220° | about 5 N | Braid |
| 300° | about 8 N | Heavy braid, or locking the spool for face-feeding |

These figures are a starting point, not a measurement: friction between printed parts varies, and the tension rises as a spool empties. **Set it by feel.** Pull the line by hand and turn the dial up until the pull feels right, or hang a luggage scale on the line.

**Feed direction:**

- **Rotating feed.** The reel is off to the side, and the line leaves the top or bottom of the spool. Use this for baitcasters, and for spinning reels if you prefer.
- **Face feed (spinning reels).** Turn the dial to 300° to lock the spool. Stand along the spindle axis, about 1 m out, so the line peels off the spool's face.

Either way, wind 10–20 turns, then drop the slack. If the line twists on itself, flip the spool over and start again. With braid, put a few metres of mono backing on first so the braid can't slip on the reel's spool.

### 13. Level-wind guide: bracket and rail (for keeping line)

![Step 13](views/guide/step-13-level-wind.png)

Fit this when you're winding line you want to keep onto a printed spool. It lays the line evenly across the barrel instead of piling it in the middle.

1. **Bracket.** Bolt it to the front plate's outer face with 2 × M3 × 10, into the two pilot holes in the thick block where the brake leaf joins the plate. Those pilots are self-tapping: drive each bolt in once and back it out first, as in step 1. The bracket's arm arcs up over the spool.
2. **Rail.** From **behind** the bracket, slide the twin-bar rail forward through the bracket's pocket until the lip on its block stops it. The bars point out over the spool.

### 14. Level-wind guide: cam sleeve and slider

![Step 14](views/guide/step-14-slider.png)

1. **Cam sleeve.** With the printed spool on the hex, slide the cam sleeve on after it (web side first), but stop about **30 mm short** of the spool.
2. **Slider.**
   - Thread the line through the eyelet in the slider's fin.
   - The last 13 mm of each bar is shaved on its outer side: this is the **release zone**. Set the slider on the bar tips there. The fin goes down between the bars and the cone tip goes into the cam's groove. Turn the spool by hand to line the groove up with the cone.
   - Push the cam sleeve home against the spool. The cone carries the slider back along the bars, and the two lips at its front hook under the bars. Now it can't lift off.
3. Fit the collar and tighten it.
4. Tie the line to the spool and wind with the crank, or a drill at **no more than about 200 rpm**.

**To swap spools:** remove the collar and slide the cam sleeve forward about 30 mm. The slider rides with it onto the bar tips, where it lifts off. Then take off the cam sleeve and the spool.

For big shop spools (filling a reel), take the guide off: unbolt the bracket, and the rail comes with it.

## Troubleshooting

| Problem | Likely cause and fix |
| --- | --- |
| Rotor stiff at dial 0 | Stringing or flare in a bore; cap nut not seated; leaf touching the drum (check that the slot around the leaf is clean) |
| No drag until late on the dial, or not enough at 300° | The printed gap between the shoe and the drum is larger than designed. Reprint just the `dial-cam` with more lift: `uv run python build.py dial-cam --set cam_lift=3.4` |
| Drag starts very early, or the dial feels hard near 300° | Gap smaller than designed: reprint `dial-cam` with `--set cam_lift=2.8` |
| Shop spool slips on the cones | Push the collar harder before tightening; for bores of 9.5–11 mm, use no cones |
| Spool wobbles | A bore of 9.5–11 mm on the bare hex has up to 0.9 mm of play: that is expected. Otherwise check the spindle is straight (roll it on a flat surface) |
| A tapped thread spins | Drill that pilot out to Ø4.0 and fit an M3 heat-set insert |
| Sleeve won't go through at step 6 | Keyway not lined up with the drum ring's tab |
| Level-wind slider jumps off | It should be impossible once the cam sleeve is home: the lips hold it. Check that the cam sleeve is pushed right back against the spool, so the slider is behind the release zone. Stay under about 200 rpm |
| Line builds up at the flanges | Expected in a narrow band where the eyelet turns. Wind at a steady speed; very uneven speed exaggerates it |

## Storage

**Turn the brake dial back to 0** when you're done. The brake leaf is a PETG spring, and like any plastic spring it slowly creeps if left loaded for days.

Keep PETG parts and spools out of a hot car: PETG softens at about 80 °C.
