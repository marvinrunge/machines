# The control kit: flat walls now, depth later

The tomb (and later the graveyard bunker's inside) is built from a kit in the style of the original's `control` planet
(user 2026-12-15: first with flat walls as in the original, then the textures redrawn by Gemini and swapped in, then an
analysis of where Blender can give the walls more depth while their contact points keep meeting a flat edge).

- `tools/blender/control_kit.py` writes `game/assets/story/props/ctrl_*.glb`: plain boxes the size of the ship's kit,
  each face textured once with one of control's textures, black where the original is black. A deck whose `.look` says
  `kit ctrl` is built from them (`DeckLook.Kit`, `Props.Get`); no ceiling, open and black above as `control` is.
- `tools/blender/control_textures/*.jpg`: control's textures redrawn by Gemini (gemini-3-pro-image, 2048 px, the same
  layout as the originals; $0.84 for six). `--original` builds from the player's own copy instead, for comparison only.

| piece | size (m) | texture | where the original has it |
|---|---|---|---|
| ctrl_floor | 4 × 4 × 0.3 | tiles_b | floors |
| ctrl_floor_grate | 4 × 4 × 0.3 | floor_b | floors (copper pipe trenches) |
| ctrl_wall, ctrl_wall_plain | 4 wide × 8 high × 1 | spine_b, spine2_b | the 10 m cliffs between the levels |
| ctrl_wall_low | 4 × 4 × 1 | spine2_b | |
| ctrl_wall_corner, _low_corner | 0.54 × 0.54 | rust_b | |
| ctrl_pillar | 1 × 1 × 8 | stpip_b | |
| ctrl_crate_large | 3 × 2.2 × 2.1 | stpip_b, rust_b | in place of the ship's crates (cover) |

stpip_b is no longer the original's: Gemini drew towers with railings into it (user: "sieht aus als wäre das so ein
Geländer"), so it is now plain vertical pipes on a dark plate, free of the original, without pipes running across.

## Where the pieces meet

A piece meets its neighbours only along known lines, and those must stay at the flat face (the plane the flat kit
has now) for a seam to close:

