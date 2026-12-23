# Resource Carrier 2: inventory (2026-12-22)

Model `classic/remake/models/red/RESOURCE_CARRIER_2.json` (Overhauled, 649 triangles). No HD file yet. Picture: `original.png`.
Metres, x forward, **y to the machine's right (r_ = +y)**, z up; boxes in the node's own space, profile points without the bevel (about 0.13).

## Nodes

| node | parent | pivot in parent | box min / max | tris | moves |
|---|---|---|---|---|---|
| trr2.cdf | - | 0,0,0 | shadow, z 0.05 | 10 | no |
| hip | root | 0.01, 0, 2.20 | -3.31 -3.00 -2.00 / 3.31 2.99 1.98 | 265 | with the ground |
| fplat | hip | 3.394, 0, 0.514 | -0.40 -0.53 -0.20 / 0.01 0.53 0.20 | 14 | eyes, 2 antennas (spinners) |
| r_trx / l_trx | hip | -0.01, +2.54 / -2.54, -1.49 | -3.44 -0.93 -0.71 / 3.44 0.93 0.71 | 168 each | belt runs |
| r_trs / l_trs | hip | -0.01, +2.54 / -2.54, -1.53 | -3.26 -1.21 -0.57 / 3.26 1.21 0.57 | 12 each | no (skirt) |

No wheels.

## Hull (hip space; world z = value + 2.20)

1. **Upper body: a truncated pyramid, NOT symmetric in x** (steep front, flatter rear):
   - upright rim z -0.69..-0.28: x +-3.31, y +-2.98 (its lower edge chamfered: at z -0.69 x +-3.08, y +-2.79)
   - from z -0.28 the four faces slope to the roof edge z 1.98: x -1.87 (rear)..2.59 (front), y +-1.70
   - side view profile (x,z): (-3.31,-0.69) (-3.31,-0.28) (-1.87,1.98) (2.59,1.98) (3.31,-0.28) (3.31,-0.69)
   - front view profile (y,z): (-2.98,-0.69) (-2.98,-0.28) (-1.70,1.98) (1.70,1.98) (2.98,-0.28) (2.98,-0.69)
2. **Keel box**, a trapezoid in the side view, y -1.50..1.50: (x,z) (-3.04,-0.65) (-2.60,-2.00) (2.67,-2.00) (3.11,-0.65).
3. Warning stripes: one quad per long side, lying on the slope: (x,z) (-3.17,-0.25) (-2.85,0.22) (3.04,0.22) (3.21,-0.25);
   |y| 2.99 at the bottom, 2.73 at the top.

Clearance: belt tops at z -0.78, rim underside -0.69, 9 cm. Belt inner faces at |y| 1.61, keel at 1.50, 11 cm.
The skirt's inner plate bulges to |y| 1.33 in its middle, inside the keel (hidden).

## Painted fields that can become geometry (+-0.05)

- Each sloping face: **three big plates divided by two dark riveted straps.** Long sides: straps at x -1.20..-0.75 and 1.20..1.60;
  front and rear: |y| 0.95..1.25; roof: lengthwise at |y| 0.55..0.75. A dark riveted frame round the roof edge (0.15 wide) and
  the whole rim z -0.69..-0.28 as one dark bolted band.
- One small yellow triangle (0.55 wide, 0.2 high) high in each outer plate: long sides x -1.5 and 1.85, front and rear |y| 1.55, all
  at z about 1.5; two more on the roof at x 1.65, |y| 0.95. Good places for small lamps.
- Keel, front and rear: a black grille |y| < 1.35, z -1.95..-0.95, six upright fields.

## Eye box

Box 0.41 x 1.06 x 0.40, **three** eyes at y 0.32 / 0 / -0.32. In hip space x 2.99..3.40, z 0.31..0.71. The sloping front is there at x 3.13
(bottom) to 3.01 (top): it sinks in 2 to 14 cm. **Keep |y| <= 0.60, z 0.20..0.85 of the front flat and plain**; it lies wholly in the
middle plate (1.9 wide). The two-eyed HD box of the Ballista 3 has the same length and height: move its side walls out by 0.17 each
(better than scaling) and keep this machine's three eye sprites.

## Ore load

Not shown on the machine (see `../carrier1/bestand.md`). The body is closed.

## Shared

- Finished in HD: skirt `skirts-co256` and belt `tread-plates`, here on other proportions (skirt 6.52 x 1.14). Example: the Dozer in
  `classic/built/models/red/CONSTRUCTOR_1_DOZER.json` (l_trs/r_trs 660, l_trx/r_trx 312 triangles each). To make them for this id:
  `belt_overhauled.py`, `paint_skirts.py`, `sculpt_fields.py`.
- New: the hull only, one node without moving parts. Built like the Carrier 1, plus the upright rim and the uneven roof.

## Drawing (`A.png`, 2 Gemini pictures, 0.28 $)

Outline kept. Thick bevelled red slabs, black bolted straps, black lower corner plates, triangle lamps, grille with six bays in the keel.
Follow the numbers above for: the eye box place (middle plate of the front, plain in the picture). The rim band has a wavy seam and one uneven bolt
spacing: make it straight. Red faces still carry faint blotches of the old texture: paint them evenly. The slats inside the grille bays were added by Gemini.