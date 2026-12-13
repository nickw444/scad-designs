# Fish lip gripper research

Research notes behind the design. All prices and specifications are as listed by the sources at the time of writing (November 2026).

## The MakerWorld reference

[Fish Lip Gripper by ColinSmith978](https://makerworld.com/en/models/530147-fish-lip-gripper) is the starting point. It is a pistol-style gripper with a sprung "top" and a handle. It needs:

- four M3 × 14 bolts, four M3 nuts, and a Ø6 × 16 mm compression spring;
- supports inside the "Top" and "Handle" parts, with PVA recommended. A 1 mm clearance is left so support remnants do not jam.

The goal here is the same tool without supports, nuts or a metal spring, and with a positive lock.

## Commercial mechanisms

| Product family | Actuation | How the jaws stay shut | Notes |
| --- | --- | --- | --- |
| **BogaGrip** (US 5,119,585, Camp) | Trigger sleeve slides on a tube; two light springs | Pin-and-cam-slot jaws; the fish's weight pulls the jaws *tighter* | Stainless, spring scale, rotating tube so a spinning fish does not twist its jaw. Jaws close to a loop around the jaw bone rather than crushing it. ([patent](https://www.freepatentsonline.com/5119585.html), [review](https://castandspear.com/boga-grip-review/)) |
| **Rapala ProGuide Lock'n Weigh** | Trigger opens a "Cam-Lock" | Cam self-tightens as the fish pulls away | 360° swivel head. Its thick "Y" head limits it to larger mouths ([TackleTour](https://www.tackletour.com/reviewrapalagrip20.html)) |
| **Fish handling tool and scale** (US 6,769,212) | Trigger moves an actuator along slots in the body | Jaws pivot "into" each other under load | Forked frame with pinned jaws, three-jaw variant ([patent](https://patents.google.com/patent/US6769212B2/en)) |
| **The Fish Grip** (original and Jr., USA) | Squeeze to close, flip to open | **Over-centre locking** | About 250 mm (Jr. 180 mm), composite that floats, "Flexheart" compliant jaw, lanyard, scale slot ([maker](https://thefishgrip.net/pages/about-the-original-fish-grip)) |
| **Generic floating ABS grippers** (SAMSFX, MOREFISHING, Frichy, pistro …) | Trigger / squeeze | Over-centre: "grip to lock, flip to open" | 160–250 mm long, 55–100 g, 30–75 mm jaw opening, float, wrist lanyard ([SAMSFX 9.6"](https://www.amazon.com/Floating-Gripper-Fishing-Grabber-Plastic/dp/B01H1WOXX4), [SAMSFX 6.8"](https://www.amazon.com/SAMS-Floating-Fishing-Gripper-Grabber/dp/B01DWB5DTQ), [GoodCatch](https://goodcatchfish.com/goodcatch-abs-plastic-fish-lip-grip-fishing-buddy/)) |
| **Floating fish holding tool** (US 2020/0128807) | Plier handles | **Planar four-bar toggle**, with a bumper limiting squeeze | Lower jaw tab locates in an upper-member slot for lateral stability ([summary](https://eureka.patsnap.com/patent-US20200128807A1)) |
| **The Lipper** | Cock-and-lock lever with a release button | Mechanical clutch; "doesn't need excessive pressure" | Reverse lever keeps the full jaw depth when open ([TackleTour](https://www.tackletour.com/reviewlippertoolslipper.html)) |

Takeaways used in this design:

1. **Close a loop, don't crush.** Good grippers enclose the lower jaw bone between two jaws that meet or overlap, so the jaw cannot slip out, rather than pinching soft lip tissue. Grip the hard tip of the lower jaw ([Master Fishing Mag](https://masterfishingmag.com/how-to-use-a-boga-grip-fish-handling-tool/)).
2. **Load must not open the jaws.** Boga and Rapala use a cam that the fish's pull tightens. The plastic grippers use an over-centre toggle. Either way, jaw load must not drive the trigger.
3. **Positive two-way operation without a return spring** is what "grip to lock, flip to open" achieves. A printed PETG spring would creep, so the cam drives the jaw both ways. The one spring in the design is a TPU force limiter (see below), not a return spring.
4. **Float, lanyard, high visibility.** Every plastic gripper floats and has a lanyard hole.
5. **Fish welfare.** A bonefish study found lip grippers injured 90% of fish exercised for one minute, including broken jaws, especially when fish were held vertically out of the water ([Danylchuk et al. 2008](https://www.bonefishtarpontrust.org/downloads/research-reports/stories/Danylchuk_et_al_2008_Lip_gripper.pdf)). Use the gripper to control the head and support the body with the other hand. Keep the fish horizontal, and keep the jaw closing force limited.

## Sizes adopted

| Quantity | Market range | This design |
| --- | --- | --- |
| Overall length | 160–250 mm | 183 mm (90 mm grip behind the guard, for small hands) |
| Weight | 55–150 g | ≈103 g estimated (15% infill) |
| Jaw opening | 30–75 mm | 50°, ≈54 mm tip-to-tip |
| Body thickness | ≈20 mm (0.79 in listed) | 20 mm handle and head, 8.45 mm across the jaw tips; the part in the mouth is a 5 mm blade |
| Floats | yes | yes, if the perimeters seal (≈17 g reserve estimated) |

## PETG tolerances

Printed-clearance guidance for separately printed PETG moving parts, which the parameters follow:

- **Pin in hole, moving fit: 0.2–0.35 mm per side.** PETG needs about 0.05–0.1 mm more than PLA because it strings and oozes ([Makelab](https://help.makelab.com/help/article/what-clearance-should-i-give-two-fitting-parts), [Sovol](https://www.sovol3d.com/blogs/news/print-in-place-3d-printing-how-to-design-hinges-joints-and-moving-parts-that-actually-work), [Meshra](https://meshra.ai/blog/3d-printed-hinge-that-works)). This design uses 0.25 mm radial at the jaw pivot and in the cam slot.
- **Face gaps between stacked parts: about 0.3 mm.** This design uses 0.25 mm to the floor and lid and 0.3 mm between the two moving layers.
- **Sliding fits a little looser than pins.** The slider has 0.3 mm per side in its guides.
- **Holes print undersize and bed edges flare (elephant's foot).** The bed edges are chamfered. The jaw bore has a two-stage clearance: an extra 0.1 mm beside the pivot's heat-set insert, in case pressing it bulges the pin ([Qidi two-stage clearance](https://qidi3d.com/blogs/print-lab/fix-loose-3d-printed-hinge-pivot-points)).
- **Strength is anisotropic.** PETG layer bonds are weaker than the in-plane lines. Every part here prints flat, so all bending loads run along the extrusion lines. Only the short Ø10 pins carry load across layers, and they are checked against a conservative 20 MPa interlayer strength.

## Mechanism exploration (why a thumb slide)

A pistol trigger was evaluated first. Several kinematic searches over pivot positions were run, kept in this project's history.

- **Rotating trigger with a cam slot.** The slot in the trigger always swept back across the jaw's hub. The best layouts kept the slot walls only 7–9 mm from the jaw pivot, where at least 16 mm was needed to clear the hub boss that locates the jaw.
- **Linear slider moving away from the pivot.** This needed a 45 mm stroke and a 55 mm jaw tail.
- **Thumb slide with a Scotch-yoke slot.** The pin line passes 17 mm above the pivot and the stroke straddles the point directly above it. The jaw follows the pin's polar angle exactly, so the drive has a zero pressure angle. The slot stays within 29 mm of the pivot and the stroke is 29 mm. A straight dwell parallel to the slide then gives a lock that jaw load cannot back-drive. This is the design.

## Fish safety: why the jaw is force-limited

A rigid cam lock clamps as hard as the thumb pushes, which is a hazard if the jaws close on a jaw bone too thick for the loop. The Fish Grip's "Flexheart" uses a compliant jaw for the same reason. Options considered:

- **Rubber pads on the jaw faces.** Rejected by choice: they wear, trap slime and need a third material on the jaw.
- **A flexible PETG jaw.** A PETG flexure soft enough to cap the force at about 10–20 N would creep under a sustained locked load.
- **A cam-driven hub and a separate beak with a TPU 95A spring between them (adopted).** TPU recovers well from repeated compression, and TPU 95A was already on hand. A short, pre-bowed strut was chosen over a ring or block because it buckles. Below its buckling load it is stiff, so the beak holds firm. Past that load its force stays almost constant, so it caps the clamp instead of rising with deflection. A ring that was tried first only held about 5 N before giving, against a 15 N cap.

The other two safety rules:

- **Tips must not scissor.** The upper jaw's hook closes face to face onto a ridge on the lower jaw, stopping 1.2 mm short, and never passes it.
- **No pinch points.** Apart from that slot, where the squeeze is capped by the strut, nothing reachable comes within 3 mm of the moving jaw, a gap a lip cannot be trapped in.

The TPU model assumes a modulus of 26 MPa for printed 95A. Published values for 95A filaments range widely (roughly 20–40 MPa, depending on brand and print settings), so the force cap must be checked on the printed part.

## Small fish: a sprung jaw must not be levered open

A force-limited jaw only helps if a fish pulling away cannot use the same give to escape. The first flexible-jaw version had a 3 mm gap between rounded, sloped tips. A 2D pull-out simulation (`pullout.py`) found that a 4–10 mm chin could get out with 3–10 N of pull. That is less than a small snapper thrashing: a 25–30 cm snapper weighs about 0.25–0.45 kg.

Neither a smaller gap nor a stiffer strut fixed that on its own: both still let chins out at 4–13 N. The cause was the hook's 35° back face. A chin pulled against it pushed up and forward, about 55 mm from the pivot, and that turned the beak open. Two changes fixed it:

- **A square hook with a vertical back face.** The chin's pull now acts only 13–19 mm below the pivot, with about 3× less leverage.
- **A thin slot under the hook.** Chins too small to reach the face must wedge into a 1.2 mm slot between the hook's flat underside and the lower jaw.

Result: 3 mm chins need about 14.5 N to get out, 5 mm about 18 N, 7 mm about 20 N, and 7.5 mm and up are held by the beak's hard limit, all without raising the clamp cap. These figures are the worst of a straight pull and pulls 20° up and down.

## Small mouths: only the upper jaw's front goes in

The lower jaw stays outside, under the chin. Only the upper jaw's front goes into the mouth, just behind the chin, between the two halves of the fish's lower jaw, where the mouth is narrowest. In the first versions that front was the full 11.3 mm body thickness and its hook was 19 mm tall. Two changes reduced it:

- **A 5 mm blade.** Ahead of a 45° ramp the upper jaw is a single layer. It is the layer the lower jaw also occupies, so the jaws still close face to face rather than passing each other.
- **A shorter hook.** A 6 mm ridge on the lower jaw, which is outside the mouth, takes the lower part of the closure, so the hook is 13 mm tall. With its own vertical back face, the ridge also holds 3–4 mm chins a little harder than the deep hook alone did. Mid-size chins need slightly less pull, but still at least 15 N.

The blade keeps the full 1.5 mm edge rounding. At its weakest section it carries 18 MPa under the 4 kg × 2 design load, against a 20 MPa limit (half of PETG's in-plane strength).

A purely radial back face (an arc about the pivot) would give zero opening leverage. However, without friction it lets the chin slide up the face and pry the beak's underside instead, so it was not used.

The pull-out model was later corrected: a chin wedged in a corner touches two faces of the jaw at once, and the model now solves for all the contact forces together instead of using the nearest contact. That raised the figures above slightly (they were 11–19 N for 3–7 mm chins).
