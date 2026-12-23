# Resource Carrier 1: inventory (2026-12-22)

Model `classic/remake/models/red/RESOURCE_CARRIER_1.json` (Overhauled, 1826 triangles, 1584 of them wheels). No HD file yet.
Picture: `original.png` (35/25, 0/0, 90/0; 180/0, 215/20, 0/85). Studio type `RESOURCE_CARRIER`; one run renders all five carriers.

Metres, x forward, **y to the machine's right (left-handed rig; r_ nodes have +y)**, z up. All boxes are in the node's own space.
Profile points are the corners WITHOUT the Overhauled bevel (about 0.08 m).

## Nodes

| node | parent | pivot in parent | box min / max | tris | moves |
|---|---|---|---|---|---|
| trr1.cdf | - | 0,0,0 | shadow quad, z 0.05 | 2 | no |
| hip | root | 0, 0, 1.80 | -1.97 -1.51 -1.11 / 1.97 1.51 0.59 | 226 | with the ground |
| fplat | hip | 2.13, 0, -0.354 | -0.40 -0.36 -0.20 / 0.01 0.36 0.20 | 14 | eyes, 2 antennas (spinners) |
| r_w1, l_w1 | hip | 1.15, +1.44 / -1.44, -1.20 | -0.60 -0.45 -0.61 / 0.61 0.45 0.60 | 264 each | rolls round y |
| r_w2, l_w2 | hip | 0.00, +1.44 / -1.44, -1.20 | same | 264 each | rolls |
| r_w3, l_w3 | hip | -1.15, +1.44 / -1.44, -1.20 | same | 264 each | rolls |

Wheels: 6, all the same: **radius 0.605, width 0.90**. Centres 1.15 apart, so neighbours overlap by 6 cm in the original.
Same size as the Ballista 3's wheels (radius 0.60, width 0.92): the shared HD wheel fits at scale 1.

## Hull (hip space; world z = value + 1.80)

1. **Upper body: a frustum**, symmetric in x and y, straight sloping faces, no step.
   - lower edge z -0.55: x +-1.97, y +-1.51
   - upper edge z +0.55: x +-1.53, y +-0.99 (flat roof)
   - side view profile (x,z): (-1.97,-0.55) (-1.53,0.55) (1.53,0.55) (1.97,-0.55)
   - front view profile (y,z): (-1.51,-0.55) (-0.99,0.55) (0.99,0.55) (1.51,-0.55)
2. **Keel box**: x -1.70..1.70, y -0.95..0.95, z -1.11..-0.55, all faces upright. The wheels' inner faces stand at |y| 0.99,
   4 cm from it. Nothing holds the wheels in the original; the axles lie at z -1.20, that is 9 cm below the keel's underside, so
   HD needs three axle blocks on the keel at x 1.15 / 0 / -1.15, down to about z -1.30.
3. Emblem quads (one on the roof, two on the front): left out, sprayed on at the very end. Keep their places plain:
   roof x -1.27..0.08, |y| < 0.7; front |y| 0.59..1.06, z -0.37..0.06.

Clearance: wheel tops at z -0.595, hull underside -0.55, only 4 cm: nothing may hang below z -0.56 where |y| > 0.96.

## Painted fields that can become geometry (read off the picture, +-0.04)

- Sides, both alike: rear corner field x -1.75..-1.10, z -0.18..0.33, 5 yellow horizontal ribs on black, running round to the rear;
  middle field x -0.93..1.65, z -0.13..0.33, black with yellow ribs at its rear end, a raised red plate, and a vent of 4 slits
  x 0.37..1.06, z -0.13..0.12; warning stripe x -1.75..1.35, z -0.38..-0.20; front corner field x 1.45..1.85, z -0.45..0,
  yellow ribs running round to the front.
- Front: black band z 0.07..0.27, below it 4 to 5 yellow ribs z -0.41..0.07 over the whole width.
- Rear: 4 yellow ribs z -0.17..0.26 over the whole width, red plate below.
- Roof: red, one black cross seam at x 0.15, one black band near the front edge x 1.1..1.3.
- Lowest edge z -0.55..-0.48: thin steel strip all round.

## Eye box

Box 0.41 x 0.72 x 0.40, two eyes at y +-0.16. In hip space x 1.73..2.14, z -0.55..-0.15. The front face is there at x 1.97 (bottom)
to 1.81 (top): the box sinks in 8 to 24 cm. **Keep |y| <= 0.40, z -0.55..-0.10 of the front flat and plain** (no ribs there).
The Ballista 3's HD eye box (`classic/built/models/red/AGGRESSOR_3_BALLISTA_T_VORTEX.json`, node fplat) has exactly this size: copy it unchanged.

## Ore load

Not shown on the machine: no code changes a mesh with the ore. The amount stands in the panel only; loading plays rings of light
and a sound (`game/scripts/Game.cs` about line 1678). No cargo node, no place to keep free; the body is closed.

## Shared

- Same body kind as the Carrier 2 (truncated pyramid on a keel box) with other proportions: one script with parameters can build both.
- Reused: eye box with antennas, the shared wheel (6 times). New: the hull only, one node without moving parts.
- Tools here: `inv.py` (nodes), `shells.py` (shells with corner points), `profile.py` (flat faces with corners), `shot.sh` (renders).

## Drawing (`A.png`, 2 Gemini pictures, 0.28 $)

Outline kept. Fields: vent with 4 slats near the front, raised red plate with a cut corner behind it, yellow ribs at the front and rear corners, stripe, black keel.
Follow the numbers above, not the picture, for these points:
- The axle sockets are drawn too close together and too high: they belong at x 1.15 / 0 / -1.15, z -1.20.
- The front plate for the eye box is drawn with its top edge at z about 0.1; |y| 0.40 is right. The bolts in its corners can go.
- The side view's front end shows a notched black corner at the roof that the slanted views show differently: take the slanted views.
- The stripe's slant differs between the views; more than half of the hull is red (little black above the keel).