# Behemoth 5 (CONSTRUCTOR_5_BEHEMOTH): inventory

Measured on `classic/remake/models/red/CONSTRUCTOR_5_BEHEMOTH.json` (Overhauled), sizes in metres, length x width x height.

| Node | Hangs on | Size | Triangles | Moves (clip "construct", 2 s) | HD |
|---|---|---|---|---|---|
| hip: hull (4 textures: beh5t1, behs1, cob3b1) | root | 12.8 x 8.2 x 9.7 | 168 | no | **new** |
| hip: 2 guide rails (behg1) | in the same node | 8.1 x 1.2 x 10.0 each, only the front end stands out | 210 | no | **new, built by hand** |
| l_arm02 / r_arm02 (upper arm) | hip | 5.0 x 2.1 x 1.8 | 144 each | **slides up and down the rail**: left 2.8 m, right 4.3 m; turns 10 / 25 deg | Builder 3 `l_arm01`, scaled |
| l_arm03 / r_arm03 (forearm) | arm02 | 4.0 x 1.5 x 1.7 | 64 each | turns 21 / 60 deg | Builder 3 `l_arm02`, scaled |
| l_clawT, l_clawB, r_clawT, r_clawB | arm03 | 3.2 x 1.4 x 1.0 | 4 each | each half turns on its own, 18 to 39 deg | Builder 3 claws, scaled |
| fplat (eye box, 4 eyes) | hip, front bottom, on the round hatch | 0.41 x 0.72 x 0.70 | 14 | no | finished HD box, brought to this size |
| l_trs, r_trs (skirts, co256) | hip | 11.7 x 4.4 x 2.1 | 12 each | no | `skirts-co256` |
| l_trx, r_trx (belts) | hip | 12.4 x 3.4 x 2.5 | 168 each | belt runs | `belt_overhauled.py` + `tread-plates` |
| l_jet, r_jet | arm03 | empty (anchor for the work beam) | 0 | | stays |

There is no `arm01` and no `head`: hull and rails are one fixed node, nothing on the hull moves.

## Arms: the finished ones fit, no arm drawing needed
Tested in the Studio: `arme-probe.png` (model `arme-probe.json`, made by `arme-probe.py`). The Builder 3's left arm sits on both
Behemoth arms at 2.3 times its size (upper arm 2.4 along its length, forearm 2.1 to 2.2), joints on the Behemoth's own pivots.
Still to do when building:
- The upper arm starts behind the rail and must keep enclosing it all along the slide, also at the ends of the clip. Only the standing pose was looked at.
- The Builder's claws are thin blades: 0.3 m wide against 1.4 m in the original. Widen them about 2 to 3 times.
- At 2.3 times the size the arm has few triangles (88 + 58 + 2 x 18 per arm) and a stretched texture. There is room for more: 8000 in all.

## Skirts
The co256 skirt is much longer here than on the Dozer 1: scale 2.9 along, 1.8 across and high, so its fields are stretched
about 1.6 times in length. Rebuild it with `sculpt_fields.py` at the right proportions rather than scale the Dozer's mesh.

## Rails
Thin, open and in front of the front wall: Meshy would weld them to the hull. Build them by hand from the Overhauled shape, and
take them out of the chosen drawing before it goes to Meshy.

## In common with the Behemoth 4 (CONSTRUCTOR_4_BEHEMOTH)
- **Eye box**: identical shape and size (only three eyes instead of four).
- **Arms**: the same design (textures agnfa1, in256, same triangle counts), about 1/1.33 of the size; left and right are swapped
  in name (the 4's `r_` arm is on the side of the 5's `l_` arm) and in rest pose. One HD arm serves both, at 2.3 times the Builder's size here and about 1.7 there.
- **Rails**: the same design (behg1), about 1/1.4 of the height. The 4's arms slide too: 1.5 and 2.2 m.
- **Hull**: same design and side/front textures (behs1, cob3b1), 1/1.22 long, 1/1.30 wide, 1/1.41 high; its own roof texture
  (beht1 instead of beh5t1). A close match in outline but not the same proportions. Whether one hull model can serve both is the owner's choice.
- **Different**: the 4 runs on four wheels, the 5 on tracks.

## Drawings (hull with rails, no eye box, tracks, skirts or arms)
Template `bogen.png` (from `nackt.py` + `bogen.py`, Hd Studio at 35/25, 215/20, 0/0, 90/0).
- **A = `a3.png`** (close): from `a.png`, openings redrawn as flat ribs and a spoked hub (the leaning cylinders of `a.png` looked like hydraulics).
  Still wrong: far too red, hardly any black; the yellow side plate with its black "Z" marks reads like an emblem.
  `a2.png` is a variant with a black lower band, but the band is a bolted-on outer plate that widens the outline in the front view.
- **B = `b3.png`** (freer): stepped red slabs on a black core, black lower third, ribbed black spine with yellow edges, turbine wheels in the
  side openings, louvres at the rear. Views agree since b3 (b.png showed slots in the slanted views instead of the round opening;
  fixed by pasting b's rear view back into b2 = `b2-mix.png`). The yellow side lamps were lost; the hatch is a half dome that bulges more than the eye box allows.
- Rejected: `b2-flach.png` (became a flat cartoon after a multi-change prompt), `b2.png` (put the wheel on the rear wall).
- For Meshy the rails must come out of the chosen sheet first (one more Gemini pass), and the front hatch must be flattened where the eye box sits (x 5.6 to 6.0, z -3.5 to -2.8 in hip space).
Gemini: 8 pictures, 1.12 $ (one a3 was paid twice: a timed-out call still finished).
