"""Writes bestand.md of the three APCs (numbers from classic/remake/models/red, measured with teile.py)."""
W = "C:/Projekte/machines/renders/hd-parts/"
COMMON = """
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
  form (A). Take a finished HD box (skill rule 2) brought to this size. %s
"""
ENGINE = """- **Drum engines and fans**: same textures (kfhol1_b, kturb1_b, kblad_bt) and the same fan disc (radius 0.87) as the Boss 1. Its finished HD engine
  (`ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING`: `r_wing` 1350, `r_fan` 632 triangles; lighter 194-triangle fans on the Boss 2) goes on with
  scale about 1 for the big ones. `boss2/vorlage.py` shows how. There the drum stands along z, here it lies along x (fan to the front): turn it 90 degrees.
  The Boss engine carries a ribbed socket for its arm; here the drum sits directly on the hull, so the socket is cut off or sunk into it.
"""
FILES = """
## Files

`vorlage.png` is the template (bare hull, painted emblem taken out), made by `../apc-gemeinsam/nackt.py`, `bild.sh`, `bogen.py`, `plakette.py`.
`nackt.json` is the temporary model of the renders. Prompts: `a.txt`, `b.txt` and the correction passes beside them, from `../apc-gemeinsam/prompts.py`.
The four views of a sheet have the same scale and are each centred on the hull.
"""
D = {
2: ("""# APC 2 (APC_2), inventory 2026-12-22

Overhauled model `classic/remake/models/red/APC_2.json`, no HD model in `classic/built`.
Pictures: `original.png` (35/25, 0/0, 90/0; 180/0, 215/20, 0/85).

## Rig nodes (Overhauled; box in the parent's space)

| node | parent | pivot (x, y, z) | box (x; y; z) | tris | what |
|---|---|---|---|---|---|
| trp2.cdf | - | 0, 0, 0 | flat | 10 | shadow plane |
| hip | trp2 | 0.05, 0.02, 2.88 | -7.8..7.8; -5.4..5.4; 0.2..5.6 | 401 | the whole hull: hood, two skirt walls, middle box |
| r_trx / l_trx | hip | -0.05, +/-3.55, -1.88 | 15.5 x 2.85 x 2.1 | 168 each | track belts (texture trax, -0.61 repeats/m, left 3, right 2) |
| fplat | hip | 3.64, -0.02, 1.44 | 0.41 x 1.38 x 0.40 | 14 | eye box |
""", "It stands on the bonnet at the rear edge of the big louvre panel, x 3.24 to 3.65;\n  the red face behind the panel is drawn flat and plain, the box covers a little of the panel's rear frame.",
"""- **Tracks**: `belt_overhauled.py classic APC_2 0.1 0.3` + `tread-plates`. There are **no skirt nodes** (l_trs/r_trs): the outer walls with the row of lamps
  belong to the hull and are drawn with it. The belts run in the two tunnels, only their front, rear and lower side show.

## New

- **Hull** (`hip`), one piece, target 2000-2600 triangles. Symmetrical, so one half can be mirrored.
"""),
4: ("""# APC 4 (APC_4), inventory 2026-12-22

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
""", "It stands at the upper end of the bonnet's\n  middle lane, x 1.49 to 1.90. A: on the plain black plate there. B: on the upper end of the plain black lane between the red blocks (lane about 1.8 m wide).",
ENGINE + """- The engines sit on the rear half of the flanks and cover the rear part of the louvre field.

## New

- **Hull** (`body`), one piece, target 2000-2600 triangles. Symmetrical. The hazard plates are single-sided sheets in the original and need thickness;
  they can also be built once by hand and set on.
- B's black edge bars are to be built as solid bars lying on the edge, without the gap below that the drawing hints at.
"""),
5: ("""# APC 5 (APC_5), inventory 2026-12-22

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
""", "It stands on the middle lane, x 0.58 to 0.99,\n  directly behind the two columns of red blocks: keep that strip flat, the first row of blocks may have to give way.",
ENGINE + """- The small middle engine: the same one at scale 0.65 (fan radius 0.57), on the flat rear part of the lane.
- The big engines sit on the rear half of the upper flanks: plain flat plates there.

## New

- **Hull** (`body`), one piece, target 2000-2600 triangles. Symmetrical. The hazard plates are single-sided sheets in the original and need thickness;
  one design with the APC 4's.
""")}
for k, (head, eye, rest) in D.items():
    open(W + f"apc{k}/bestand.md", "w", newline="\n").write(head + COMMON % eye + rest + FILES + open(W + f"apc{k}/bilder.txt").read())
