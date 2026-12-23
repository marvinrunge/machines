# Resource Carrier 5 (RESOURCE_CARRIER_5): inventory for building by hand

Metres, x forward, y towards the `r_*` nodes, z up. Exact corners from `classic/models/red` (unbevelled); the Overhauled model is the same shape with bevels.
Pictures: `original.png` (35/25, 0/0, 90/0 | 180/0, 215/20, 0/85), `huelle.png` (the hull alone, 35/25, 215/20 | 0/0, 90/0).

A truncated pyramid on two tracks, **no wheels**. The ore load is **not shown** in the game (loading only draws rings of light on the ground, sized by the
bounding box); the box is closed and nothing on it moves.

## Nodes

| node | parent | pivot | box min / max in its own space | tris | moves | HD |
|---|---|---|---|---|---|---|
| trr5.cdf | - | 0,0,0 | -6.98 -5.94 0.05 / 6.96 5.97 0.05 | 10 | no (shadow plane) | stays |
| hip | trr5 | 0.06, 0.02, 4.65 | -7.27 -5.73 -4.38 / 7.27 5.73 4.12 | 319 | no | **new** |
| l_trs | hip | -0.06, -3.93, -3.65 | -6.95 -2.52 -0.77 / 6.95 2.50 0.86 | 12 | no | co256 skirt, finished |
| r_trs | hip | -0.06, 3.82, -3.65 | same as l_trs | 12 | no | co256 skirt, finished |
| l_trx / r_trx | l_trs / r_trs | 0, 0, 0 | -7.33 -1.73 -1.00 / 7.34 1.84 1.12 | 168 each | belt runs (-4.1 repeats per m) | `belt_overhauled.py` + `tread-plates` |
| fplat | hip | 6.78, -0.02, 0.63 | -0.40 -0.85 -0.20 / 0.01 0.85 0.20 | 14 | no; 5 eye sprites, 2 antenna spinners | finished box, resized |

The belts hang on the skirts here (on the Geo Locator 2, for one, both hang on the hip).

## Hull (hip space), mirrored in y

**Big box**, a truncated pyramid with cut corners at the foot:

| level | corners |
|---|---|
| foot, z -2.41 | (7.27, +/-5.54), (6.87, +/-5.73), (-7.01, +/-5.73), (-7.27, +/-5.54) |
| roof, z 4.12 | (5.39, +/-3.81), (-5.44, +/-3.81) |

Front and rear have one extra middle vertex at (+/-6.43, 0, 0.81), 0.06 m out of the plane: can be taken as flat. Front and rear lean in 1.85 m over the
6.53 m of height, the sides 1.92 m (16 degrees each).

- **Eye box place**, front wall: x 6.38 to 6.79, y -0.87 to 0.83, z 0.43 to 0.83; the wall there is at x 6.35 to 6.45. Keep the wall plain around it (antennas rise to about z 1.7).
- **Warning stripe**, one band on each side: lower edge (-6.71, 5.62, -1.81) to (6.63, 5.62, -1.81), upper edge (-6.04, 5.29, -0.64) to (6.29, 5.29, -0.64);
  1.2 m high, 0.05 to 0.1 off the wall.
- **Painted frame**, the same picture on all four walls and the roof: a bolted dark red beam along the upper and the lower edge, about 0.45 m wide, and two upright
  beams about 0.6 m wide. On the front these stand at about y +/-3.4, on the sides at about x +/-4.3 (read off the picture, +/- 0.15).
  Between them one big plain panel with two small yellow triangles, about 1.0 wide and 0.5 high, near its upper corners.
- **Roof**: beams along the front and rear edge, two long beams at about y +/-2.3, two yellow triangles near the front.

**Lower block** between the tracks (y -2.0 to 1.96), profile in x/z: (-7.01, -2.39), (-6.50, -4.34), (6.27, -4.38), (6.74, -4.03), (6.96, -2.38).
Front and rear face: a grille of upright dark ribs (painted, about six). Two **front cheeks** (blades beside the front grille, 0.35 thick): y 1.60 to 1.95 and
-1.65 to -2.00, corners in x/z (6.27, -4.38), (6.96, -4.16), (7.20, -2.36), (6.90, -2.36), (6.71, -4.01). Underside flat.

## Tracks and skirts

- Skirt side profile (x, z) in the skirt's own space: (+/-6.95, 0.40), (+/-6.78, 0.86), (+/-5.48, -0.77); its middle bulges out to y -2.52 / 2.50 at (0, -0.09),
  the ends lie at -1.73 / 1.84.
- `skirts-co256` is finished on the Dozer 1 (4.07 x 2.49 x 1.14), Behemoth 5 (11.69 x 4.35 x 2.08, 642 tris) and Ballista 4. This one is 13.9 x 5.02 x 1.63, much
  flatter (length to height 8.5 against 5.6 on the Behemoth 5). Scaling the Behemoth's takes 1.19 / 1.15 / 0.78, so its fields look pulled 1.5 times in length:
  better write the fields anew with `sculpt_fields.py`.
- The box overhangs the belts: box foot 2.24 m above the ground, belt top at 2.12.

## Finished parts that fit

- Eye box: 0.41 x 1.70 x 0.40, Studio form D, only on this machine. The widest finished one is the Reaper 3's (0.41 x 1.06): widen 1.60 in y, or put its two ends
  round a longer middle so that the frame does not stretch. Five eyes from the original.
- Skirts, belt and `tread-plates` as above.
- Budget: skirts about 1300 + belts about 1600 (the Behemoth 5's numbers) + box 90 leaves about 5000 for the hull.

## In common with others

- Carrier 4: the general language only, no common shape.
- The four walls are one design: build one wall (frame, panel, two lamps) and fit it to all; only the sides carry the warning stripe, only the front the eye box.

## Drawing

`A.png` (guide for hand modelling; `freigabe.png` beside the original). From `a1.png` and `a2.png` (2 Gemini pictures); Gemini lost the slanted views in the first,
so its walls were laid onto the original's slanted views by hand, and the fields beside the beams and on the roof turned to gunmetal (`../geo2/flicken.py`, `../geo2/fertig.py`).
Take from it: black beams, red plates set back, the rear double door with two louvres (`a1.png` top right shows it straight), lamps, stripe. Do not take from it:
the ragged notches in the beams and slanted bolts (leftovers of the old paint; make them straight and round), the thin red rims at some outer edges, the red ribs of the lower grille in the
slanted views (they are black in the straight ones).
