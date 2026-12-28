# Buildings by hand: the shared kit

Samples to copy from: `../bau-military-factory` (leaning walls, chimneys, pad) and `../bau-civilian-lab` (doors, screen, curved roof).
`PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"` (there is no plain `python` here).

## Start a building
1. Measure: `$PY bau-teile/knoten.py C:/Projekte/machines/classic/remake/models/red/<ID>.json` lists nodes, places, boxes, textures.
2. Folder `bau-<name>/` with `bau.json` (schema in the head of `bau.py`) and one `<piece>/modell.py` per texture.
3. Original's pictures: `$PY bau-teile/bau.py bau-<name> original=35_25,35_40,215_30,0_8,90_10`
4. First look: `$PY bau-teile/bau.py bau-<name> bau=1024 lack setzen ao lack setzen sicht`
5. Final: the same with `bau=2048`, then `bild=35_25,35_40,215_30,0_8,90_10 offen=0_8 rassen=35_40`. One changed piece: `bau=2048:<piece>`.

The model lands in `probe-hand/<ID>.json`, the textures in `classic/meshy/textures/<textur>/`; nothing is written to `classic/built`.
Run in the background with a log. One call holds one of the machine's two heavy places for all its steps (5 to 10 minutes): one call at a time per builder.

## Order of the steps
- `setzen` after the first `lack` (it only refers to paint maps that exist), `ao` after `setzen`, then `lack` again.
- `bau` throws the piece's soft shade away, so after every `bau`: `setzen ao lack setzen`.

## Size and density (measured on the two samples)
- 90 to 130 texels a metre at 2048. One piece carries about 110 to 230 m2 of seen surface. If `RESULT texels a metre` says less than 85, split the piece; at most four 2048 sets.
- 4500 to 5300 triangles a building. Plates .15 to .20 m thick, joints .05, bolts .08 radius, chips `klein` 1.2, clouds `gross` 3.2.
- Joints every 3 to 6 m. More, smaller plates look like a toy.

## Parts in `bau_teile.py` (docstrings there)
Walls: `wall_frame` (upright or evenly tapered wall), `wall` (leaning to one side), `courses` (rows of armour), `armour`, `plinth`, `edge_beam`, `face`.
Openings: `door_frame`, `recess`, `vents`, `porthole`, `lamp_strip`. Pipes: `pipe`, `bracket`, `bundle`. Others: `flue`, `round_chimney`, `ladder`, `pad`, `bolt`.
`flue`, `round_chimney`, `bundle`, `ladder` are used by no sample; `probe/probe-lack.png` shows them painted (`bash bau-teile/probe/lauf.sh`).
Colours: red black gun steel yellow stripe lamp hole rubber extra (own tone, same in all races) screen (glowing green).

## Shapes and paint, learnt in the second round
- Curved plates: the outline as a row of Bezier points (`bez` in `../bau-civilian-lab/hinten/modell.py`), unrolled over the folds, cut at the folds with `cut`, then `k.skin` over the parts. Take each fold in two steps.
- Hoses: points through a spline, smoothed, three stations a point, `pipe(..., n=10, wh=0)`; steel clamps give scale. Straight pipes keep `bend`.
- Dents, a patch, one yellow marked plate: see `skin3` and `BEULEN` in `../bau-military-factory/schlot/modell.py`. In a mirrored group put them on the sides, never on the back or front; a single patch gets a group of its own (`flick`).
- `bau_lack.py` paints dirt from the shape: thick in joints and along edges, runs start at each plate's upper edge (`fall`), the field stays calm. Do not add blotches of your own. More dirt: `schmutz` 1.3, less: .7.
- `yellow` is only for narrow marks: it keeps a full tone and wears at its very edge alone.
- Twins: `teile_militaer.turned(folder, group, name, deg, at, flip)` writes copies of a group with the same texels (`<group>@<name>` in `knoten`): eight roof sectors for one. `"fremd"` borrows another building's finished piece (pad, lab door).
- A detail that is only in the map may stand out .13 m at most above the low mesh below it, or it bakes black (rings and arrows on a deck).
- `abrieb` in bau.json is the wear of the edges (1 = default; .6 to .8 for finely divided pieces, which turn white otherwise). `ton.py` shows the clay and the texel density before a full build.

## In a match
`$PY bau-teile/gefecht.py bau-<name> [fokus=x,y,pitch,distance,yaw] [ab=<s>] [n=<pictures>,<s>] [viel=3]` -> `bau-<name>/gefecht/`. The building stands near 741,697, entrance to the east (yaw 90 looks at it); technicians drive into a lab by themselves, `viel` sets a factory to work. The blue frame is the game's marker under the mouse pointer.

## Traps
- Bars over a glowing screen: at most .06 m above it, or it goes black at a low camera angle (`behalten` lifts the screen).
- `low=False` puts a thing into the maps only. It may stand at most .13 m (`ext`) above the mesh below it, or the bake starts inside it and it vanishes.
- `wall_frame` gives wrong outlines on a wall that leans to one side: use `wall`.
- `k.stripe` direction must not be exactly in a plane's normal: (.001, 1, 1), not (0, 1, 1); otherwise the stripes bend.
- `mirror=True` halves the texels, but marks repeat at the middle plane. The paint fades them there; put a plate that crosses the middle into a group of its own if it is large (chimney front `stirn`).
- Nothing below z = 0: a leaning pipe's rim dips under it, start it at .04.
- Doors: the leaf slides into the wall, so nothing on it may stand out further than the original's face, and the pocket behind the wall must be empty, with a dark `face` behind it (or one sees through the building). Always look at `offen`.
- Behind a doorway the original has a black plane; keep one at the same depth. `interior` and `.cdf` shadow nodes stay as they are.
- Pads are no platform (owner 2026-12-23): the game hides the plate and prints its picture on the ground (`RigView.PrintPads`). One flat quad with a good texture, nothing standing up, no edge, no separate detail; leave it out of comparison sheets.
- Pads: `"fertig": true` (plain maps). The pad printer reads no mixed paint, and it prints at 48 texels a metre at most.
- Parts the game animates by their texture name (`scrn1.bmp`, `chimhot1.bmp`) must be kept with `"behalten"`.
- `sicht` is Blender's light, lamps look pale there. Judge colours only by `bild`.
- Leave one calm flat field for the emblem. No emblem on the model.

## Sheets
`bau_tafel.py -- <list.json>` (in Blender, through `rad/schwer.py`, see `../bau-civilian-lab/ende.sh`) makes a labelled sheet (`../bau-military-factory/tafel-*.json` are the two samples' lists).
