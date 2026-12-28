# Buildings, second round: the other 19

The owner on 2026-12-23, after the two samples: "Ja, bau alle 19 Gebäude in diesem Stil". So the samples ARE the style.

Read first, in this order: `H/bau-teile/README.md` (kit, steps, traps), `H/AUFTRAG-GEBAEUDE.md` (brief, templates), the two sample folders
`H/bau-military-factory/`, `H/bau-civilian-lab/`, and look at `H/rad/bild/bau-muster-vergleich.png`, `bau-muster-nah.png`, `bau-muster-gefecht.png`.
H = `C:/Projekte/machines/renders/hd-parts`.

## Holds for every building
- Original gives footprint, silhouette, colours, moving nodes; the approved drawing gives plates, pipes, vents, character. Factories and military labs:
  `renders/buildings-gemini/ohne-logo/v4/<kind>-<level>.png`; all others `renders/buildings/<kind>/` with the version in `renders/buildings/picks.json`.
- Higher levels of a kind must look like the next stage of the lower one: share texture sets, chimneys, doors, vents, pads wherever the shape allows.
- Pads are NO platform: the game hides the plate and prints its picture on the ground. One flat quad, reuse the sample's pad texture where the shape fits; leave it out of comparison sheets.
- At most 8000 triangles, at most four 2048 sets, 90 to 130 texels a metre. Glow: a few `lamp` fields (windows, slots, door lights). No emblem, leave one calm field.
- Doors, rotors, arms, screens, `interior`, `behalten` parts keep working. Nothing stands in the way in, nothing below z = 0, nothing floats.
- Check with `bau-teile/gefecht.py` in a match: stands flat, doors open and close, machines get in and out, pad print, moving parts. Take the first picture after 2 s.
- Look at your pictures from far (35,40) and close, correct at least once before reporting. Something you would not defend is not finished.

## Working together
- Several builders share two heavy places (`rad/schwer.py`): one call at a time per builder, in the background with a log; expect waits.
- Kit files in `bau-teile/` only backward compatible: another builder may be running. New parts of general use go into a file of your own `bau-teile/teile_<your group>.py`.
- DISK: only about 19 GB are free. After each finished building delete YOUR OWN rebuildable intermediates (baked raw maps, .blend, logs, trial pictures) so that a finished folder
  stays under 100 MB; keep modell.py, bau.json, notes. Stop and report if less than 8 GB are free.
- Do not touch other builders' folders, `rad/`, `game/`, `classic/built`, `classic/remake`. Nothing installed, committed or pushed. Delete nothing you did not make.

## Deliver
Per building the trial model `H/probe-hand/<ID>.json` and textures `<kind>-<level>-<piece>-hand`. Per group in `H/rad/bild/`: `bau-<group>-vergleich.png`
(Original | Zeichnung | neu gebaut, one row a building, German labels, at most 7000 px a side), `bau-<group>-rassen.png` (four races), `bau-<group>-gefecht.png`.
Report: triangles and texels a metre per building, differences from original and drawing, weak spots, what is unchecked.
