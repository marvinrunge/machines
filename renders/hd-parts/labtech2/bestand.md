# Lab Tech 2 (TECHNICIAN_2_LAB_TECH): inventory, 2026-12-22

Original (Overhauled) from 35,25 / 0,0 / 90,0 / 180,0 / 215,20 / 0,85: `original.png`. Studio type `LAB_TECH`.

## Rig (world metres in the rest pose, red, classic/remake)

| node | parent | tris | size x y z | pivot | research animation |
|---|---|---|---|---|---|
| tel2.cdf | - | 10 | 2.15 x 2.49 x 0.00 | 0.00 0.00 0.00 |  |
| hip | tel2.cdf | 152 | 1.30 x 0.94 x 0.60 | 0.00 0.00 0.57 |  |
| l_w2 | hip | 264 | 0.91 x 0.67 x 0.91 | -0.61 -0.84 0.46 |  |
| l_w1 | hip | 264 | 0.91 x 0.67 x 0.91 | 0.50 -0.84 0.46 |  |
| r_w1 | hip | 264 | 0.91 x 0.67 x 0.91 | 0.50 0.86 0.46 |  |
| r_w2 | hip | 264 | 0.91 x 0.67 x 0.91 | -0.63 0.86 0.46 |  |
| body | hip | 148 | 0.46 x 0.46 x 1.26 | 0.00 0.00 1.50 |  |
| neck | body | 108 | 1.22 x 1.27 x 0.38 | 0.02 0.01 2.55 |  |
| head | neck | 84 | 1.22 x 1.32 x 0.88 | 0.02 0.02 2.62 |  |
| fplat | head | 14 | 0.41 x 0.72 x 0.40 | 0.65 0.00 2.91 |  |
| r_arm | neck | 16 | 1.14 x 0.76 x 1.12 | 0.28 0.67 2.36 | turns |
| r_wrt | r_arm | 16 | 0.69 x 0.32 x 0.90 | 1.11 0.21 1.45 | turns |
| r_fin | r_wrt | 32 | 0.94 x 0.13 x 0.38 | 1.57 0.22 2.14 | turns |
| l_arm | neck | 16 | 1.14 x 0.76 x 1.12 | 0.28 -0.66 2.36 | turns |
| l_wrt | l_arm | 16 | 0.69 x 0.32 x 0.90 | 1.11 -0.20 1.45 | turns |
| l_fin | l_wrt | 32 | 0.94 x 0.13 x 0.38 | 1.56 -0.21 2.14 | turns |

1700 triangles. The `research` animation (1.25 s) turns every arm, wrist and fork about its own pivot; nothing slides. Every one of them stays a node of its own.

## Wheels (not drawn: the shared HD wheel)

Four, nodes `l_w1`, `l_w2`, `r_w1`, `r_w2` under `hip`, texture whl_bt, 264 triangles each. Radius 0.46 (mesh 0.91 across; the rig's rolling radius
is 0.372), width 0.67. Centres x 0.50 / -0.61 to -0.63, y -0.84 / +0.86, z 0.46. The inner face lies at y 0.50 to 0.52, the base block's side at 0.47:
the wheel needs a hub or axle stub of about 0.05 m inwards. The drawings show a flush round disc on the side of the block; it does not sit on an axle
(x 0, the axles are at x 0.5 and -0.6), so it is decoration.

## Reuse
- Eye box: 0.41 x 0.72 x 0.40, two eyes, as Builder 3's (same width and depth). It sits on the front roof face, centre height 2.91, y -0.36 to 0.36.
- Wheels: the shared HD wheel. Arms: the shared arm set below. Rear emblem plate (bal4l1): a decal at the end.
## New
- `hip` (base block), `body` (column), `neck` (tray), `head`. All four are rigid to each other: nothing but arms and wheels moves, but keep the nodes.
  Build the column by hand as a plain cylinder (radius 0.23, z 0.90 to 2.16).
- Budget: hull 2000, column 100, eye box 90, two arms 1200, plus the wheels.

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
