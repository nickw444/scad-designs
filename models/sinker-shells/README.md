# Compact fold-flat sinker shells

Parametric **build123d** shells for ball and bean lead sinkers. The rounded exterior follows the sinker; a short cantilever tooth snaps into a pocket **inside the overlapping seam**. A 0.4 mm integral hinge folds against the shell. Each print is one connected part, with no hardware or external retaining strap/stud.

![Closed ball shell](views/ball-4-closed.png)
![Folded hinge](views/ball-4-hinge.png)
![Exact closed sections](views/ball-4-closed-sections.png)
![Hidden snap section](views/ball-4-snap-detail.png)
![Envelope comparison](views/profile-comparison.png)

This revision prioritises a small, rounded exterior. It is a prototype: fit, latch force, hinge fatigue and retention under casting loads need physical PP trials. Reduced dimensions and projections are geometric improvements; no drag coefficient or hydrodynamic optimum has been established.

## Build and inspect

From the repository root:

```sh
uv sync
uv run regen sinker-shells
uv run regen sinker-shells --only checks
uv run regen sinker-shells --only views
uv run python models/sinker-shells/build.py ball-4 bean-3
uv run python models/sinker-shells/build.py bean-3 --dimensions 23 15 10 --clearance 0.5
```

Regeneration exports 19 STL files and validates every preset. Ball-4 and bean-3 get shaded print, inside, closed, hinge and loaded-cutaway views; exact open-section SVG/PNGs; closed-section and magnified snap drawings. `build/catalogue.json` records geometry/settings, and `build/validation.json` records checks and assembled dimensions, including the nominal folded hinge. `reference-v1.json` retains measured bounds from the original strap/stud version for comparison.

Measured overrides use a `-measured` suffix. Subset builds write `last-build.json`; full builds write `catalogue.json`. Wall/clearance overrides without measured dimensions replace the named outputs; rerun the full build to restore defaults. The exporter rejects a boolean union that drops a cup; if a custom setting hits this CAD edge case, adjust clearance slightly and rebuild.

`design.py` owns `Sinker`, `Settings`, presets and `Shell`. For custom dimensions use `Shell(Sinker('bean', 'custom', 20, 23, 15, 10), Settings(...)).opened()`. Require L ≥ W ≥ T, all ≥6 mm. Weight is metadata independent of cavity dimensions. Beans are flattened ellipsoid approximations; asymmetric castings require a custom cavity.

## Compact seam and hinge

- The former conical roofs are replaced with spherical/ellipsoidal cups, nominally 0.8 mm thick. The bean radial offset compensates for flattening. The body closely follows the sinker rather than enclosing large roof pockets.
- A 1.2 mm overlapping seam houses the snap. The upper shell's 0.5 mm neck sits inside the lower shell's collar with 0.1 mm radial clearance. Two 0.4 mm relief slots with pointed, sloped roofs isolate a 3 mm wide, 2.5 mm long cantilever on the side opposite the hinge.
- The cantilever carries a tapered tooth and a retaining shoulder with 0.1 mm radial engagement. During closure it deflects inward into the cavity clearance, then returns into a clearance pocket. A mechanical undercut holds it closed. The check verifies the static pocket fit and undercut, not the flexing insertion trajectory or closing force. This small engagement is a starting point and needs printer calibration.
- The receiving groove returns to the throat with a ramp rather than a flat print-facing shelf. The collar/body junction and upper neck transition are also tapered. The upper neck has a 0.15 mm toe chamfer over its first 0.3 mm; its minimum radial thickness is 0.35 mm at default settings, so check the variable-width single-wall path in the slicer. The retaining shoulder and 0.1 mm engagement remain.
- The gap above the open hinge root is a clearance notch for the opposing landing when folded: the 4.0 mm landing fits a 4.2 mm notch (0.1 mm each side), with 0.05 mm vertical clearance above/below. The complementary 3.0/3.2 mm root/notch pair also has 0.1 mm side clearance. Filling the notch would interfere with closure; it does not indicate a detached hinge.
- The collar bevels out by only 0.36 mm beyond the main body radius. The hinge's nominal folded U bend reaches 0.45 mm beyond that body radius at the default settings. There is no outboard flange, stud or strap.
- The main hinge is 3 mm wide, 0.4 mm thick, with a 1.6 mm flat gap between its landings. The closed view explicitly includes a nominal U bend joining the actual roots at the two lip levels. It is not a material simulation; the printed web can form a different bend radius or protrusion.
- Line passages remain at the seam along X. The nominal line diameter is 2.4 mm. Shell exits are very slightly oval (2.4 × 2.5 mm at default settings), clearing the collar edge; the sinker reference bore stays circular. Slots, seam and line ports are open; this is not a sealed encapsulation.