- **walls**: the left and right edges of every 4 m module (the next module, a corner column, a door frame's post); the
  bottom edge on the floor; the top edge at 8 m is free (black above). One row of modules per wall (8 m), so no
  horizontal seam between modules.
- **floors**: all four edges against the next floor module; machines stand at the top, so nothing may rise above it.
- **corner columns and pillars** stand alone: their edges are their own corners.

## Where depth can go

Rule for every piece: a border strip of **0.2 m** along each contact edge stays at the face plane (the displacement
fades to 0 there); inside it the relief may come forward (walls) or go down (floors). A shape that crosses a contact
edge is allowed only if its cross-section is the same all along it (a horizontal pipe, a band), so it meets the same
shape on the neighbour.

- **spine_b (wall, machinery)**: the most to gain. The vertical cylinders and pumps of its middle 70 % as real
  half-cylinders, 0.15 to 0.35 m proud; between them the dark back recessed 0.1 m. The pipe rail along the top (12 %)
  as one horizontal pipe of constant section, running through the module's side edges. The brass band and hazard stripe
  at the bottom (20 %) as a plinth 0.08 m proud, also of constant section along the wall. The cylinders nearest the side
  edges end in the 0.2 m flat strip: one is cut by the texture's right edge now and must be moved in (or left flat).
- **spine2_b (wall, plate)**: the plate stays flat (it is the flat edge); the top pipe and the bottom plinth as on
  spine_b. Panel seams as 1 cm grooves.
- **tiles_b (floor)**: flat; its seams as 5 mm grooves and the plates' wear in a normal map only. Nothing is to rise.
- **floor_b (floor)**: the two copper pipe bands lie at the module's own left and right edges, so neighbours in x share
  a trench. Sink them: a trench 0.15 m deep with the pipes in it, their tops at floor level, the rim strip flat; along
  y the trench runs through the edge with a constant section, which meets the next module's.
- **rust_b (corner columns)**: rivet heads as small domes (2 cm) along the seams, the seams 1 cm grooves; little to gain.
- **stpip_b (pillar)**: the cylinders and pipes 0.1 to 0.2 m proud all round; the brushed strip at the top flat; the
  pillar's own corners stay square (no neighbour).

## How

1. A height map per texture, its relief as grey levels in the same layout (Gemini from the redrawn texture, or painted
   from it), with the 0.2 m border strips at middle grey (the face plane).
2. In Blender: the face subdivided (about 2 cm cells), displaced by the map times the depth above, the border masked;
   decimated to 2 000 to 4 000 triangles a module; the detail lost in that baked into a normal map.
3. The same frame and size as now, so DeckView places them unchanged; checked in the tomb from close by at the seams,
   corners and door frames.

## What was built (2026-12-15): `tools/blender/control_relief.py`

Run after `control_kit.py`; it overwrites the pieces below (GLB and JSON) and leaves the floors flat. Each textured face
is a grid (1.25 cm cells on the walls, 0.5 to 1.5 cm elsewhere) sunk by a depth map written in the script from the
texture's layout: the cylinders, pipes, flanges, rails and plinths placed by hand from the picture, the dark machinery
between them sunk by its brightness. Decimated (Blender's collapse), then snapped back onto the box's edges and face
plane; normals sharp above 38°. A normal map per texture (1024 px, the brightness's high-pass as height) carries the
rivets and scratches the decimation drops (no bake: the fine detail is made from the texture directly).

**Depth goes into the piece, not out of it.** DeckView sets a wall module with its box's front (max z) on the deck's
face, and the machines' paths stop there: relief standing out would push the whole module back (its strips would no
longer meet the door frames and corner columns) or into the machines' way. So the box's faces stay the outermost
plane, the bounds and frame are the flat kit's, the crowns of the cylinders reach the face and the back lies behind
it. The plan's "0.15 to 0.35 m proud" is the same relief measured from the back instead of the face.

| piece | tris | relief (depth behind the face) |
|---|---|---|
| ctrl_wall (spine_b) | 3 609 | machinery field 0.22 to 0.42 m deep by its brightness, six cylinders round up to 0 to 0.05 m (the thin pipe 0.12), the big pipe across up to the face, rib band 0.04 to 0.15, dark band 0.16 to 0.32, rail in a 0.14 m slot, plinth at the face with 1.5 cm seams |
| ctrl_wall_plain (spine2_b) | 2 410 | big pipe up to 0.03 m (back 0.42), its flange at the face, plate 0.06 with 1.2 cm seams, rail up to the face in a 0.10 slot, plinth at the face |
| ctrl_wall_low (spine2_b, 4 m) | 2 009 | as ctrl_wall_plain, the texture over 4 m |
| ctrl_wall_corner / _low_corner (rust_b) | 1 202 / 802 | the plates' seams as 1.2 cm grooves every 0.5 m (rivets in the normal map) |
| ctrl_pillar (stpip_b) | 4 004 | plate 0.07 m deep, rails 0.04, the pipes round up to the face (the thin ones 0.02), flanges at the face; the texture shifted so that each face's corners fall on plate |
| ctrl_crate_large (stpip_b sides) | 3 006 | plate 0.12 m deep, pipes and flanges up to the face; ends and top rust_b, flat |

Contact strips at the face plane: 0.2 m at the walls' sides and foot (5 cm at their free top), 3 cm on the pillar's
corners, 1.5 to 2 cm on the columns', 6 to 8 cm round the crate's sides; the depth fades to 0 over 3 cm inside them.
Every module's edge profile is therefore the same flat one, so ctrl_wall and ctrl_wall_plain (laid in turn) and the
columns, frames and pillars meet as before. The horizontal pipes and rails end in the side strips with their crown at
the face, as if they ran into the next plate; the rail and plinth, painted on the strips too, read as continuous.

Left out: the floors (flat, as planned; no grooves yet), rivet domes as geometry (too small for the budget).

## Doors, lamps and dressing

`tools/blender/control_props.py` writes control's own versions of what was still the ship's in the tomb, modelled and
textured with the same redrawn textures, each in the frame and at the size of the ship's prop it replaces:
`ctrl_door_frame` (DeckFrame's measures, so it bends to a slot as the ship's does), `ctrl_door_leaf`,
`ctrl_lamp_emergency`, `ctrl_lamp_wall`, `ctrl_barrel`, `ctrl_generator`, `ctrl_pipe_run`, `ctrl_pa_speaker`,
`ctrl_junction_box`. A deck without a ceiling (`DeckLayout.Open`) hangs its lamps on the walls, 5 m up under the pipe
runs, and every wall lamp 0.45 m out from the wall's face (`DeckLayout.WallLampOut`), past the relief; their brackets
reach back to the face. Left the ship's: the alarm beacons (a red dome on a base), the hack terminal (its screen is
fitted to the ship's model, Props.AddScreen).
