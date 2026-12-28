# Behemoth 4 (CONSTRUCTOR_4_BEHEMOTH): inventory, 2026-12-21

Original (Overhauled) from 35,25 / 0,0 / 90,0 / 180,0 / 215,20 / 0,85: `original.png` (renders in `alt-*`).
A wheeled constructor: no tracks, four big tyres, a wedge hull with two upright guide rails in front, two arms riding on the rails.
Whole model 1861 triangles.

## Rig (world metres, red, from classic/remake/models/red/CONSTRUCTOR_4_BEHEMOTH.json)

| node | parent | tris | size (x y z) | pivot | moves |
|---|---|---|---|---|---|
| hip | root | 349 | 11.4 x 6.3 x 7.1 | -3.89 0.04 4.58 | the whole hull, rails and dome included (textures behg1, behs1, beht1, cob3b1) |
| l_w1, l_w2, r_w1, r_w2 | hip | 4 x 264 | 4.0 x 2.95 x 4.0 | x 0.52 / -5.73, y ±4.6, z 1.96 | wheels, radius 2 (`rig.wheels`), whl_bt texture |
| r_arm02 | hip | 144 | 3.9 x 1.6 x 1.3 | 1.90 1.64 3.13 | **slides up and down the right rail** (construct: origin z -1.45 .. +0.09) and turns |
| r_arm03 | r_arm02 | 64 | 3.05 x 1.13 x 1.22 | 4.98 3.24 3.07 | forearm, bends |
| r_clawT / r_clawB | r_arm03 | 4 each | 2.4 x 1.1 x 0.9 | 7.9 3.3 3.6 | two claw halves, open and close separately |
| l_arm02 | hip | 144 | 3.85 x 1.6 x 1.35 | 1.92 -1.55 5.71 | **slides on the left rail** (z -1.02 .. +1.13) |
| l_arm03, l_clawT, l_clawB | as right | 64, 4, 4 | | 5.32 -2.38 5.56 / 8.27 | |
| r_jet, l_jet | arm03 | 0 | | | spark points |
| fplat | hip | 14 | 0.41 x 0.72 x 0.71 | 1.62 0 3.41 | eye box, three eyes (3 sprites, 2 antenna spinners), sits in the front mouth between the rails |

Consequences for the build: the two rails must stay straight, even and free over their whole height (the arms slide on them).
The wheels stand right against the hull sides (hull half width 3.12, tyre inner face 3.14): nothing on the hull side may stand out
past the original faces, especially no raised rim round the rear wheel well (the rear tyre sits in it).

## Reuse

- **Arms and claws: the Builder 3's HD arms fit.** Trial `probe.py` → `probe.json`, renders `probe.png` (Hd look): Builder
  l/r_arm01 → Behemoth arm02, Builder arm02 → arm03, claws → claws, each fitted from end to end of the original segment, uniform
  scale 1.47 / 1.51 (upper / fore) and the claws with the forearm's. Boxes match (upper 3.58 x 2.11 x 1.46 against the original
  3.65 x 2.37 x 1.34). Slim, little black on top, claws as two halves: the owner's rules hold already. 364 triangles for both arms.
  Builder's right side → Behemoth r_, left → l_. No arm sheet drawn. Still to check when built: the claw tips end 0.3 m shorter
  than the original's (9.8 against 10.15 on the right), and the shoulder end of the upper arm must touch its rail.
- **Eye box:** same box size as the Builder 3's fplat (0.41 x 0.72); that HD box was put in the trial as it is. The Behemoth's has
  three eyes (Builder two), the eyes stay the original's sprites, so the box is reused, only its eyes differ.
- **Wheels:** no HD wheel exists. The Grunt 1 in classic/built still carries the same Overhauled 264-triangle whl_bt wheel; on the
  Behemoth it is 3.3 times bigger and very visible. Left as it is for now; a wheel sheet of its own would be the next thing if the
  owner wants new tyres (not drawn, to stay under the picture cap).
- **New: only the hull (hip)**, 213 tris of rails + 136 of skin today. Triangle budget: hull up to ~2500, arms 364, eye box 90,
  wheels 4 x 264 → about 4000 in all.

## Shared with the Behemoth 5 (CONSTRUCTOR_5_BEHEMOTH, other agent, renders/hd-parts/behemoth5)

- Same arm meshes (agnfa1_b), same claw meshes (in256), same node chain arm02 → arm03 → clawT/clawB → jet: Behemoth 5's are the
  Behemoth 4's scaled by 1.33 (measured on both arms). One HD arm set serves both. **The sides are swapped in the names**: the
  Behemoth 5's `l_arm02` stands at +y (where the 4 has `r_arm02`), its `r_arm02` at -y, and its jets cross over too (`r_jet`
  under `l_arm03`).
- Same eye box (fplat 0.41 x 0.72 x 0.71; the 5 has 4 sprites).
- Hip shares three textures (behg1 rails, behs1, cob3b1 dome) but is a different, larger hull (13.9 x 8.2 x 10.0, scale 1.22 /
  1.30 / 1.41, not uniform), with its own beh5t1. Its rails slide the arms as well.
- The 5 has tracks (co256 skirts, trax belt) instead of wheels: `skirts-co256` is the HD part for it.

## Drawings (red, hull only: arms, eye box, wheels emptied; `nackt.py` part of probe.py, sheet `bogen.png` = the four Studio cameras cropped 1.45x)

- `a.png` (= a-3): close to the original. a-1 from the sheet, then the side emblem, the strut-like pipes in the wheel wells and
  the mouth, and the white roof stripes were blocked in by hand (`flicken.py` → `a-block.png`) and finished (a-2), then the mouth
  grille (a-3). Prompts a.txt, a2.txt, a3.txt.
- `b.png`: freer: red plates over a black body, black spine, black lower third, cross guard on the dome, slanted vent with a yellow
  light strip, horizontal rear slats, roof warning band, mirrored halves. Made from a-2 (b2.txt), wheel well and front dome pasted
  back from a-3 / a-2 (`flicken-b.py`), cleaned (b3.txt), front dome of the slanted view from b-2 (`mischen.py`).
- b-1.png: first free try straight from the original, rejected (outline lost, drew wheels and new rail feet).
