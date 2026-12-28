# Geo Locator 3: inventory (2026-12-22)

Model `classic/remake/models/red/GEO_LOCATOR_3.json` (Overhauled, 496 triangles), flyer, hip at 20 m. No wheels, no tracks. No HD file yet.
Studio type `GEO_LOCATOR`, picture number 3. Metres, x forward, +y the side of the r_ nodes, z up; pivots are relative to the parent.

| node | parent | pivot | size | tri | note |
|---|---|---|---|---|---|
| hip | log3 | 0, 0, 20 | - | 1 | one stray triangle, leave out |
| body | hip | 0, 0, 0 | 2.02 x 2.77 x 9.38 | 129 | shell 1.83 x 2.19 x 3.70 (z -0.87..2.83), spindle on the back (x -1.00..-0.59, z 0.56..2.62), 4 thin fins |
| rear_flap | body | -1.17, 0.03, 1.87 | 1.29 x 0 x 1.01 | 2 | own rig node, striped plate on the spindle |
| r_wing / l_wing | body | -0.09, 2.03 / -2.10, 0.71 | 1.74 x 3.55 x 0.74 | 166 | own rig node, engine ring (radius about 0.87) with its arm |
| r_flap / l_flap | wing | 0.09, -0.03 / 0.10, -0.31 | 0.24 x 1.02 x 0.75 | 2 | own rig node, striped plate under the ring |
| r_fan / l_fan | wing | 0.01, 0.04 / 0.02, 0.02 | radius 0.63, height 0.29 | 4 | rotor, 4 blades, axis z |
| fplat | body | 1.20, 0, 0.10, pitched about 10 degrees | 0.41 x 0.72 x 0.71 | 14 | eye box, three eyes |
| brake, thrust | body | -0.21, 0, -2.00 / -2.92, 0, 0.12 | - | 0 | effect points |

Fins (one to three triangles each, build by hand as thin blades, not in the sheet): top z 2.64..4.32; two at the lower
sides y -1.42..-0.54 and 0.46..1.35, z about -1.95..0; long tail spike z -5.07..-0.39.

## Reused, not drawn
- Rotor: the Boss 2's small fan (`r_fan`, radius 0.65, 194 tri) at 0.97 matches the radius. The Boss drums themselves have another shape.
- Flaps (rear, left, right): the HD pod flap of the Commander 4 / Knight 4 (`flap_r_hv`, 44 tri) scaled.
- Eye box: an existing HD one, square form with three eyes. The Geo Locator 1 has nothing to share (legs, other cabin; its eye box is still the old one).

## New
Body shell with spindle (A or B), one engine ring with arm (`triebwerk.png`, mirrored for the left), four fin blades.
Rough guess in triangles: body 2400, engines 2 x 900, rotors 388, flaps 132, eye box 90, fins about 150: about 5000.

## Notes for building
- The plain red block on the front marks the seat of the eye box: placed from the fplat's transform, same width and height,
  its front 0.23 m behind the box's front. Build it only as deep as needed.
- The arm points run into the body; the socket collars asked for were not drawn, add plain ones by hand.

## Pictures (5 Gemini)
a-1, a-3 (A, front plates corrected), b-1 (B), t-1, t-2 (engine). `fertig.py` and `flicken.py` make the final files:
in A's side view a stray drum was removed and the spindle put back from the earlier pass.
