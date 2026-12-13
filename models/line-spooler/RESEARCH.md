# Line spooler research

These are the research notes behind the design, gathered in November 2026. Several manufacturer pages blocked automated fetches. Those facts come from retailer copies of the manufacturer text, and are flagged where that matters.

## Commercial spooling stations

| Product | Supply-spool mount | Tension | Spinning vs baitcast | Drive and base | Complaints |
| --- | --- | --- | --- | --- | --- |
| **Piscifun Speed X** ([maker](https://www.piscifunfishing.com/product/piscifun-speed-x-fishing-line-winder-with-unwinding-spooling-station-for-spinning-cast-and-spincast-reels/)) | Cone adaptor for **10–25 mm bores**; clamp opens to 105 mm | Clamp pressure on the cone | Both, plus an unwinding function | Hand crank on a rod between reel seat and cradle | Cone holds spools worse than the older two-bushing version; won't take big filler spools ([USAngler](https://usangler.com/best-fishing-line-spooler/), [F&S](https://www.fieldandstream.com/outdoor-gear/best-fishing-line-spoolers/)) |
| **Piscifun original winder** ([maker](https://www.piscifun.com/products/piscifun-fishing-line-spooler-fishing-line-winder)) | **9 mm bushing** for small bores, two sleeve sizes | One knob closes the arms and sets tension | Locks the rotor for baitcast, frees it for spinning | Rod-mounted or suction cup | Tension slips; the suction cup doesn't hold |
| **KastKing Radius / Kalibrate** ([Kalibrate](https://kastking.com/products/kastking-kalibrate-line-spooler)) | Threaded T-handle spindle, up to a 1/4 lb spool, 3.5 × 4.5 in | Elastic band around the flange ([blog](https://kastking.com/blogs/buying-guides-reviews/how-does-line-spooler-prevent-line-twist)) | **Re-aims the spool**: axis parallel to the rod and face toward the reel for spinning reels | Clamps to rods 0.15–1.0 in | – |
| **Berkley Portable Line Spooling Station** ([catalog](https://storage.westernbass.com/brochures/2016_berkley/page219/index.html)) | Spool arm with "tension cones", up to a 1/4 lb spool | Spring-loaded arm | Arm turns 90° so the spool face points at the reel | **Hex shaft for a drill** | Spindle too small for big bores, so spools **wobble**; springs too weak ([BassResource](https://www.bassresource.com/bass-fishing-forums/topic/178296-berkley-portable-line-spooling-station/), [Tackle Warehouse](https://www.tacklewarehouse.com/Berkley_Portable_Line_Spooler_Max/descpage-BMXT.html)) |
| **Daiichi Seiko Kousoku Recycler 2.0** ([naturum](https://www.naturum.co.jp/product/?itemcd=2405270)) | **Ø8 mm shaft**; spools up to 75 mm wide, Ø200 | Collar and two nuts | – | 3.5:1 gear, 43 mm clamp, 460 g | – |
| **Daiwa Line Spooler** ([Daiwa](https://www.daiwa.com/jp/product/7egoewk)) | Three attachment types | Up to about 2 kg | – | 3.8:1 gear, 45 mm clamp | – |

**Drill-driven strippers.** The Berkley Line Stripper Max and the KastKing Line Gobbler both use a metal hex shaft in a cordless drill. Both use the drill's slip clutch (or a built-in one) so the reel isn't thrown when the line comes tight. Both have a removable end plate so the wad of old line slides off ([Berkley](https://www.amazon.com/Berkley-1476665-Line-Stripper-Black/dp/B07HHS1W5F), [KastKing](https://kastking.com/products/kastking-line-stripper-for-cordless-drill)). For a spinning reel nothing turns the reel: with the bail open, the line peels off the spool lip toward the take-up.

## Printable designs, and filament respoolers

- **Line strippers on Printables** ([vidision](https://www.printables.com/model/928558), [fiferguy](https://3dgo.app/models/printables/574884), [b1tshifter](https://www.printables.com/model/1071214), [Lukáš Novotný](https://www.printables.com/model/1627589)):
  - Shank: a printed ¼" hex, or a captured M5 bolt head. The vidision V2 thickened its driveshaft. fiferguy prints the shaft **lying down at 100% infill**.
  - Advice: don't hit the end of the line at full speed. A conical or removable end lets the line slide off.
- **Supply holders with drag**:
  - Almost all use **axial compression of a friction face** by a nut or knob, usually with a metal spring and an O-ring or rubber pad ([Sergiu 1358359](https://makerworld.com/en/models/1358359), [ColinSmith978](https://makerworld.com/models/2651594), [Wccc111](https://makerworld.com/en/models/1709758)).
  - ColinSmith978's V2 reinforced the printed thread on its shaft. Wccc111 warns that printed threads need hole compensation.
  - [tacoh](https://www.printables.com/model/926889) uses M3 heat-set inserts, installed so the bolt pulls them into the part.
  - None found used a printed flexure brake.
- **Filament respoolers**:
  - The [Pastamatic](https://makerworld.com/en/models/16606) is drill-driven through ¼" hex stock, on 14 ball bearings, with a 100% infill spindle.
  - [The Respool Tool](https://makerworld.com/en/models/22503) says to use **drill speed 1, clutch 6**, and ships a 5-perimeter modifier because "kickback breaks the print".
  - [nicky3D](https://makerworld.com/en/models/59524) moved to ball bearings "for safe drill use and not overheating/melting parts".
  - The [Bambu forum review thread](https://forum.bambulab.com/t/best-worst-re-spoolers-2024-please-share-good-bad-recommendations/69094) reports a printed axle broken by a drill. It also says friction brakes "need wide contact to avoid melting printed plastic", and that some designs only worked once screwed to a base.

## Practice: twist, tension, removal

- **Twist on spinning reels.** The usual advice is to let the line peel off the face of a stationary spool, the way it leaves a spinning reel, rather than off a rotating spool ([Field & Stream](https://fieldandstream.com/stories/fishing/how-to-spool-a-spinning-reel)). Sources disagree about which face. Everyone agrees on the test: wind 10–20 turns, drop slack, and flip the spool if the line twists ([Mercury](https://www.mercurymarine.com/us/en/lifestyle/dockline/7-tips-for-properly-spooling-a-spinning-reel)). Commercial spoolers do this either by re-aiming the spool (KastKing, Berkley) or by spinning the supply spool with the rotor (Piscifun).
- **Tension.** Shimano's recommended spooling tension, quoted via [cybangler](https://cybangler.com/reel-line-spooling-tension/) (the [original table](https://fish.shimano.com/ja-JP/support/c/product-related/reel/itomaki_tension_list.html) would not fetch), is:

  | Reel size | Nylon / fluorocarbon | PE braid |
  | --- | --- | --- |
  | 1000–C5000 | 150–300 g (1.5–2.9 N) | 400–600 g (3.9–5.9 N) |
  | SW5000–6000 | 300–500 g | 1.0–1.5 kg |

  Shimano also advises easing off for the last third of the spool.
- **Braid.** YGK says never to tension braid above the expected drag. Don't pinch PE in a towel, because it heats toward its melting point. Brake the spool, not the line ([YGK](https://xbraidygk.co.jp/line/), [Tasline](https://tasline.com.au/blogs/tasline/spooling-advice)).
- **Removing old line** ([BassResource](https://www.bassresource.com/bass-fishing-forums/topic/266045-best-line-strippers/)): use no spool tension. Do a few slow turns with the drill, then speed up. Reverse briefly at the end to loosen the pack so it slides off.

## Spool and line dimensions

- **Bores.**
  - US manufacturers publish no bore sizes.
  - One Berkley Trilene filler spool measured **89 mm × 22 mm with a ~10 mm bore** ([MakerWorld](https://makerworld.com/en/models/474102)).
  - **Ø16 mm is the common Japanese standard** ([lurebank](https://lurebank.com/store_item.php?id=LBSP)).
  - Proxy ranges from spooler specs: Piscifun cone 10–25 mm, Piscifun bushing 9 mm, Daiichi shaft Ø8, Lurebank 6–18 mm.
- **Widths and flanges.** Spoolers take spools 20–140 mm wide. Filler and 1/4 lb spools are about 90–115 mm across.
- **Reel capacity** (Penn Battle III, [mysticparts](https://www.mysticparts.com/PennParts/ReelSpecs/PennBattleIII.aspx)):
  - 4000 size: 220 yd of 10 lb mono, or 260 yd of 20 lb braid.
  - 6000 size: 230 yd of 20 lb mono.
- **Line diameters.** Trilene XL mono runs 0.28 mm (10 lb) to 0.41 mm (20 lb) ([Kokanee](https://www.kokaneetackle.com/p-534-berkley-trilene-xl.aspx)). PowerPro braid runs 0.23 mm (20 lb) and 0.28 mm (30 lb) ([Omnia](https://www.omniafishing.com/p/powerpro-spectra-braid)).

## PETG design data used

| Quantity | Value | Source |
| --- | --- | --- |
| Tensile, in plane vs across layers | 38.5 vs 19.0 MPa | [Ultimaker PETG TDS](https://um-support-files.ultimaker.com/materials/2.85mm/tds/PETG/Ultimaker-PETG-TDS-v1.00.pdf) |
| Modulus | 1.5–1.6 GPa | [Prusament PETG TDS](https://cdn.shopify.com/s/files/1/1745/6181/files/prusament-petg-v0-technical-data-sheet.pdf) (check against the standard grade) |
| Sliding / running fit | 0.15–0.2 / ≥ 0.2 mm per side | [UAL CCI wiki](https://wiki.cci.arts.ac.uk/books/digital-fabrication-lab/page/design-the-clearance-and-tolerance), [UZH FDM guide](https://www.amf.uzh.ch/dam/jcr:fd1ee024-1a98-488b-89ec-ffd85befa786/Design-Guideline-FDM.pdf) |
| Printed threads | 45° flanks print without support; about 0.3 mm radial clearance | [45° thread generator](https://makerworld.com/en/models/2858734), maker reports |
| Heat-set insert pilot (Ø4.4 knurl) | Ø4.0 mm, depth = insert + 1 mm, wall ≥ 1.6–2 mm | [CNC Kitchen](https://cnckitchen.com/blog/are-our-heat-set-insert-datasheets-wrong), [accu](https://accu-components.com/us/p/488-threaded-insert-hole-size-charts-for-3d-printing-pla-petg-resin) |
| Elephant-foot relief | about 0.2 mm, plus a 0.4 mm bed-edge chamfer | [Prusa KB](https://help.prusa3d.com/article/elephant-foot-compensation_114487) |
| Creep | Preloaded printed springs relax over days; keep them adjustable and unload them in storage | [Coimbra study](https://estudogeral.uc.pt/handle/10316/102830), [Hackaday](https://hackaday.com/2026/04/27/the-challenges-of-3d-printing-reliable-springs/) |
| PETG-on-PETG friction | **No reliable figure found.** The models take μ = 0.2–0.4 (nominal 0.3) and show the band | – |

## What the design takes from this

1. **One spindle, Ø8-class.**
   - An 8 mm across-flats hex fits Berkley's ~10 mm bores bare (as on Daiichi's Ø8 shaft). Its 9.24 mm across corners fit every 10 mm chuck.
   - The spindle prints lying down, as fiferguy does, so torsion and bending run along the layers.
   - Cones take Ø13.5–30 bores, like the Piscifun cone, but on a stiffer spindle than Berkley's.
2. **Brake the spool, not the line, and make the brake adjustable and releasable.**
   - A drum on the spindle, pressed by a flexure leaf: wide contact, low pressure.
   - Set by a dial that cannot back-drive and that falls to free spin at zero. Free spin is for stripping, where the line should run without drag.
   - The leaf is unloaded in storage because PETG creeps.
3. **Support both twist strategies.**
   - Rotating supply with drag.
   - Stationary face-feed for spinning reels: dial up to lock the spool, and aim the reel along the spindle axis.
4. **Clamp it to something.** Every light stand tips under a few newtons of line pull at spindle height. The stand hooks under a table edge with a printed screw.
5. **Respect drill failure modes.**
   - A short, lying-down stub.
   - Drill on its lowest clutch setting and a slow speed.
   - Stop before the line end comes tight.
6. **Swappable spools for both jobs.** The printed spool is the take-up when stripping and the store for spare lines. Its cap unbolts so a wad of old line slides off the tapered barrel, like the Berkley and KastKing end caps.
