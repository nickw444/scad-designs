# Bike tablet and phone mount

Toolless handlebar mount for an indoor trainer: a Samsung SM-P605 in landscape with an iPhone 17 Pro in portrait beside it. It hangs on the bar by its own weight and lifts off completely.

![Rider view](views/rider.png)

## How it holds

Two open hooks drop over the bar, one each side of the stem. The weight in front tips the back up, and a rigid gate under the stem stops it. Two printed thumb screws clamp the gate flat against the back of the hooks. The left screw stays in as a hinge; the right one comes out to open the gate. The gate's top slopes to lie flat against the stem.

The gate hangs on the screws' plain shanks, so a screw that works loose cannot drop it until it has backed out more than two turns.

![Gate closed](views/gate-closed.png)

It only resists the front dropping. **Nothing stops the front lifting**, so it is for a fixed trainer and never for riding outdoors.

The hooks stop high on the front of the bar and nothing hangs below them there, because the brake housing runs along the bar and loops past the faceplate.

![Cable space](views/cable-side.png)

| Part | Print | Purpose |
| --- | --- | --- |
| `bar-mount.stl` | 1 | Bar hooks, threaded blocks and the deck under the cradle |
| `stem-gate-low/mid/high.stl` | 1 | Hinged gate that bears on the stem; print `mid` first |
| `thumb-screw.stl` | 2 | Clamp the gate; the left one is also its hinge |
| `tablet-cradle.stl` | 1 | Two lipped lower corners and a sprung catch along the top |
| `phone-cradle.stl` | 1 | Open phone tray; bolts to an accessory port |

Hardware: 8 × M3×10 cap bolts, self-tapped, joining the printed parts. None is touched when fitting or removing the mount.

## Fit on this bike

A first bar mount was tried on the bike. The stem is stamped 105 (mm). Its clamp is about 40 mm wide, scaled from a photo. The rest is still published or assumed, at the top of `params.py`:

- **Bar:** 31.8 mm for at least 37 mm either side of the stem's centre. The hooks occupy 24 to 37 mm from centre.
- **Stem:** up to 43 mm wide at the bar and 38 mm along its body.
- **Under the stem:** about 25 mm clear, 40 to 65 mm behind the bar.
- **Brake housing:** clear space is checked in front of the bar below the hook lip and under the arms. The housing's exact path has not been measured.
- **Cased phone:** modelled as 74.9 × 153 × 11.05 mm. The first pocket, 1.1 mm wider than this, was too tight; it is now 3.1 mm wider, with plain walls 10 mm high. `PHONE_FIT` sets the width.
- **Width:** the unit spans about 340 mm. Check that it clears your hoods and hands.

## Viewing angle

The gate size sets the angle. For a stem 36 mm deep that rises 10° forward:

| Gate | Tablet tilt from horizontal |
| --- | --- |
| low | 21° |
| mid | 31° |
| high | 40° |

For an angle in between, change that gate's height in `GATE_PADS` and rebuild.

A stem that rises more adds the same amount to the tilt.

## Distance from the bar

The deck has two groups of five holes on each side. Use the same-numbered hole in both groups, counting from the bar:

| Hole | Tablet's lower edge beyond the bar's centre |
| --- | --- |
| 1 | 68 mm |
| 2 | 78 mm |
| 3 | 88 mm |
| 4 | 98 mm (shown in the pictures) |
| 5 | 108 mm |

## Print

PETG, support-free in the exported orientation, 0.2 mm layers, 30–40 % infill. Use 5 walls on the bar mount and gate, 4 elsewhere. The tablet cradle is 250.7 mm wide, so it needs a 256 mm bed, centred, with no brim at the sides. The bar mount is 241 mm long.

The thumb screws print knob down with no supports. Print them slowly, with 5 walls: their strength is across the layers.

Print the bar mount, both screws and one gate first and test them on the bike with a gentle press before fitting any devices.

## Assemble once

1. Bolt the bar mount under the tablet cradle with 4 × M3×10, in the holes on the same side as the phone. That offset centres tablet and phone together over the stem. Use the centre holes without a phone. Pick the distance from the table above.
2. Bolt the phone cradle's arm to the port beside it with 4 × M3×10. The heads sit below the tablet's back.
3. Hold the gate against the back of the mount and put a thumb screw through its left hole. Leave it a quarter turn loose so the gate swings. If a thread is stiff at first, work the screw in and out a few times.
4. Wrap the bar once with electrical tape under each hook, and put a strip of tape or rubber on the gate where it meets the stem.

## Fit and remove

![Fitting the mount, animated](views/gate-fitting.gif)

![Closing the gate in four steps](views/gate-steps.png)

- **Fit:** let the gate hang and lower the hooks over the bar. Hold the front up slightly and swing the gate up under the stem until it meets the lip. Put the right screw through and turn it clockwise, about three turns, until tight. Nip up the left screw and lower the front.
- **Remove:** take the devices out and lift the front slightly. Loosen the left screw a quarter turn, take the right one out and let the gate swing down. Lift the mount away, then put the right screw back in its hole so it isn't lost.
- **Tablet:** put the lower edge under the two lips, then press the top down past the catch. Pull the top tab to release.
- **Phone:** sits in an open tray and lifts straight out. Nothing holds its face; the tilt and its weight keep it there. If it rattles, stick thin felt or foam behind it.

If the tablet rattles, stick 0.5 mm felt or foam behind it.

## Accessories

Both sides of the cradle have the same port: four M3 clearance holes, 18 mm apart sideways and 40 mm apart vertically, starting 94 mm from the tablet's centre and 50 mm above its lower edge. An accessory needs an 8 mm arm under the cradle with matching Ø2.7 mm pilots, as in `phone_cradle()` in `parts.py`.

For the phone on the left, set `PHONE_SIDE = -1` and rebuild. The other parts are unchanged.

## Checks

```sh
uv run regen bike-tablet-mount
```

`validate.py` checks interference on both phone sides, bolt fit at all five distances, the thumb screws' threads through their full travel, all three gates, the gate's swing, lifting off the bar, the brake cable space, tablet entry and capture, spring strain and printability. The dummy stem is generic. At 30° and the furthest position, the weight puts about 33 N on the gate. A 20 N press on the tablet's top edge raises that to about 147 N, with an estimated 8 MPa in the bar mount and 6 MPa in a screw left one turn loose. Results are in `build/reports/assembly-check.json`.

The gravity hook and under-stem brace principle comes from VwFix's "Phone and tablet holder" on MakerWorld; no geometry from it is used.
