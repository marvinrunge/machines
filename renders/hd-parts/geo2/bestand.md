# Geo Locator 2 (GEO_LOCATOR_2): inventory

Metres, x forward, y towards the `r_*` nodes, z up. Corners from `classic/models/red` (unbevelled). Pictures: `original.png` (35/25, 0/0, 90/0 | 180/0, 215/20, 0/85),
`huelle.png` / `vorlage.png` (hull, head, dish alone, without emblem plate: 35/25, 215/20 | 0/0, 90/0).

## Nodes

| node | parent | pivot | box min / max in its own space | tris | moves | HD |
|---|---|---|---|---|---|---|
| log2.cdf | - | 0,0,0 | shadow plane | 10 | no | stays |
| hip | log2 | 0.14, -0.03, 0.80 | -1.64 -1.54 -0.64 / 1.64 1.54 0.64 | 68 | no | **new** |
| head | hip | -0.14, 0.03, 1.25 | -1.16 -1.41 -1.36 / 1.16 1.41 0.57, antenna blade up to 2.37 | 34 | **clip "locate" (2.67 s): sways 10 degrees left and right about z** | **new**, a piece of its own |
| radar | head | -0.51, -0.71, 0.17 | -1.22 -0.32 -0.09 / 0.73 0.62 2.64 | 6 | **clip "locate": one full turn about its own z axis** | **new**, a piece of its own |
| fplat | head | 1.23, 0.03, -0.08 | -0.40 -0.53 -0.20 / 0.01 0.53 0.20 | 14 | with the head; 3 eye sprites, 2 antenna spinners | finished box, resized |
| l_trs / r_trs | hip | -0.14, -2.67 / 2.73, -0.15 | -2.39 -1.45 -0.66 / 2.36 1.40 0.69 | 12 each | no | `skirts-co256`, finished |
| l_trx / r_trx | hip | -0.14, -2.67 / 2.73, -0.15 | -2.36 -1.03 -0.66 / 2.32 0.97 0.69 | 72 each | belt runs (-2 repeats per m) | `belt_overhauled.py` + `tread-plates` |

**No wheels.** Head, dish and hull must be three pieces when it is built: cut the drawing's model at the ring seam between hull and head (hip z 0.64 to 0.68) and at
the dish's pin.

## Shapes to keep

- **Hull**: foot x -1.39 to 1.36, z -0.64; belt line x +/-1.64, z 0.04; y +/-1.54 all the way; top is a hexagon at z 0.64: (-1.34, -0.57) (-1.34, 0.65) (-0.23, 1.42) (0.98, 0.65)
  (0.98, -0.57) (-0.23, -1.41). The hull stops at y +/-1.54, the skirts begin at about 1.24 to 1.33 from the middle: hull and skirts overlap a little, so nothing may stick out at the sides.
- **Head** (head space): foot hexagon at z -0.57: (+/-1.16, -0.57) (+/-1.16, 0.65) (-0.05, +/-1.41); second ring at z -0.12: (+/-1.08, -0.54) (+/-1.08, 0.60) (-0.05, +/-1.32);
  top ring at z 0.39: (-0.58, -0.78) (-0.58, 0.82) (0.46, 0.82) (0.46, -0.77); tip (-0.02, 0.01, 0.57). Below it a hidden peg down into the hull (tip at z -1.36).
- **Eye box place**: front of the head, x 0.83 to 1.24, y -0.50 to 0.56, z -0.28 to 0.12 (head space). The head's front there must be a flat plain face.
- **Antenna blade** (head space): one flat triangle, foot (0.23, 0.84, 0.01), top (0.23, 0.67, 2.37) to (0.23, 1.01, 2.35).
- **Dish** (radar space): five corners round the foot (0.01, 0, -0.09): (-1.22, 0.08, 1.16), (-1.15, -0.32, 2.23), (-0.05, -0.03, 2.64), (0.73, 0.62, 1.82); no thickness in the original.
  It turns about z through its foot: its sweep has a radius of 1.22 m and passes the antenna blade (1.72 m away from the foot), the drawing must not grow wider.
- Emblem plate at the head's rear (logo1_b) and the disc on top: left out; emblems are sprayed on at the very end.

## Finished parts that fit

- Skirts: `skirts-co256` from the Dozer 1 (4.07 x 2.49 x 1.14) scaled 1.17 / 1.15 / 1.18: the same shape, so it fits as it is.
- Belts: `belt_overhauled.py classic GEO_LOCATOR_2 0.1 0.3` + `tread-plates`.
- Eye box: 0.41 x 1.06 x 0.40, three eyes: **exactly the Reaper 3's size** (0.41 x 1.06), take that one unchanged; only the eyes from the original.
- Budget: skirts 1300 + belts about 650 + box 90 leaves about 5900; hull 1800, head 1800, dish 700 are plenty.

## Compared with the others

- Geo Locator 1 (finished, a six-legged walker) has another head and hull; no shape in common. Its tall antenna blade could stand in for the plain antenna.
- Carriers 4 and 5: nothing in common except the co256 skirts of the Carrier 5.
- The original's paint of head and hull (`sent1_b`) is also on the APC 2 and on two missile emplacements.

## Drawings (hull, head, antenna, dish; no eye box, tracks, skirts)

- **A = `A.png`** (= `a1.png`, one picture, untouched): close to the original.
- **B = `B.png`** (`b1`, `b2`, `b3`, then dish and foot evened out by hand in `fertig.py`): helmet head in two shells with a black ribbed ridge, black foot band on the head, yellow edges, stripe, panelled dish.
- Open in B: the front plate is about 0.6 m wide, the eye box 1.06 m and higher up, so the box meets the front edge of the upper shell: cut the shell back there or widen the plate before building.
  The head also stands about 0.1 to 0.2 m further out at the front and rear than the original. The centre seam at the hull's front shows only in the front view.
- In both the dish stands on its point, without the pin that was asked for, and in B its foot is partly hidden behind the ridge.
