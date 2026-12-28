# Spy Locator 3: inventory (2026-12-22)

Model `classic/remake/models/red/SPY_LOCATOR_3.json` (Overhauled, 638 triangles). Hovers on two pods: no wheels, no tracks, no rotors. No HD file yet.
Studio type `SPY_LOCATOR`, picture number 3. Metres, x forward, +y the side of the r_ nodes, z up; pivots are relative to the parent.

| node | parent | pivot | size | tri | note |
|---|---|---|---|---|---|
| hip | los3 | 0, 0, 1.38 | 0.61 x 1.09 x 0.62 | 142 | pointed base wedge with steel ring |
| head | hip | -0.03, 0.01, 0.21 | 0.82 x 3.30 x 2.51 | 196 | own rig node; cabin (81 tri, y -1.22..0.95), camera with foot (111), 4 blades of one triangle |
| fplat | head | 0.49, -0.01, 0.26 | 0.41 x 0.72 x 0.40 | 14 | eye box, two eyes |
| r_hv / l_hv | hip | -0.02, 0, -0.06 | 1.47 x 1.48 x 1.34 | 141 | own rig nodes; hover pod: box, striped flaps all round, rear flap, grille, emblem |

Blades (build by hand, not in the sheet): tall z 0.64..2.48 at y -0.78..-0.39; small z 0.67..1.35 at y 0.07..0.27;
side ones y -1.55..-0.87 and 0.86..1.74.

## Compared
- The Spy 5 has the same kit in other shapes: cabin and base differ, so each has its own sheet. Pods: also 141 triangles,
  box 1.17 x 0.99 x 0.84 here, 0.95 x 0.81 x 0.95 there.
- The camera is one shape: 52 points each, distances from the centre equal within 7 mm, 0.95 as big on the Spy 5, which has two. Drawn once.

## Reused, not drawn
- Pods: the HD pods of the Commander 4 (`r_hv`, `l_hv`, 910 tri, 1.81 x 1.94 x 2.12) with their 8 flaps each (44 tri), scaled per
  axis to the box above. This box is lower and wider, so look at the stretching; the Knight 4's pods are the alternative.
  The original's rear flap at each pod is one more such flap.
- Eye box: an existing HD one, wide form with two eyes.
- Not carried over: the emblems (sprayed on at the end).

## New
Base with cabin (A or B; cut at the ring, about z 0.19 of the hip, because the head is its own node), camera (`kamera.png`), blades.
Rough guess in triangles: cabin and base 2200, camera 600, pods with flaps 2520, eye box 90, blades about 150: about 5600.

## Notes for building
- The plain red block marks the seat of the eye box: placed from the fplat's transform, same width and height, its front 0.10 m behind the box's front.
- Camera size 0.56 x 0.29 x 0.23 without its foot, centre in the head -0.06, 0.89, 0.55. It stands turned; its axes (forward, side, up)
  are the rows in `kamera-achse.json`, estimated from its faces. The drawn foot is a straight post; cut it to the original's length.

## Pictures (5 Gemini)
a-1 (A), a-2 (rejected: soft), b-1, b-2 (B), k-1 (camera, rejected: became round). Final files from `geo3/fertig.py` and `geo3/flicken.py`:
A is a-1 with the block of b-1 pasted in; B is b-2, which came out like a comic drawing, with the shading of b-1 mixed back in.
