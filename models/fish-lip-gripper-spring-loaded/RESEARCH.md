# Spring-loaded lip gripper: design notes

The commercial background (BogaGrip, Rapala, The Fish Grip, floating ABS grips) and the fish-welfare notes are in the [first gripper's research](../fish-lip-gripper/RESEARCH.md). This file covers what is particular to the squeeze-to-open, spring-closed design.

## The product type

Floating plastic "lip grips" with a squeeze trigger, such as the Pryml Lip Grip (BCF, Australia), SAMSFX, Tsurinoya, pistro and GoodCatch, share one layout. A fixed hook forms the upper jaw. The lower jaw is a lever, opened by a trigger under the handle, and a steel spring closes it. Listings give:

- **length:** 16–25 cm;
- **weight:** 55–150 g;
- **jaw opening:** 3–5.5 cm;
- **construction:** ABS with a stainless spring and pin, a lanyard, and they float.

Sources: [GoodCatch](https://goodcatchfish.com/goodcatch-abs-plastic-fish-lip-grip-fishing-buddy/), [Tsurinoya](https://www.amazon.com/TSURINOYA-Floting-Plastic-Fishing-Accessories/dp/B01FHMGCMK), [pistro](https://www.amazon.com/dp/B0BVR922DC), [Frichy X304](https://www.voblershop.com/en/fish-lip-grip-frichy-x304-plastic/). The BCF page for the Pryml gave no specifications.

This design: 186 mm, ≈80 g, 32.5 mm opening, floats (just).

## Why not copy that layout

With a moving lower jaw, a hanging fish's weight presses down on the moving jaw and only the spring holds it shut. A steel spring manages that easily. A printed spring cannot store enough energy:

- **Energy needed:** a clamp of about 10 N, held over 35 mm of jaw travel, takes roughly 0.3–0.5 J in the spring.
- **PETG:** a flexure kept below its creep limit (≈15–20 MPa) stores only about 0.01–0.04 mJ/mm³. That would need tens of cm³ of spring, as much as the whole frame.
- **TPU:** it works at 15–35 % strain, so it stores about 0.5–1 mJ/mm³, and a few hundred mm³ is enough.

So the spring is TPU, and the layout is turned round so the spring never carries the fish's weight:

- **The lower jaw is fixed** (part of the frame). A hanging fish bears on rigid PETG.
- **The upper jaw moves,** on a lever pivoted at the butt. One part covers the trigger, riser, jaw and hook. Squeezing the trigger up lifts the jaw, because everything ahead of a rear pivot rises together.
- **A pull can't lever it open.** The pivot is about 160 mm behind the hook and nearly level with it, so a fish pulling out of the loop has almost no leverage on the spring.

## The spring: a TPU band

- **A stretched band rather than a compression part.** Tension strains the whole section evenly, so it uses its material well. It needs no room to bow, unlike the first gripper's buckling strut, which would need about 12 mm of side room for this travel. And it is one cheap, swappable part.
- **The band loops round a post standing up from a thin plate on the lever.** A loop round a post on the lever's own plane is impossible: whatever joins the post to the lever has to cross one of the strands.
- **Strain stays at 13–20 %,** where TPU 95A is close to linear and takes little set.
- **Relaxation.** TPU loses some force when held stretched. The band is the one part meant to be replaced: re-print it, or print it shorter.

## Pull-out modelling

The chin is a rigid disc, frictionless, pulled out of the loop straight and at ±20°.

**Correction to the first gripper's figures.** A disc wedged in a corner touches two faces of the same jaw. The first version of the model used only the nearest contact point, which could pick either face and get the torque badly wrong. The model now solves for all contact forces together (non-negative least squares). That changed the first gripper's results slightly in its favour (3–7 mm chins: 14.5–19.7 N). This design gives 23.5–39.8 N for 3–12 mm chins.
