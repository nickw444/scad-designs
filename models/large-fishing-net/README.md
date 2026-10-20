# Large fishing net

A build123d landing net with a **roughly 410 mm outside-width mouth**, a four-piece flat-printed rigid rim, a two-stem fixed-handle socket, and a twelve-panel TPU hex-mesh bag. The mouth is roughly 465 mm from throat to far end. Its sides transition smoothly from the socket into broad shoulders and a **140 mm straight far edge** with rounded corners, like a conventional landing net. All exports are STL. For scale, the [Berkley Large Snapper Net specification](https://berkley-fishing.com.au/product/large-snapper-net/) lists a 58 cm head width; this design is deliberately smaller for the intended fish and needs fewer X1C frame prints.

## Print parts

Print **one each of `frame-pear-00.stl` through `frame-pear-03.stl`**. The two end pieces retain the 14 mm wide parallel socket stems and underside M3 insert pilots. The rim is **10.5 mm wide × 10 mm high**, with a **2 mm top chamfer** and **1.2 mm bottom chamfer** along both sides. The base retains an **8.1 mm flat print face**. The [cross-section](views/frame_profile.png) shows the new profile. The three joints use 30 mm bed-contacting insertion tongues, **6.6 mm wide × 8 mm high**, with 0.12 mm nominal side fit. Each receiving pocket has a 2 mm roof, avoiding thin top walls along the joints. Each arc has its own print rotation; the largest footprint is about **235 × 236 mm** on a 255 mm bed, leaving at least 9.6 mm to the plate edge. See the [four-plate layout](views/frame_print_layout.png) and [joint detail](views/frame_lap_detail.png). The earlier 500 mm mouth needed five arcs; this smaller mouth permits four. Their actual strength, especially at the glued joints, needs a loaded test.

| STL | Quantity | Printed size / role |
| --- | ---: | --- |
| `frame-pear-00.stl` … `frame-pear-03.stl` | 1 each | Four rim pieces, at most 235.8 mm in either plate direction |
| [handle-socket.stl](build/handle-socket.stl) | 1 | Existing two-channel socket, 300 mm long |
| [handle-extension.stl](build/handle-extension.stl) | As needed | Intermediate 320 mm rigid handle section |
| [handle-end-extension.stl](build/handle-end-extension.stl) | 1 | Closed terminal 320 mm handle section |
| [net-hex-wall-pair.stl](build/net-hex-wall-pair.stl) | 6 plates | Two separate TPU wall panels per STL; 239.2 × 191.1 × 1.2 mm footprint |
| [net-hex-wall.stl](build/net-hex-wall.stl) | Alternative: 12 | Single TPU wall panel |
| [net-hex-bottom.stl](build/net-hex-bottom.stl) | 1 | Twelve-sided 200 × 200 × 1.2 mm TPU bottom |

The mesh has **1.2 mm wide and 1.2 mm high strands**, 20.45 mm hex openings across flats, and a continuous **1.2 mm wide and high joining edge** on all four sides of each wall and around the bottom. Each of the twelve wall sheets widens from **51.8 mm at the bottom** to **106.8 mm at the frame**. The bottom has twelve matching 51.8 mm edges. Whip-stitch neighbouring edges through the adjacent hex openings and around the perimeter strands. Each wall has **four 2.5 mm-bore eyelets integrated into its top edge** for separate loops over the rim: 48 frame attachment eyes in all. Only the eye pads are locally wider; each overlaps the top edge by 3 mm. The wall's full mesh height hangs below the frame; no height is folded over or consumed by a sleeve.

The [two-panel X1C layout](views/hex_pair_layout.png) shows **two independent wall bodies** with about **5 mm minimum part gap**. Its bounds are X **7.9–247.1 mm** and Y **31.9–223.1 mm**. The print clears the X1C profile's 18 × 28 mm front-left exclusion. Confirm purge, skirt, and brim paths in the slicer; a wide brim could connect the panels. All mesh sheets print flat without supports. The [flat part render](views/hex_parts.png), [bottom detail](views/hex_bottom_detail.png), and [installed assembly](views/assembled_hex_net.png) show the current geometry.

## Assembly

1. Print the four rim parts in a rigid material. Dry-fit each 30 mm curved insertion joint in numeric order from the right stem, around the rounded end, to the left stem. Glue the joints and hold the rim flat until cured. The previous pear-rim prints and old 300 mm quadrant prints do not fit this rim.
2. Install an M3 heat-set insert in each rim stem's underside pilot. Slide both 14 mm stems into the existing socket channels with glue, leaving the insert paths clear. Fasten from below with **two M3 × 10 mm cap-head bolts**. Use the keyed handle extensions and their existing insert-and-bolt joints as needed.
3. Print **six wall-pair plates** in TPU, giving twelve separate panels, plus one twelve-sided bottom. Align one narrow panel end with each bottom side. Whip-stitch adjoining 1.2 mm perimeter strands at roughly one mesh pitch intervals, passing soft braided polyester line through nearby hex openings and around both edges. Join the twelve long side seams and the twelve bottom edges with several independent line lengths. Keep knots outside the fish-contact surface; avoid cinching hard enough to cut the TPU.
4. Loop soft cord through each of the **48 top eyelets** and directly over the pear frame. Distribute the eyelets along the 1.28 m attachment length, including the narrow throat, then tension them so no large opening remains at the frame. The [assembly render](views/assembled_hex_net.png) shows the twelve walls, bottom, and indicative seam lacing.

The idealized bag bottom sits about **245 mm below the rim**; tying the top eyes directly to the frame preserves this full hanging depth. This render shows intended assembly geometry, not a deformation prediction for 95A TPU. Test the completed bag and frame with a representative wet load over a soft surface before landing fish. The slimmer, wider printed rim has not yet been physically load-tested.

## Socket and fixed handle

The socket's clamp head is **41 mm wide × 22 mm high**, blending into the unchanged 25 mm octagonal handle neck. Its rectangular channels enclose the 14 × 10 mm stems with **0.20 mm nominal side clearance**. The outer wall is at least 2.3 mm thick, including at the flared entry. The 30 mm stem insertion and the M3 × 10 mm bolts are unchanged. The upper rim halves are new; earlier printed quadrants cannot be reused. The [joint detail](views/handle_joint_detail.png), [socket entry](views/socket_entry_detail.png), and [pear-rim insertion detail](views/frame_lap_detail.png) show these interfaces.

The handle parts print with their **long axes flat on the bed and rotated 45°**, as shown on separate 255 mm plates in the [handle print layout](views/handle_print_layout.png). The STLs are already oriented and centered, with at least **7.3 mm edge clearance**. Their regular octagonal shafts are all **25 mm across flats** (about 27.1 mm across corners), with flat bases and 45° corners. The bottom of each keyed handle receiving channel is open to the bed; its ceiling also has a 45° peak. Each 320 mm section has a bed-contacting **65 mm spigot** and adds about **255 mm** of assembled handle length. The socket adds a further 110 mm of shaft length compared with the earlier version. Intermediate sections have a receiving channel; the terminal section has a solid closed free end. The male key has **0.15 mm nominal side and roof clearance** in its receiving channel. The side insert pilot is **Ø4.0 × 9 mm** and the mating side has a **Ø3.3 mm** screw passage with a **Ø5.8 × 3 mm** cap-head counterbore. The M3 × 10 mm bolt reaches about 8 mm into the pilot, leaving 1 mm before its end. All three sideways openings have 45° teardrop roofs so they print without a circular overhang in the flat handle orientation. Check fit with the chosen material before heat-setting or gluing. Print one long handle part per plate; check the slicer's purge and brim boundaries before printing. The small fastener openings may need cleaning after printing.

The [exploded fastener view](views/handle_fastener_detail.png) shows the side-entry bolt and insert. The insert pilots match the [Sonos mount's measured M3 hardware](../sonos-era-100-ceiling-mount/README.md): Ø4.4 mm insert body, Ø3.9 mm lead-in and Ø4.0 mm printed pilot. The frame-stem pilots enter from the underside and are **9 mm deep**, leaving a 1 mm roof. The socket uses underside **Ø3.3 mm** clearance holes and **Ø5.8 × 4 mm** cap-head counterbores. The bed-facing bores are accessible for build-plate support; no circular hole begins over the open channels. Their M3 × 10 mm bolts reach about 6 mm into the stem pilots and leave 3 mm before the pilot roof. **M3 × 20 mm bolts are too long for these joints.**

## Regenerate

From the repository root:

```sh
.venv/bin/python -m tools.regenerate large-fishing-net
```

The common tool builds fifteen STLs across the shared frame, two handle options, and two net options; it validates print envelopes and watertightness, checks both rigid assemblies for intersections, and regenerates the current part and assembly views.
