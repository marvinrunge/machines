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
The eye box is a piece of its own (user 2026-12-07: retexture the eye boxes too and fit them to the design a
little); its eyes stay the original game's. Pieces of the same shape (left and right, front and back legs)
share one sheet. Each piece is exported Overhauled (`export_overhauled.py`, one object per node, so the pivots stay)
and made a 2x2 sheet (`sheet_glb.py`) in `renders/hd-parts/<id>/<piece>/`; `pieces.json` lists the nodes of each.
`--gemini` hands every sheet to `gemini.py` with `prompts/hull.txt` or `prompts/part.txt` (same views and outline, real
geometry for the painted details; the hull without eyes and with closed sockets, the parts with their joints where
they were). `--list` shows the pieces of every machine; `--keep`/`--drop` overrule the rule by node name, `--only`
makes just some pieces, `--note` adds a line to the prompt.

What keeps the redraws alike and spares the user instructions (2026-12-07):

- **Straight pieces.** A piece that stands slanted on the machine (a Reaper's leg at its corner) is turned straight
  for its sheet, so the views are a true end view and a true profile; `pieces.json` keeps the turn.
- **House style.** `style/rules.txt` is part of every prompt (armour in the race's colour with its rims, dark
  gunmetal beside it, yellow only as small lights, worn matt paint), and the files in `style/units` add rules of
  their own, one a line, for every machine whose id begins with the file's name (`ADMINISTRATOR.txt` for the class,
  `ADMINISTRATOR_5_COMMANDER.txt` for that machine in all its loadouts). There `<kind>: <rule>` (hull, leg, weapon, hover pod, …) holds for pieces of that kind only,
  and `check: orange 0.4, yellow 0.3` lets a machine that keeps a second colour pass the check, which then judges by
  the machine's rules (the Commander keeps part of its yellow-orange, and its hover nozzle flaps stay flat plates
  with their warning stripes: user 2026-12-07). The rules stand as short lines inside the prompt's list: as a block of their own at the end,
  Gemini drew a new piece from them and dropped the sheet. `style/refs` holds a picture of the finished HD Grunt 2.
- **Race colours.** `style/races.txt` holds each race's second colour as the original painted it (red with yellow
  and orange, blue with red and white, green with red and lime, yellow with dark blue and violet): the redraw keeps
  the red race's second colour in small separate details, and the other races' maps give those details their own
  second colour, not only the armour its colour (user 2026-12-08); `tools/race-recolour.ps1` does both since then.