## Print and close

**The lower-profile rounded cups require internal supports in this flat orientation.** The previous support-free cone shape has been removed. Both rims and the thin hinge still start at Z=0, open sides down, so the one-piece part lies flat on the printer bed. Supports are generated by the slicer, not included in the STL. Remove them through the open mouths before folding. The clip now uses sloped groove/neck transitions and pointed slot roofs to avoid horizontal print-facing ledges. Exported-mesh checks require at least 45° above the bed on sampled downward faces in the spring/receiver regions, excluding the curved cavity. This is geometric verification, not a slicer or printed-part guarantee. Use local support blockers to keep automatically generated cavity supports away from the hinge, cantilever slots and snap pocket. Clean the rim, pocket and tooth before checking fit. Slicer setup and support removal have not been physically verified.

Start with unfilled PP, a 0.4 mm nozzle and 0.2 mm layers (hinge two layers), using your printer's PP adhesion settings. The 0.5 mm spring tongue and narrow collar (0.4 mm at the default ball snap pocket) require single-wall paths; inspect those paths in the slicer. Do not bridge a brim across the hinge gap or slots. Other materials require hinge/snap trials and may need different dimensions.

After support removal, turn the mouths upward, thread the sinker's bore, and align the line exits. Fold the hinge, press the collar over the neck, and squeeze the snap side until the shoulder seats. The hidden catch has no external release lever; it is intended to stay closed. Reopening may damage the thin tongue.

Default cavity clearance is **0.5 mm radial across bean width, and 0.6 mm radial for balls**, increased from 0.15 mm for a deliberately loose fit. Balls get 1.2 mm extra diameter. Beans scale this allowance with their aspect ratios: total cavity additions are `1.0 × L/W`, `1.0`, and `1.0 × T/W` mm along L/W/T. For example, bean-3 has a 27.2 × 16 × 14.4 mm cavity around the nominal 25.5 × 15 × 13.5 mm sinker. This allows some casting/brand variation without enlarging the snap or hinge. It cannot cover every brand using the same number. `--clearance` remains adjustable; cavity clearance must accommodate inward snap engagement. Test one shell first and verify retention under the intended load.

## Nominal sizes and research

Researched 22 October 2026. Numbered sizes are **supplier-specific**, not a universal dimensional standard. Measure the actual lead sinker with calipers, especially beans.

