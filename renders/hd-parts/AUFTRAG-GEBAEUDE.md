# Brief: rebuild the buildings by hand, in the style of the hand-built machines

The owner on 2026-12-23: "Starte auch die Überarbeitung aller Gebäude in diesem Stil" (the style of the machines in `H/rad/bild/gh.png`, `hand-boss*.png`, which
they called "mega geil"). Read `H/AUFTRAG-HAND.md` first: kit, tools, queue, "Must" and report hold here too. This is what differs.

## Templates, in this order
1. ORIGINAL: `classic/models/red/<ID>.json` (`rad/original.py`), pictures with the Studio, TYPE `BUILDINGS` or the kind (FACTORY_MILITARY, FACTORY_CIVILIAN,
   HARDWARE_LAB_MILITARY, HARDWARE_LAB_CIVILIAN, SMELTER, MINE, GARRISON, BEACON, POD, ICBM). It gives footprint, silhouette, colours, moving nodes, doors, landing pads.
2. The owner's approved drawings: factories and military labs `renders/buildings-gemini/ohne-logo/v4/<kind>-<level>.png` (cut views in `ansichten/`), all others
   `renders/buildings/<kind>/<kind>-<level>[-v2]-gemini.png` (`renders/buildings/picks.json` says which version). Plates, pipes, vents and character come from there.
   No emblems: leave one calm flat field where the drawing shows it.
3. The owner turned down earlier generated buildings ("gefällt mir noch nicht so gut"). The present HD model is no template, only a comparison.

## What makes a building good
- It reads as a big building of heavy armour plates, not as a scaled-up toy: plates 3 to 6 m wide with bevelled thick edges, narrow dark gaps, a plinth, door frames of machine height
  (a machine is 4 to 7 m tall), rows of vents, pipes with rings and brackets, hollow chimneys with depth and soot inside, ladders or rails sparingly as a measure of size.
- Round pipes stay round; bundles of pipes may be real tubes (8 sides) where they show in the silhouette, else maps only. No crowding: large calm areas, details in groups.
- Paint as on the machines (`lack.py`, ids red, yellow, black, gun, steel, lamp ...). The drawings' sand/ochre walls of civil buildings: use the yellow id (it takes each race's
  second colour), check that the total does not turn too yellow, and use dark metal where the drawing is grey. Warning stripes yellow/black at doors and pads.
- Energy: a few well-placed `lamp` fields (windows, slots, door lights) which the game will let the owner recolour. Green screens of the labs glow in green of their own.
- Up to 8000 triangles for a big building, 3000 to 5000 for a small one.
- SHARPNESS: a building is 20 to 60 m wide, so one 2048 map for all of it is a blur (the machines have about 250 to 400 texels a metre). Split it into sensible pieces, each with its
  own map set, use mirroring and repeated modules (one chimney segment, wall bay or pipe bundle used several times shares one map). Target at least 90 to 120 texels a metre on what the
  camera sees, at most four 2048 sets a building. The wear and bolts must have real-world size on a building too: check `lack.py`'s metre-based noise and edge width, a chip on a wall is
  10 to 30 cm, not 2 m. Look at pictures from far (RTS camera, 35,40) and close up (a machine's eye height).
- Every rig node keeps its piece, name and pivot (doors `l_d`, `r_d`, fans, arms, `turner`, flaps; `pad..`/`fpad` are landing pads: thin slabs, original height, or the game prints them on the
  ground, see `game/scripts/PadPrint.cs`; `interior` stays the original's or the present one, only seen from inside). Doorways must really be open behind the doors, nothing may block the way in.
- The lowest edge and footprint stay the original's: placement, collision and damage effects use them.

## Folders
`H/bau-<kind>/`, textures `<kind>-<level>-<piece>-hand` in `classic/meshy/textures/`, trial models `H/probe-hand/<ID>.json`. Shared building parts: `H/bau-teile/bau_teile.py`.
