# Grunt 2 with flame thrower: inventory

ID `AGGRESSOR_2_GRUNT_L_FLAME_THROWER2`, Studio type GRUNT, level 2. Overhauled model `classic/remake/models/red/AGGRESSOR_2_GRUNT_L_FLAME_THROWER2.json`;
no HD file exists yet in `classic/built/models/red/`.

## Rig (Overhauled), compared with the finished HD Grunt 2 (bolter, electric charge)

| node | parent | pivot (m) | tris (Overhauled) | size (m) | same as bolter/electric |
|---|---|---|---|---|---|
| agg2.cdf | - | 0 0 0 | 10 (shadow) | 3.01 x 4.19 | identical |
| hip | agg2.cdf | -0.278 -0.017 0.542 | 72 | 1.44 x 1.79 x 0.71 | yes (corners within 4-8 mm, Overhauled rounding) |
| body | hip | -0.112 -0.035 0.788 | 59 | 2.07 x 2.26 x 1.11 | yes (within 4-8 mm) |
| **l_gun** | body | -0.158 -1.279 0.540 | **202** | 3.40 x 2.26 x 1.77 | **new**: holds the whole flame thrower |
| fplat | body | 1.068 0.052 -0.021 | 14 | 0.41 cube | identical (eye box, 1 sprite, 2 antenna spinners) |
| r_trx / l_trx | hip | 0.1 ±1.36/1.40 -0.156 | 72 each | 2.33 x 1.00 x 0.67 | yes (within 4-8 mm) |
| r_trs / l_trs | hip | as trx | 12 each | 2.37 x 1.42 x 0.67 | identical |

All node transforms, `upperBody`, `idle`, `faceplate`, `eye` and `tracks` are identical to the bolter and electric charge
variants (hash compare). Only difference: the bolter hangs its gun in an extra child node `bltr.cdf`; the flame thrower
and electric charge put their weapon straight into `l_gun`. No `weapons` block in the flame thrower's rig. One glow sprite
(flar2_bt, the eye) at the model root, as in the others.

**Result: rig and hull are the same. Only the weapon is new.** Hull, hip, eye box, tracks and skirts come over from the
finished `AGGRESSOR_2_GRUNT_L_ELECTRIC_CHARGE.json` (it also has its weapon directly in `l_gun`, so it is the better donor).

## The flame thrower (all in `l_gun`, local metres, x forward, y left)

| piece | tris | extent | material |
|---|---|---|---|
| gun body, a six-sided rounded tube | 36 + 72 | x -0.76..1.33, ±0.2 thick | mach_b grey |
| nozzle: open four-sided funnel on its corner, slotted plates (textured holes) | 4 + 4 (two-sided) | x 0.66..2.12, mouth 0.78 square | fangrl_t |
| fuel tank, upright six-sided with pointed lid, plus the flat ribbon hose to the gun | 84 | x -1.24..-0.31, y 0..1.86, z -1.28..0.49 | mach_b brown/black |
| flame diamond plate on the tank's rear | 2 | 0.65 m | mach_b orange |

The tank stands behind the body on the machine's middle (it reaches across to y +0.6 in machine space) and the hose runs
over the body's top-left shoulder. Since everything is in `l_gun`, the tank moves with the gun if `l_gun` ever turns
(it does not aim on its own in the rig: no `weapons` block). The flame diamond is a hazard sign of the weapon, not a race
emblem; the sheets keep it as a plain raised diamond plate, the sign itself could come as paint at the end.

## Reuse and new

- Reuse: everything but `l_gun` from the finished HD Grunt 2 (hull and hip are the Overhauled shapes with HD
  textures `grunt-2-rumpf-*`, HD belts 1440 tris each, the old skirt boxes `grunt-2-bleche-*`; the skill says these
  boxes are to be replaced by `skirts-co256` some day, independent of this weapon). Eye box stays the existing one.
- New: the flame thrower (gun, funnel nozzle, ribbed pipe, fuel tank) as one piece for `l_gun`.
- Triangle budget: the HD Grunt 2 without weapon has 3107 triangles, so the flame thrower may take about 1500
  (house rule for a weapon: 1000-1500). The funnel's slots and the pipe's rings should be real geometry, which
  speaks for Meshy T2.5 on the sheet, or for a hand-built funnel (thin open part, skill rule) plus a generated tank.

## Pictures

- `original.png`: the whole Overhauled machine from 35,25 / 0,0 / 90,0 / 180,0 / 215,20 / 0,85.
- `waffe-original.png`: the flame thrower alone (Studio, everything else hidden) from 35,25 / 215,20 / 0,0 / 270,0 / 90,0 / 325,25.
- `vorlage.png`: the sheet template (35,25 / 215,20 / 0,0 / 270,0). The side is 270,0 (left side), where the gun lies in
  front of the tank; from 90,0 the tank hides the gun's rear.
- `vergleich-hd-bolter.png`: the finished HD Grunt 2 with bolter, 35,25 and 215,20, for the style.

## Drawings (Gemini, 6 pictures, about 0.84 $)

- `A.png` (= `a3.png`, chain vorlage -> a2 -> a3): close to the original. Gunmetal gun with two small yellow bars, black
  burnt funnel nozzle with its slots and a round burner tube inside, real ribbed steel pipe with flanges, near-black ribbed
  tank with bronze corner frames, warning stripes under the lid, plain orange-red diamond. No red armour (the original
  weapon has none).
- `B.png` (= `b3.png`, chain vorlage -> b -> b2 -> b3): freer. Red armour shells over a black finned core on the gun,
  nozzle with yellow rim and heat tint, ribbed pipe with flanges, red-ringed tank with corner struts and warning stripes.
- `a.png` failed (camera zoomed, tank cut off) and is kept only for the record; `b.png` and `b2.png` are steps.
