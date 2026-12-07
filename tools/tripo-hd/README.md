# HD machines from Tripo

How the prologue's Grunts were remade for the HD look (`classic/built/models/<colour>/`, which a story shows in every
look). Tripo Studio does the modelling and painting; its uploads and downloads are done by hand. Working files
(sheets, renders, Tripo downloads in `modelle/<name>/model.glb`, the Gemini bill) stay in `renders/prologue/tripo`,
outside git, like `classic/`.

Python scripts run with Blender's Python (numpy; Pillow where pictures are cut), Blender scripts with
`blender -b --factory-startup -P <script> -- ...`. Each script's docstring gives its arguments.

## Routes

**Any machine, piece by piece** (since 2026-12-06, the start for every machine remade in HD): `part_sheets.py <id>`
takes the machine apart into the pieces its rig moves, so each can be redrawn and remodelled on its own and the new
model still fits the old skeleton and its animations: the hull, each weapon with its arm or mount, each leg (thigh,
shin, toe), track unit (plate and belt), wheel or hover pod, each arm with its claws or fingers, each wing with its fan.
The eye box stays the original game's and is left out. Pieces of the same shape (left and right, front and back legs)
share one sheet. Each piece is exported Overhauled (`export_overhauled.py`, one object per node, so the pivots stay)
and made a 2x2 sheet (`sheet_glb.py`) in `renders/hd-parts/<id>/<piece>/`; `pieces.json` lists the nodes of each.
`--gemini` hands every sheet to `gemini.py` with `prompts/hull.txt` or `prompts/part.txt` (same views and outline, real
geometry for the painted details; the hull without eyes and with closed sockets, the parts with their joints where
they were). `--list` shows the pieces of every machine; `--keep`/`--drop` overrule the rule by node name, `--only`
makes just some pieces, `--note` adds a line to the prompt.

**A new shape (Grunt 1).** Overhauled views of the hull (`part_sheets.py`) → a 2x2 sheet → `gemini.py` (Vertex, about $0.14 a sheet;
project from `GOOGLE_CLOUD_PROJECT` or `renders/prologue/tripo/vertex-project.txt`) → the four cells into Tripo's
multiview → `stretch_glb.py` where the shape came out too narrow → `tools/blender/meshy_rig.py` with a plan (`"still"`:
the wheels) → copied to `classic/built` → `stretch_side.py`, `shift_upper.py` (or `mirror_half.py`) →
`decal_plate.py` lays the race emblem on as a decal (`cut_emblem.py` cuts its background out).

**A new paint on the old shape (Grunt 2).** `export_overhauled.py` writes the Overhauled nodes as one GLB with a fresh
unwrap and the old texture baked on (each part tinted by its diffuse colour, as the game does) → Tripo retextures it →
`compose_overhauled.py` lays Tripo's meshes back onto ours (turn search and Procrustes), keeps its UVs and maps per node
and swaps the emblem plate. Tracks: `belt_overhauled.py` puts the HD tread belts on the old outline, optionally with
rounded bends. `take_nodes.py` copies nodes between exports of the same rig (one loadout's hull onto another).
Pieces that stand apart in the original (the Geo Locator's leg segments) are first grown into each other with
`grow_parts.py` (about their pivot, or a foot about its tip so it stays on the ground) into `classic/built`, and
exported from there; parts with several textures are baked each with its own.

**A walker's new legs (Meshy).** `tools/meshy/meshy_multi.py` makes one textured mesh from up to four views (Meshy
Multi-Image to 3D, front view first, a triangle count of your own). The hull goes through `tools/blender/meshy_rig.py`
as usual. One leg is enough: `fit_legs.py` fits it onto a reference leg of the old rig (similarity ICP over turns),
cuts it into thigh, shin and toe and lays each piece on every leg, all sharing one texture. `leg_mounts.py` then
gives the hull a drum the thighs plug into, with a ball on each pivot and a neck into each thigh, so no leg hangs
loose however it swings; it paints from plain patches of the textures already there.

**A new weapon.** `sheet_glb.py` renders a 2x2 sheet of a GLB → Gemini redesigns it → the cells into Tripo →
`fit_weapon.py` puts the model on the mount: rear end, inner flank and height of the original weapon, its length times
a factor.

Then, after every change to a red built export: `tools/race-recolour.ps1 -Only <texture folders>` for new painted maps
and `race_built.py classic <id>` for the blue, green and yellow exports. `look_glb.py` gives a GLB's facts and four
views. Check in the Studio: `MACHINES_LOOK=Hd MACHINES_STUDIO="<folder>,GRUNT"`, with `MACHINES_STUDIO_VIEW=az,el`,
`MACHINES_STUDIO_LOADOUT=ELECTRIC`, `MACHINES_STUDIO_RACES=1`.
