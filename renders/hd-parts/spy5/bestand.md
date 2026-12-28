# Spy Locator 5: inventory (2026-12-22)

Model `classic/remake/models/red/SPY_LOCATOR_5.json` (Overhauled, 625 triangles). Hovers on two pods: no wheels, no tracks, no rotors. No HD file yet.
Studio type `SPY_LOCATOR`, picture number 5. Metres, x forward, +y the side of the r_ nodes, z up; pivots are relative to the parent.

| node | parent | pivot | size | tri | note |
|---|---|---|---|---|---|
| hip | los5 | 0, 0, 1.46 | 0.61 x 0.86 x 0.63 | 36 | pointed base wedge |
| head | hip | 0, 0, 0.39 | 0.68 x 3.03 x 1.93 | 289 | own rig node; cabin (66 tri, y -0.98..0.77), two cameras, 7 single triangles |
| fplat | head | 0.37, 0, 0.05 | 0.41 x 0.72 x 0.71 | 14 | eye box, three eyes, covers most of the cabin's front |
| r_hv / l_hv | hip | 0, 0, -0.14 | 1.19 x 1.20 x 1.34 | 141 | own rig nodes; hover pod, taller and narrower than the Spy 3's |

Blades (build by hand, not in the sheet): three upright, z 0.30..1.42, 0.28..1.71, 0.25..1.69; side ones y -1.41..-0.68,
-1.60..-0.64 and 0.62..1.43. The small triangle at y -0.72..-0.61 is the foot of the camera on the l_ side.

## Reused, not drawn
- Pods: as for the Spy 3, the HD pods of the Commander 4 with flaps, scaled to the box 0.95 x 0.81 x 0.95.
- Eye box: an existing HD one, square form with three eyes (same size as the Geo Locator 3's).
- Camera: the Spy 3's at 0.95, twice; centres in the head -0.04, 0.66, 0.24 and -0.01, -0.70, 0.44, each with its own turn (not worked out).

## New
Base with cabin (A or B; cut between the two, because the head is its own node), blades. Rough guess in triangles: cabin and base 2200,
cameras 2 x 600, pods with flaps 2520, eye box 90, blades about 200: about 6200.

## Notes for building
- The plain red block marks the seat of the eye box. It is lower than the box (z -0.23..0.20 of the fplat), because the box
  stands above and below the cabin's front. Its front is about 0.05 m behind the box's front.

## Pictures (5 Gemini)
a-1, a-3 (A, base corrected), b-1, b-2 (B, black frame), k-1 (`kamera.png`, also for the Spy 3). Final files from `geo3/fertig.py`;
in A the block was pasted in from b-1.
