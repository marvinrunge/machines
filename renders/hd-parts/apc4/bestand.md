# APC 4 (APC_4), inventory 2026-12-22

Overhauled model `classic/remake/models/red/APC_4.json`, no HD model in `classic/built`.
Pictures: `original.png` (35/25, 0/0, 90/0; 180/0, 215/20, 0/85).

## Rig nodes (Overhauled; box in the parent's space)

| node | parent | pivot (x, y, z) | box (x; y; z) | tris | what |
|---|---|---|---|---|---|
| trp4.cdf | - | 0, 0, 0 | flat | 2 | shadow plane |
| hip | trp4 | 0, 0, 23 | one empty triangle | 1 | flying height, carries the idle motion |
| body | hip | 0, 0, 0 | -7.7..9.3; -6.0..5.9; -2.5..3.2 | 412 | the whole hull with vent boxes and hazard plates |
| r_wing / l_wing | body | -3.41, 5.29, 2.20 / -3.41, -5.17, 2.15 | 3.0 x 2.5 x 2.6 | 212 each | drum engine |
| r_fan / l_fan | r_wing / l_wing | 1.43, -/+0.1, -0.04 | disc, radius 0.87 | 2 each | fan, turns |
| fplat | body | 1.89, 0, 2.59 | 0.41 x 1.38 x 0.40 | 14 | eye box |
| brake / thrust | body | 1.59, 0, -3.01 / -7.66, 0, -1.0 | empty | 0 | effect points, keep |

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
  form (A). Take a finished HD box (skill rule 2) brought to this size. It stands at the upper end of the bonnet's
  middle lane, x 1.49 to 1.90. A: on the plain black plate there. B: on the upper end of the plain black lane between the red blocks (lane about 1.8 m wide).
- **Drum engines and fans**: same textures (kfhol1_b, kturb1_b, kblad_bt) and the same fan disc (radius 0.87) as the Boss 1. Its finished HD engine
  (`ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING`: `r_wing` 1350, `r_fan` 632 triangles; lighter 194-triangle fans on the Boss 2) goes on with
  scale about 1 for the big ones. `boss2/vorlage.py` shows how. There the drum stands along z, here it lies along x (fan to the front): turn it 90 degrees.
  The Boss engine carries a ribbed socket for its arm; here the drum sits directly on the hull, so the socket is cut off or sunk into it.
- The engines sit on the rear half of the flanks and cover the rear part of the louvre field.

## New

- **Hull** (`body`), one piece, target 2000-2600 triangles. Symmetrical. The hazard plates are single-sided sheets in the original and need thickness;
  they can also be built once by hand and set on.
- B's black edge bars are to be built as solid bars lying on the edge, without the gap below that the drawing hints at.

## Files

`vorlage.png` is the template (bare hull, painted emblem taken out), made by `../apc-gemeinsam/nackt.py`, `bild.sh`, `bogen.py`, `plakette.py`.
`nackt.json` is the temporary model of the renders. Prompts: `a.txt`, `b.txt` and the correction passes beside them, from `../apc-gemeinsam/prompts.py`.
The four views of a sheet have the same scale and are each centred on the hull.

## Drawings

- `A.png` (from `a3.png`): the original's hull in detail; the painted flames became clear red plates with one yellow-orange strip each side of the lane.
- `B.png` (hand-composed, `../apc-gemeinsam/apc4-b.py`, from the first B and `a3.png`): stepped red block plates on the bonnet, a black smooth lane, black edge bars,
  a deep black front with one yellow bar, riveted black rear wall. Its own flanks differed from view to view, so **A's flanks and vent boxes stand in B**.
- By hand in both: the three tiny flank lamps; in B also the front bar (Gemini's V looked like a grin) and the slats in the lane.
- Still off in B: the edge bars look like handrails on small posts in the front view; the lane lies plain, without the original's columns of small blocks;
  the slats in the lane look plain in the slanted view.
- 5 Gemini pictures, 0.71 $ (`b2.png` lost the outline and is not used). The raw first `a.png` and `b.png` were overwritten by `A.png` and `B.png`
  (Windows ignores case), so `apc4-b.py` cannot be run again as it stands.
