# Brain Box 5 (TECHNICIAN_5_BRAIN_BOX): inventory, 2026-12-22

Original (Overhauled) from 35,25 / 0,0 / 90,0 / 180,0 / 215,20 / 0,85: `original.png`. Studio type `BRAIN_BOX`.

## Rig (world metres in the rest pose, red, classic/remake)

| node | parent | tris | size x y z | pivot | research animation |
|---|---|---|---|---|---|
| teb5.cdf | - | 4 | 1.89 x 3.72 x 0.00 | 0.00 0.00 0.00 |  |
| hip | teb5.cdf | 55 | 0.96 x 1.02 x 1.71 | 0.00 0.00 2.08 |  |
| l_hv | hip | 141 | 1.96 x 1.87 x 2.20 | 0.00 0.00 2.00 |  |
| r_hv | hip | 140 | 1.96 x 1.96 x 2.20 | 0.00 0.00 2.00 |  |
| body | hip | 134 | 1.05 x 2.20 x 1.21 | 0.00 0.00 2.53 |  |
| r_arm01 | body | 16 | 1.82 x 0.61 x 1.21 | -0.28 1.00 3.33 | turns |
| r_wrt01 | r_arm01 | 16 | 1.14 x 0.43 x 1.01 | 1.28 0.99 4.15 | turns |
| r_fin01 | r_wrt01 | 32 | 1.25 x 0.18 x 0.51 | 2.14 1.00 3.47 | turns |
| r_arm | body | 16 | 1.53 x 1.20 x 1.33 | -0.11 0.70 2.96 | turns |
| r_wrt | r_arm | 16 | 0.92 x 1.21 x 0.52 | 1.01 1.64 1.97 | turns |
| r_fin | r_wrt | 32 | 1.25 x 0.48 x 0.32 | 1.61 0.74 2.21 | turns |
| fplat | body | 14 | 0.41 x 0.72 x 0.71 | 0.76 0.00 3.18 |  |
| l_arm01 | body | 16 | 1.82 x 0.61 x 1.21 | -0.28 -0.99 3.29 | turns |
| l_wrt01 | l_arm01 | 16 | 1.14 x 0.43 x 1.01 | 1.28 -0.98 4.11 | turns |
| l_fin01 | l_wrt01 | 32 | 1.25 x 0.18 x 0.51 | 2.14 -0.99 3.43 | turns |
| l_arm | body | 16 | 1.61 x 1.00 x 1.32 | -0.13 -0.72 2.98 | turns |
| l_wrt | l_arm | 16 | 0.88 x 1.16 x 0.75 | 1.08 -1.47 1.94 | turns |
| l_fin | l_wrt | 32 | 1.26 x 0.45 x 0.38 | 1.64 -0.63 2.38 | turns |

744 triangles. The `research` animation (2 s) turns every arm, wrist and fork about its own pivot; nothing slides. Every one of them stays a node of its own.

## Reuse
- Eye box: 0.41 x 0.72 x 0.71, FOUR eyes (2 x 2), the size of the Behemoth 4 and 5's box. It sits on the front of the head, z 2.82 to 3.53, y -0.36 to
  0.36. The original face folds slightly there; build it flat.
- Arms: four of the shared arm set below, two pairs: `*_arm01` start at the top rear of the head and reach over it, `*_arm` at its lower sides.
- **The leg housings `l_hv` / `r_hv` are shared with unfinished machines**: the Spy Locator 5 has exactly the same mesh (this one is it x 1.64), the
  Resource Carrier 4 (0.33 / 0.33 / 0.41) and the Spy Locator 3 (1.33 / 1.33 / 1.64) the same with another height (`geschwister.py`). Building it once
  serves all four, so check before drawing those three.
- Rear emblem plate (bal4l1) and the side emblems (logo1): decals at the end; the outer side plates are drawn plain for them.
## New
- `body` (head with cheeks), `hip` (neck and wedge), one leg housing with its beam and toes (the other mirrored).
- The machine hovers: no walking animation, the housings do not move against the hip. No tracks, no wheels.
- The toes and the rear toe plate are paper-thin in the original and must become solid, about 0.05 m.
- Budget: head 1500, hip 300, two housings 2 x 1100, eye box 90, four arms 2400 = about 6500.

## The arm set is shared by all three Technicians

- `arm`, `wrt` and `fin` are the same three meshes everywhere (16 + 16 + 32 triangles, `teile.py`, `geschwister.py`): Tech Boy 3 and Brain Box 5
  at the same size (arm and wrist cross-section 0.99 on the Brain Box), Lab Tech 2 at 0.74 to 0.75. Left and right are mirrored (y).
- One HD arm set therefore serves 8 arms: Lab Tech 2, Tech Boy 2, Brain Box 4. Its drawing is `../labtech2/arme.png` (upper arm, forearm and fork as
  three loose pieces from 50,25 / 130,20 / 90,0 / 270,0, at the Tech Boy's size).
- Only colour differs in the original: upper arm dark steel on the Tech Boy and Brain Box, red like the forearm on the Lab Tech; fork bright on the
  Lab Tech. The drawing has a dark upper arm. A red one for the Lab Tech would be a repaint.
- Local shape, left side, Tech Boy size: arm from y -0.13 to -2.09 (0.62 x 0.64 thick at the shoulder), wrist y 0.01 to -1.39 (0.43 x 0.37),
  fork y 0.25 to -1.00 (0.18 x 0.51). The pivot is the node's origin; the thick end of arm and wrist lies there, the fork overhangs its pivot by 0.25.
- The fork is ONE rigid node with two prongs; they do not open.
- No finished HD arm fits: the Builder 3's has two claw halves and thick tubular armour, a different shape. No finished node matches either.
- Budget: arm 250, wrist 200, fork 150 = 600 triangles an arm.
