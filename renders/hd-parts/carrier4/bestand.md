# Resource Carrier 4 (RESOURCE_CARRIER_4): inventory for building by hand

Metres, x forward, y towards the `r_*` nodes, z up. Exact corners from `classic/models/red` (unbevelled); the Overhauled model
(`classic/remake`) is the same shape with bevels. Mirrored in y to within 0.04 m. Pictures: `original.png` (35/25, 0/0, 90/0 | 180/0, 215/20, 0/85),
`huelle.png` (the hull alone, 35/25, 215/20 | 0/0, 90/0).

It is a **hovercraft: no wheels, no tracks**. The ore load is **not shown** in the game: loading only draws rings of light on the ground round the
machine (`SupportEffects.Loading` / `Rings`), sized by its bounding box. The hull is closed, there is no load bed to keep free.

## Nodes

| node | parent | pivot | box min / max in its own space | tris | moves | HD |
|---|---|---|---|---|---|---|
| trr4.cdf | - | 0,0,0 | -5.28 -8.14 0.05 / 5.24 8.15 0.05 | 10 | no (shadow plane) | stays |
| hip | trr4 | 0, 0, 3.5 | -6.0 -4.19 -3.1 / 5.91 4.19 3.1 | 478 | idle: bobs up and down 1.0 m in 8.86 s, everything rides on it | **new** |
| r_hv | hip | 0, 2.5, 2.0 | -3.59 0.26 -4.87 / 2.36 6.23 0.54 | 140 | only with the hip | **finished**, see below |
| l_hv | hip | 0, -2.5, 2.0 | mirror | 141 | only with the hip | **finished** |
| fplat | hip | 5.38, 0, -1.08 | -0.40 -0.69 -0.20 / 0.01 0.69 0.20 | 14 | no; 4 eye sprites, 2 antenna spinners | finished box, resized |

## Engines: finished, nothing to draw or build

The Knight 5's engine (`classic/built/models/red/AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3.json`, nodes `r_hv`, `l_hv` and their 10 `flap_*` children each)
is this engine at exactly half size: **scale 2.0 uniformly, pivots included**. The original boxes agree on all axes (-1.80 0.12 -2.44 x 2 = -3.60 0.24 -4.88).
Tried in the Studio: `triebwerk-probe.png` (made by `triebwerk-probe.py`, model `triebwerk-probe.json`); it sits right and meets the hull's shaft.
Triangles: 910 + 10 x 44 per engine, 2700 for both. The Knight's rig also has a `flaps` entry, which the probe did NOT carry over.

## Hull (hip space), half with y >= 0

| point | x | y | z | what |
|---|---|---|---|---|
| A | -4.47 | 3.34 | -2.08 | rear, bottom edge |
| B | -4.97 | 3.68 | -1.07 | rear, belt line (widest) |
| C | -4.26 | 1.77 | 2.06 | rear, roof edge |
| D | 3.33 | 3.54 | -2.08 | front, bottom edge |
| E | 3.61 | 3.89 | -1.07 | front, belt line (widest) |
| F | 3.30 | 1.80 | 2.06 | roof, front edge |
| G | 4.65 | 1.77 | -2.08 | nose, bottom |
| H | 6.00 | 1.94 | -1.07 | nose edge, outer corner |
| I | 6.00 | 1.43 | -1.07 | nose edge, inner corner of the notch |
| J | 5.12 | 1.43 | -1.73 | eye plate, bottom |
| K | 5.12 | 1.43 | -0.04 | eye plate, top |

Faces: rear wall A-B (lower bevel) and **B-C** (trapezoid with the three exhausts); side C-F-E-B; lower bevel B-E-D-A; roof C-F; bonnet F-K-I-H and F-E-H;
lower nose E-H-G-D; underside flat at z -2.08.

- **Eye plate**: flat, upright at x = 5.12, y -1.43 to 1.43, z -1.73 to -0.04, at the back of a notch cut into the nose edge (its side walls are the
  triangles J-K-I). The eye box covers x 4.98 to 5.39, y -0.69 to 0.69, z -1.28 to -0.88. Keep this plate plain.
- **Side window** (triangular pocket in the face F-E-H): corners (3.76, 2.19, 1.04), (3.76, 3.49, -0.69), (5.36, 2.19, -0.69), deepest corner (3.76, 2.19, -0.69).
- **Engine shaft**: hexagonal bar along y from -4.19 to 4.19, centre x 0, z 0.80, half axes 0.94 (x) and 0.81 (z). Only |y| about 2.2 to 3 shows once the engines are on.
- **Exhausts** on the rear wall (painted; read off the picture, +/- 0.1): three round openings, radius about 1.0, at (y 0, z 1.2) and (y +/-1.9, z -0.2).
- **Roof, rear half** (about x -4.0 to -1.3, y -1.7 to 1.7): yellow ribs across, in a black field. Side, rear half: black field with a small louvre and thin
  yellow strips. Side, front half: black vent field (about x 2.2 to 3.4) behind the window. All paint in the original.

### Flaps on the hull (8 single quads, stripes on the outer third, no thickness in the original)

Two corners at the hull | two outer corners, the other side mirrored in y:

- rear roof: (-4.15, 1.80, 2.01) (-4.14, 0.05, 2.03) | (-4.89, 1.34, 3.08) (-4.88, 0.49, 3.09)
- rear side: (-4.37, 2.16, 1.42) (-4.84, 3.27, -0.54) | (-5.82, 3.19, 1.62) (-6.00, 3.75, 0.65)
- rear bottom: (-4.31, 1.36, -2.01) (-4.28, 3.10, -2.02) | (-5.05, 1.80, -3.07) (-5.03, 2.65, -3.08)
- front bottom: (3.49, 3.37, -2.03) (4.50, 1.95, -2.03) | (3.17, 2.57, -3.10) (3.66, 1.88, -3.10)

Each is about 1.75 m wide at the hull, 0.85 outside, 1.3 long (the rear side ones 2.3 / 1.1 / 1.7). The Knight's `flap_*` (0.98 x 0.08 x 0.53, 44 tris, same
trapezoid) scaled to these sizes can serve for all eight.

## Finished parts that fit

- Engines with their flaps: Knight 5, x 2 (above). Hull flaps: the same Knight flap.
- Eye box: 0.41 x 1.38 x 0.40, the same box as on the Resource Carrier 3 (Studio form C). The widest finished one is the Reaper 3's (0.41 x 1.06): widen 1.30 in y, eyes from the original.
- Budget: 8000 - 2700 (engines) - 90 (box) - 350 (flaps) leaves about 4800 for the hull; it needs far less.

## In common with others

- Carrier 5: only the general language (red plates, dark frames, warning stripes), no common shape.
- Brain Box 5 and the Spy Locators 3 and 5 wear the same engine at other sizes.

## Drawing

`A.png` (guide for hand modelling; `freigabe.png` beside the original). From `a1.png` and `a2.png` (2 Gemini pictures), the bonnet evened out and the lower band
turned to gunmetal by hand (`../geo2/flicken.py`, `../geo2/fertig.py`). Take from it: colour fields, black band round the middle, exhaust rings, louvres, lamps, windows. Do not take from it:
the hull flaps, which stayed the old flat ones (use the Knight's), the round shaft stubs' open ends (they vanish in the engines), the exhausts' exact places
(slightly smaller than the original's painted ones).