Ball presets use the approximate diameter and nominal weight pairs published by [Dave's Tackle Bag](https://davestacklebag.com.au/products/ball-sinkers-packs-multiple-size-mixed-packs):

| Preset | Nominal g | Diameter mm |
| --- | ---: | ---: |
| ball-00 | 2 | 7 |
| ball-0 | 4 | 8.5 |
| ball-1 | 7 | 10 |
| ball-2 | 10 | 12 |
| ball-3 | 15 | 14 |
| ball-4 | 20 | 16 |
| ball-4A | 29 | 18 |
| ball-5 | 37 | 20 |
| ball-6 | 47 | 21 |
| ball-7 | 65 | 23 |
| ball-8 | 80 | 24.5 |
| ball-9 | 95 | 26 |
| ball-9A | 115 | 27 |
| ball-10 | 130 | 29 |

These weights are labels, not density-derived promises: supplier castings, bores and rounding differ. For example, [Fishing Tackle Shop's ball table](https://www.fishingtackleshop.com.au/ball-sinkers/) labels size 4 as about 15 g, illustrating why diameter is the primary fit input.

**Bean presets now use the estimated VIVA-family #1–#5 reference** from [the deeper search](BEAN_RESEARCH.md#deeper-search-a-complete-working-nominal-family). Length/width were read from VIVA's chart marked 1:1 using an assumed original page scale; thickness was calculated from nominal weight and an ellipsoid with a 2.4 mm bore. These are prototype estimates, not published three-axis specifications. All five retain `estimated: true`. They replace the previous generic fixed-aspect-ratio beans and add bean-5.

Mass labels follow [VIVA's bean listing](https://www.vivafishing.com.au/10-bulk-sinkers-bean.html). The research inputs are recorded in `research/viva-nominals.json`, which also supplies the model presets directly. The table describes the sinker; cavity clearance is added separately.

| Preset | Nominal g | Estimated L × W × T, mm |
| --- | ---: | --- |
| bean-1 | 11 | 19 × 11 × 9.5 |
| bean-2 | 17 | 23 × 13.5 × 10 |
| bean-3 | 29 | 25.5 × 15 × 13.5 |
| bean-4 | 37 | 28 × 16 × 14.5 |
| bean-5 | 50 | 30.5 × 18 × 16 |

The envelope comparison shows ball-4 only: the old bean-3 baseline used a different nominal sinker, so comparing it would mix size and mechanism changes.


[Gillies' catalogue](https://jmgillies.com.au/wp-content/uploads/2020/11/2020-2021-GILLIES-CAT.pdf) also lists bean moulds at ¼, ½, ¾ and 1 oz; those are a different size family. Weight alone cannot determine the shape of a bean sinker.

[Materialise's PP guide](https://www.materialise.com/en/academy/industrial/design-am/polypropylene-pp) gives 0.4 mm as a possible flat-oriented living hinge thickness for its laser-sintering process. That supports the starting geometry, but does not establish an FDM fatigue life. This project needs a PP print-and-fold trial.

## Verification and view limits

`validate.py` checks both closed cups are valid and the hinge union preserves their volumes; one valid CAD solid and one watertight, consistently wound STL component per preset; bed placement and build envelope; mesh/CAD volume agreement; removal of duplicate/zero-area pole facets without hole filling; three exact section planes; print-facing clip slope checks; zero final shell/sinker intersections; pocket clearance, a real retaining undercut and interference against attempted withdrawal; hinge contact at both roots; and the closed envelope including the nominal bend. Default assembled width must stay within 0.9 mm of the main body diameter, and height within the conformal ellipsoid envelope.

The closed YZ drawing cuts at X=0.001 mm to avoid an OCCT section degeneracy exactly on the analytic sphere seam; the offset is labelled on the drawing. Closed views show final static positions. They do not establish snap force, hinge stress, support removability, wear, sealing, flow behaviour or casting-load capacity. The hinge bend is illustrative, and its strain/arc length has not been solved. The open STL is the manufacturing master.

Sloped overhangs and short bridges follow [Prusa's modelling guidance](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135); achievable unsupported angles depend on material, cooling and print settings.

The recessed cantilever follows the general snap-fit mechanism described in [Formlabs' enclosure guide](https://formlabs.com/eu/blog/designing-3d-printed-snap-fit-enclosures/); this project's dimensions are prototype choices, not process-certified values. [Protolabs' living-hinge guidance](https://www.protolabs.com/resources/blog/how-to-design-3d-printed-living-hinges/) explains why printed hinge performance needs material/process trials rather than assuming injection-moulded hinge life.