- **Only the sheet goes to the redraw.** With the hull's picture or style pictures beside the sheet, Gemini stopped
  keeping the outline (a leg's view came back as the hull). `--show-hull` and `--show-style` send them anyway. The
  hull is still drawn first, and the check compares each part with the hull's front view.
- **Self-check.** Each redraw is measured (`check_sheet.py`: the overlap of each view's outline with the sheet's,
  and the shares of red, orange and yellow) and looked at by a cheap model (`judge.py`, gemini-3.8-flash: same views,
  views that agree, the style, no eyes, no text, a match with the hull). A rejected redraw's faults go into the next
  prompt (as one more item of its list, like `--note`), three tries at most (`--tries`); the best becomes
  `<piece>/chosen.png` with `check.json`. `--no-check` takes one redraw as it comes, `--recheck` draws nothing and
  checks the redraws already there anew. The judge is strict (two side views that look alike, small differences
  between views), so a piece often ends with the best of three and a list of faults; the user's verdict on the
  review page decides. `--only <piece> --pick <n>` makes another of the redraws the chosen one by hand.
- **Mending.** `--gemini --only <piece> --fix "<what>"` hands Gemini the chosen redraw in place of the sheet and
  asks for that one change (`prompts/fix.txt`); the result is checked against the sheet as usual. For a small wish
  this holds far better than a new redraw.
- **No hydraulics.** Pistons, cylinders and pumps would have to be animated, which the old rigs cannot do (user
  2026-12-07): the rules forbid them, the judge looks for them, joints are plain hinges, pins or sleeves.
- **Glowing parts.** A part that glows has a black diffuse colour and its colour in `emissive`;
  `export_overhauled.py` adds the two, or a laser's core comes out as a black box and is redrawn as armour (the
  Commander's pulse cannon, user 2026-12-07). The rules keep what glows open and glowing.
- **Only what the sheet shows.** The prompt names a weapon "with its arm or mount only where the picture shows
  one": named without that condition, a rifle with no mount came back three times with an arm hung under it (the
  Overseers' pulse rifle). Likewise a wing unit: named "with its fan, flaps or turbine", the Bosses' engine boxes
  with a flat blade came back as an aircraft's nacelle.
- **Mending by hand.** `fit_cells.py` mirrors one view from another or scales a view onto the reference's outline,
  for a redraw that is right but for a view drawn too large or a side view that came back the wrong way round.
  Save its result as the next `gemini-<n>.png` and run `--gemini --recheck --keep-sheets --only <piece>`.
- **Effects stay the game's.** A weapon's effect mesh (the Bee's ball of plasma, texture `elec2_bt`) is left off the
  sheet with `--skip "<the default>|elec2"`, like the eyes.
- **Emblem plates** (the race's logo, the Commander's spiral) are left off the sheets by default (`--skip`).
- **Review page.** `review.py` gathers every piece's sheet and chosen redraw into `renders/hd-parts/review` (JPEGs,
  `data.json`, `review/index.html`), which is published as the artifact "HD-Teile Prüfung". There the user says OK or
  Nochmal to each piece and may comment; its database (collection `verdicts`) keeps that, with where the comment
  goes: a note for this piece's next redraw, a rule for the machine, or a rule for all machines.

From the chosen redraws to the model (tried on the Commander 5, 2026-12-07): `piece_model.py <id>` cuts each
piece's chosen redraw into its four views (`<piece>/views/`) and has Meshy build a mesh from them
(`tools/meshy/meshy_multi.py`, 30 credits a piece) into `<piece>/meshy/model.glb`. `fit_piece.py classic <id> <piece>
<model.glb>` (Blender's Python, for numpy) lays it onto the old rig: the mesh's bounding box onto the original
piece's, each axis on its own, the best of four turns about the vertical, cut into the piece's rig nodes, written
into `classic/built/models/red/<id>.json` (started from the Overhauled export where there is none). Pieces that share
the sheet get the same mesh, corner for corner or mirrored across the machine's middle. Emblem plates stay. Not yet:
pieces drawn turned (slanted legs), and glow (Meshy gives no emissive map).

`glow_piece.py classic <id> <piece> [--front 0.5]` (a Blender script) makes a fitted piece glow: Meshy brings no
glow map, so it reads the light off the colour map (bright and bluish, `--hue` for another colour), writes
`emission.png` beside the maps and names it in the export's parts; `--front` lights the muzzle too, which Meshy
paints as dark glass because the redraw has it white on white.

`tuck_piece.py classic <id> <piece> --axis x --beyond <wall> [--low] [--high] [--keep]` mends a fitted mesh that has
something standing out beyond a wall (the Commander 5's hull had a shelf half a metre deep below its back wall,
where the original's hip has a narrow point): it moves those corners towards the wall, in the rest pose.

An eye box keeps its shape and gets its redraw as a new texture (`paint_piece.py`, which `piece_model.py` calls for
it; `fit_piece.py ... <piece>/painted/model.glb --turn 270`): Meshy made a thin frame or a thin slab of the plain box,
whatever was done to the eyes. Each face takes the view it faces, top and bottom the side view; `blank_eyes.py`
turns the drawn eyes into an even black screen, and the plate behind the eyes is cut in nine so the drawn frame
fills the rim that shows beside the original's eyes. Those eyes (a picture of their own, black with a white glow,
which the game finds and lights) stay in the node and stand before the new screen.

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
