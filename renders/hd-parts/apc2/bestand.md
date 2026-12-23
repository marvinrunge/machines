# APC 2 (APC_2), inventory 2026-12-22

Overhauled model `classic/remake/models/red/APC_2.json`, no HD model in `classic/built`.
Pictures: `original.png` (35/25, 0/0, 90/0; 180/0, 215/20, 0/85).

## Rig nodes (Overhauled; box in the parent's space)

| node | parent | pivot (x, y, z) | box (x; y; z) | tris | what |
|---|---|---|---|---|---|
| trp2.cdf | - | 0, 0, 0 | flat | 10 | shadow plane |
| hip | trp2 | 0.05, 0.02, 2.88 | -7.8..7.8; -5.4..5.4; 0.2..5.6 | 401 | the whole hull: hood, two skirt walls, middle box |
| r_trx / l_trx | hip | -0.05, +/-3.55, -1.88 | 15.5 x 2.85 x 2.1 | 168 each | track belts (texture trax, -0.61 repeats/m, left 3, right 2) |
| fplat | hip | 3.64, -0.02, 1.44 | 0.41 x 1.38 x 0.40 | 14 | eye box |

## The three APCs compared

| | APC 2 | APC 4 | APC 5 |
|---|---|---|---|
| running gear | two track belts | hover, 2 drum engines | hover, 3 drum engines |
| hull (l x w x h, m) | 15.6 x 10.8 x 5.4 | 17.0 x 11.9 x 5.7 | 11.8 x 8.3 x 4.6 |
| hull triangles | 401 | 412 | 498 |
| top texture | as2hd1_b, sent1_b | zapc1_b, mltoz1_b | zapc1_b, mltoz1_b |
| eye box | form A | form A | form A |

- **Hulls cannot be shared**: three different outlines. APC 4 and 5 share their top paint (zapc1_b: middle lane with two columns of
  blocks, two round intakes, ribs beside the nose, yellow edges along the lane), so both are drawn with the same parts.
- **Shared, needed once**: the eye box (one size for all three), the drum engine with its fan (APC 4 and 5), the hazard plates
  (mach_b, APC 4 and 5: one design, the sizes differ).
- **Wheels: none of the three has any.** No wheel node, no wheel texture. The shared HD wheel is not needed here.
- **Doors, hatches: the rig moves none.** No such node in any of the three; panels in the drawings are part of the hull.

## Reused, not drawn

- **Eye box** (`fplat`): 0.41 x 1.38 x 0.40 m, 14 triangles, 4 flare sprites and 2 spinners. Studio `faceplates.json` lists APC 2, 4 and 5 under one
  form (A). Take a finished HD box (skill rule 2) brought to this size. It stands on the bonnet at the rear edge of the big louvre panel, x 3.24 to 3.65;
  the red face behind the panel is drawn flat and plain, the box covers a little of the panel's rear frame.
- **Tracks**: `belt_overhauled.py classic APC_2 0.1 0.3` + `tread-plates`. There are **no skirt nodes** (l_trs/r_trs): the outer walls with the row of lamps
  belong to the hull and are drawn with it. The belts run in the two tunnels, only their front, rear and lower side show.

## New

- **Hull** (`hip`), one piece, target 2000-2600 triangles. Symmetrical, so one half can be mirrored.

## Files

`vorlage.png` is the template (bare hull, painted emblem taken out), made by `../apc-gemeinsam/nackt.py`, `bild.sh`, `bogen.py`, `plakette.py`.
`nackt.json` is the temporary model of the renders. Prompts: `a.txt`, `b.txt` and the correction passes beside them, from `../apc-gemeinsam/prompts.py`.
The four views of a sheet have the same scale and are each centred on the hull.

## Drawings

- `A.png` (from `a2.png`): the original's hull in detail: horseshoe field, louvre panel, eight lamps a side. Two rear grilles stand symmetrically
  (in the original one is in the middle, the emblem sat on the other side). By hand: middle box made symmetrical (front view).
- `B.png` (from `b2.png`, first pass `b1.png`): black bars along the roof edges, a second bonnet plate with a yellow-orange edge, slanted lamps, warning stripes.
  By hand: a bumper that only one view had was taken out, the rear wall came back from `b1.png`, the middle box is closed at the rear.
- Still off: B's rear grilles stand left and in the middle, not symmetrical; its warning stripes are faint in the slanted views.
- 4 Gemini pictures, 0.57 $. The raw first `a.png` was overwritten by `A.png` (Windows ignores case).
