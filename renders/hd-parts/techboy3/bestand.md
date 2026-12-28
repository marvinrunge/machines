# Tech Boy 3 (TECHNICIAN_3_TECH_BOY): inventory, 2026-12-22

Original (Overhauled) from 35,25 / 0,0 / 90,0 / 180,0 / 215,20 / 0,85: `original.png`. Studio type `TECH_BOY`.

## Rig (world metres in the rest pose, red, classic/remake)

| node | parent | tris | size x y z | pivot | research animation |
|---|---|---|---|---|---|
| tet3.cdf | - | 10 | 2.19 x 1.87 x 0.00 | 0.00 0.00 0.00 |  |
| hip | tet3.cdf | 362 | 1.56 x 1.57 x 1.53 | -0.05 -0.04 1.23 |  |
| body | hip | 100 | 1.73 x 2.85 x 1.53 | 0.03 0.09 1.89 |  |
| l_arm | body | 16 | 1.54 x 1.03 x 1.51 | -0.08 -1.08 2.36 | turns |
| l_wrt | l_arm | 16 | 0.93 x 0.43 x 1.22 | 1.03 -0.47 1.14 | turns |
| l_fin | l_wrt | 32 | 1.25 x 0.21 x 0.51 | 1.63 -0.39 2.06 | turns |
| r_arm | body | 16 | 1.54 x 1.03 x 1.51 | -0.08 1.08 2.36 | turns |
| r_wrt | r_arm | 16 | 0.93 x 0.43 x 1.22 | 1.03 0.47 1.14 | turns |
| r_fin | r_wrt | 32 | 1.25 x 0.21 x 0.51 | 1.63 0.39 2.06 | turns |
| fplat | body | 14 | 0.41 x 0.72 x 0.40 | 0.73 0.00 2.94 |  |
| r_trx | hip | 72 | 1.95 x 0.78 x 0.81 | -0.02 0.49 0.43 |  |
| r_trs | hip | 12 | 2.00 x 1.02 x 0.82 | -0.02 0.49 0.43 |  |
| l_trx | hip | 72 | 1.96 x 0.78 x 0.81 | -0.02 -0.47 0.43 |  |
| l_trs | hip | 12 | 2.01 x 1.03 x 0.83 | -0.02 -0.47 0.43 |  |

782 triangles. The `research` animation (2 s) turns every arm, wrist and fork about its own pivot; nothing slides. Every one of them stays a node of its own.

## Reuse
- Tracks: `r_trs` / `l_trs` are trks1_b, finished in HD (`aggressor-3-grunt-skirts`). The skirt is the Overseer 2's x 0.50 and the belt the Builder 3's
  x 0.55 to 0.56, both exactly. Not drawn.
- Eye box: 0.41 x 0.72 x 0.40, two eyes, as Builder 3's. It sits on the upper middle of the torso's front, z 2.74 to 3.14, y -0.36 to 0.36. The original
  face has a fold there at z 2.85; build that field as one flat face.
- Arms: the shared arm set below. They hang from the underside of the side pods (pivots y -1.08 / +1.08, z 2.36). Rear emblem plate: a decal at the end.
## New
- `body` (torso and both side pods), `hip` (neck ring, funnel and two struts that reach between the tracks). The torso does not turn against the hip
  (no upper body in the rig), but keep the two nodes.
- The torso's middle lies at y -0.03, not at 0. The two struts are paper-thin in the original and must become solid.
- Budget: torso and pods 2200, hip 700, eye box 90, two arms 1200, tracks as on the Builder.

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
