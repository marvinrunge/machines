# HD machines from Tripo

How the prologue's Grunts were remade for the HD look (`classic/built/models/<colour>/`, which a story shows in every
look). Tripo Studio does the modelling and painting; its uploads and downloads are done by hand. Working files
(sheets, renders, Tripo downloads in `modelle/<name>/model.glb`, the Gemini bill) stay in `renders/prologue/tripo`,
outside git, like `classic/`.

Python scripts run with Blender's Python (numpy; Pillow where pictures are cut), Blender scripts with
`blender -b --factory-startup -P <script> -- ...`. Each script's docstring gives its arguments.

## Three routes

**A new shape (Grunt 1).** Overhauled views of the hull → a 2x2 sheet → `gemini.py` (Vertex, about $0.14 a sheet;
project from `GOOGLE_CLOUD_PROJECT` or `renders/prologue/tripo/vertex-project.txt`) → the four cells into Tripo's
multiview → `stretch_glb.py` where the shape came out too narrow → `tools/blender/meshy_rig.py` with a plan (`"still"`:
the wheels) → copied to `classic/built` → `stretch_side.py`, `shift_upper.py` (or `mirror_half.py`) →
`decal_plate.py` lays the race emblem on as a decal (`cut_emblem.py` cuts its background out).

**A new paint on the old shape (Grunt 2).** `export_overhauled.py` writes the Overhauled nodes as one GLB with a fresh
unwrap and the old texture baked on (each part tinted by its diffuse colour, as the game does) → Tripo retextures it →
`compose_overhauled.py` lays Tripo's meshes back onto ours (turn search and Procrustes), keeps its UVs and maps per node
and swaps the emblem plate. Tracks: `belt_overhauled.py` puts the HD tread belts on the old outline, optionally with
rounded bends. `take_nodes.py` copies nodes between exports of the same rig (one loadout's hull onto another).

**A new weapon.** `sheet_glb.py` renders a 2x2 sheet of a GLB → Gemini redesigns it → the cells into Tripo →
`fit_weapon.py` puts the model on the mount: rear end, inner flank and height of the original weapon, its length times
a factor.

Then, after every change to a red built export: `tools/race-recolour.ps1 -Only <texture folders>` for new painted maps
and `race_built.py classic <id>` for the blue, green and yellow exports. `look_glb.py` gives a GLB's facts and four
views. Check in the Studio: `MACHINES_LOOK=Hd MACHINES_STUDIO="<folder>,GRUNT"`, with `MACHINES_STUDIO_VIEW=az,el`,
`MACHINES_STUDIO_LOADOUT=ELECTRIC`, `MACHINES_STUDIO_RACES=1`.
