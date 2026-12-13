# MakerWorld listing (draft)

Not yet published. Before listing, print and test the gripper:

- slide action, lock and detent;
- the beak's give with a luggage scale (about 8 N at the tip);
- a 5 mm dowel locked in the jaws should take at least 15 N to pull out;
- a static pull on the closed jaws.

## Title

Locking fish lip gripper: support-free PETG + TPU, thumb-slide cam lock, force-limited jaw

## Description

A one-handed lip gripper that prints without supports and needs only five M3 bolts and inserts: no nuts, metal springs or pins.

Push the thumb slide forward to close the jaws. In the last few millimetres a straight dwell in the cam slot locks them and a detent clicks. A thrashing fish cannot drive the slide back. Pull the slide back to release.

The upper jaw is built to be kind to the fish:

- **It closes through a small TPU 95A strut.** The jaw holds firm, but if it closes on something too thick it gives at about 13 N instead of crushing it. However hard you push the slide, the clamp force cannot rise past that.
- **No scissoring.** The upper jaw's hook closes face to face onto a ridge on the lower jaw and stops 1.2 mm short, so the jaws never pass each other.
- **No pinch points.** Apart from that slot, nothing a lip can reach comes within 3 mm of the moving jaw.
- **It still holds small fish.** The hook is square, with a vertical back face, so a fish pulling its chin out can't lever the sprung jaw open. In simulation a 5 mm chin needs about 18 N to escape, and chins of 7.5 mm and up are held whatever the pull.

The jaws close into a loop around the fish's lower jaw instead of crushing the lip. Only the front of the upper jaw goes into the mouth, and it is a rounded 5 mm blade with a hook 13 mm tall, so it suits small mouths as well as large ones. At 183 mm long it is about the size of The Fish Grip Jr., with a 90 mm grip sized for small hands: rounded edges, finger grooves and a palm swell. With low infill the tool floats, and the lanyard hole doubles as a scale hook point.

### Parts

- **Plate 1:** Frame (`fish-lip-gripper-frame.stl`), floor down, PETG, 4 walls, 15% gyroid.
- **Plate 2:** Lid (`fish-lip-gripper-lid.stl`), mating face down, PETG, 4 walls, 15% gyroid.
- **Plate 3:** Upper jaw (`fish-lip-gripper-upper-jaw.stl`), jaw hub (`fish-lip-gripper-jaw-hub.stl`) and thumb slider (`fish-lip-gripper-thumb-slider.stl`), as exported, PETG, 6 walls, 40% infill.
- **Plate 4:** Jaw spring (`fish-lip-gripper-jaw-spring.stl`), **TPU 95A**, 100% infill, 20–25 mm/s.

All parts are already in print orientation. No supports are needed.

### Hardware

- **5 × M3 heat-set inserts:** about Ø4.4 mm body, Ø3.9 mm lead-in, into printed Ø4.0 × 9 mm pilots.
- **5 × M3 × 10 mm cap-head bolts:** heads no larger than Ø5.5 × 3 mm. Use stainless steel if you fish in salt water.

### Assembly

1. Heat-set the five inserts into the frame: one in the top of the pivot pin and four in the posts.
2. Clean any stringing from the bores, the cam slot and the strut channel.
3. Drop the slider into its channel with the thumb pad up through the opening, then pull it fully back.
4. Lower the upper jaw (beak) onto the pivot pin, boss first, and swing it open.
5. Lower the hub onto the pin on top of it, with the beak's lug in the hub's pocket and the slider's pin in the slot.
6. Bow the TPU strut slightly and press it into its channel between the lug and the hub, with the bow facing away from the pivot. It is deliberately 0.6 mm too long.
7. Fit the lid and the five bolts.

With the jaws locked, push the beak tip open with a finger. It should feel firm, then give and spring back.

If the beak gives too easily or too hard for your TPU, regenerate just the spring from the parametric source with a different `strut_width`. The cap scales roughly with width cubed.

Use the gripper to control the head while you support the fish's body. Seat the chin well back in the loop, behind the hook. Don't hang fish vertically by the jaw.

## Metadata

- **Category:** Sports & Outdoors
- **Tags:** `fishing`, `fish grip`, `lip gripper`, `fish lip grip`, `catch and release`, `fishing tool`, `petg`, `tpu`, `no supports`
