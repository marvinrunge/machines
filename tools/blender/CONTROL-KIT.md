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

Still the ship's in the tomb: the door frames and leaves, the cover crates and the ceiling lamps, which hang in the air
without a ceiling (the walls' emergency lamps fit control better).
