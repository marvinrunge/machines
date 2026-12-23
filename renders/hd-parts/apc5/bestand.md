# APC 5 (APC_5), inventory 2026-12-22

Overhauled model `classic/remake/models/red/APC_5.json`, no HD model in `classic/built`.
Pictures: `original.png` (35/25, 0/0, 90/0; 180/0, 215/20, 0/85).

## Rig nodes (Overhauled; box in the parent's space)

| node | parent | pivot (x, y, z) | box (x; y; z) | tris | what |
|---|---|---|---|---|---|
| trp5.cdf | - | 0, 0, 0 | flat | 2 | shadow plane |
| hip | trp5 | -0.02, 0.03, 22.25 | one empty triangle | 1 | flying height, carries the idle motion |
| body | hip | 0.02, -0.03, 0 | -4.9..6.9; -4.1..4.1; -1.8..2.7 | 498 | the whole hull with hazard plates |
| l_turbine | body | -1.49, 3.54, 1.75 | 3.0 x 2.5 x 2.6 | 212 | big drum engine, at +y (named l_ although the other one at -y is l_wing) |
| l_turb | l_turbine | 1.43, -0.07, -0.04 | disc, radius 0.87 | 2 | its fan |
| l_wing | body | -1.49, -3.54, 1.75 | 3.0 x 2.5 x 2.6 | 212 | big drum engine, at -y |
| l_fan | l_wing | 1.43, 0.05, -0.04 | disc, radius 0.87 | 2 | its fan |
| r_wing | body | -2.03, 0.06, 2.59 | 1.7 x 1.4 x 1.3 | 76 | small drum engine in the middle of the top |
| r_fan | r_wing | 0.88, -0.07, -0.02 | disc, radius 0.57 | 2 | its fan |
| fplat | body | 0.98, 0, 1.52 | 0.41 x 1.38 x 0.40 | 14 | eye box |
| thrust / brake | body | -6.09, 0, -1.0 / 1.44, 0, -2.32 | empty | 0 | effect points, keep |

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
  form (A). Take a finished HD box (skill rule 2) brought to this size. It stands on the middle lane, x 0.58 to 0.99,
  directly behind the two columns of red blocks: keep that strip flat, the first row of blocks may have to give way.
- **Drum engines and fans**: same textures (kfhol1_b, kturb1_b, kblad_bt) and the same fan disc (radius 0.87) as the Boss 1. Its finished HD engine
  (`ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING`: `r_wing` 1350, `r_fan` 632 triangles; lighter 194-triangle fans on the Boss 2) goes on with
  scale about 1 for the big ones. `boss2/vorlage.py` shows how. There the drum stands along z, here it lies along x (fan to the front): turn it 90 degrees.
  The Boss engine carries a ribbed socket for its arm; here the drum sits directly on the hull, so the socket is cut off or sunk into it.
- The small middle engine: the same one at scale 0.65 (fan radius 0.57), on the flat rear part of the lane.
- The big engines sit on the rear half of the upper flanks: plain flat plates there.

## New

- **Hull** (`body`), one piece, target 2000-2600 triangles. Symmetrical. The hazard plates are single-sided sheets in the original and need thickness;
  one design with the APC 4's.

## Files

`vorlage.png` is the template (bare hull, painted emblem taken out), made by `../apc-gemeinsam/nackt.py`, `bild.sh`, `bogen.py`, `plakette.py`.
`nackt.json` is the temporary model of the renders. Prompts: `a.txt`, `b.txt` and the correction passes beside them, from `../apc-gemeinsam/prompts.py`.
The four views of a sheet have the same scale and are each centred on the hull.

## Drawings

- `A.png` (from `a2.png`): the original's wedge in detail, calm red plates, yellow-orange strips along the lane, square lamps.
- `B.png` (from `b2.png`, first pass `b1.png`): layered bolted plates on black, black edge bar all round, slanted lamps, rear wall of black ribs with yellow edges,
  three round nozzles under the rear.
- By hand: the hazard plates of A in the slanted views (taken from the original), in B the flat rear end of the lane and the unbroken yellow strips.
- Still off: A shows two lamps in the lane where the original has four small ones, and no lift nozzles on the slanted underside. B's nozzles stick out in the
  rear view but not in the side view (build them flush), and its middle blocks differ in number between the slanted and the front view.
- 4 Gemini pictures, 0.56 $. The raw first `a.png` was overwritten by `A.png` (Windows ignores case).
