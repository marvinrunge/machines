# Brief: rebuild machines by hand (no Meshy, no Tripo, no Gemini)

The owner on 2026-12-22 about the three hand-built Grunts: "Sieht mega gut aus. Mach das für alle Einheiten." So every machine that still
wears generated pieces is now modelled in code, in exactly the Grunts' style, and painted by our own finish. You build one family.
Project `C:\Projekte\machines`, branch `story-akt1`, everything below under `renders/hd-parts/` (call it H).

## Look at first
1. `H/rad/bild/gh.png`: the target look. `H/grunt1|grunt2|grunt3|hbolter|bolter/bau/modell.py` and `H/rad/grunt_kit.py`: how it was made. Copy patterns, do not edit these.
2. `.claude/skills/hd-selbstbau/SKILL.md` and "Die Regeln" in `.claude/skills/hd-ueberholung/SKILL.md`: the owner's rules. (Their steps with Meshy, Gemini, races do not apply.)
3. The kit: `H/rad/baukasten.py` (Kit, Frame), `teile.py` (slats, lamp, fan, grille, hazard, flap2), `teile_mehr.py` (blade, six, curve), `turm_teile.py` (cross, at, wrap, prism, fold).
   `H/c5rumpf/bau/modell.py`, `H/c5duese/bau/modell.py` (Commander 5, the other approved example), `H/turm*/bau/modell.py` (turrets, weapons).
4. The original: `H/rad/original.py classic/models/red/<ID>.json <node>...` prints its outlines in node space. Pictures of the original and of the present
   model: run the Studio (see below). `H/rad/bild/v<TYPE>-<level>-<35_25|215_20>.png` is the present generated version.

## What makes it good (judged by the owner on earlier machines)
- The ORIGINAL gives silhouette, proportions and where red, black, yellow sit. The owner approved the present version's shape too: keep what it does better
  than the original (look at both), but build clean. A machine must be recognised at once.
- Few large plates with narrow gaps, folded over edges with `skin`; black body under them. Too fine-grained was the most common objection.
  About half red, half black/steel, yellow as clear secondary areas. One quiet red surface left free for an emblem, no emblem drawn.
- Real relief: slats, vents, bolts, rings, hollow round muzzles. Only stripes are paint. Things round in the original stay round (16 to 24 sides).
- No pistons, hydraulics, hoses that would have to move. Nothing floats, no holes when a part turns; parts overlap into their neighbours.
- Weapons with character: layered housing, barrel with collar rings and hollow mouth, magazine; glowing cores fill their frame (`lamp` material, `:glow`).
- Skirts of tracks drawn in, so that the belt shows a little all round (owner, 2026-12-22: "dass die Ketten etwas rausschauen").
- Symmetric parts with `mirror=True`, twins with `:flip`. Every rig node keeps its own piece and its pivot (origin of the node's space).
- Eye box, eyes, antennae, belts (`tread-plates`), and the shared wheel are finished: keep them. Never model an eye box; leave its place free.
- At most 8000 triangles per whole machine, better 4000 to 6500. Small things `low=False` (maps only).
- No cheap first version: look at close-ups yourself and improve at least twice before you report.

## Tool: `H/rad/einheit.py` (read its head comment)
`PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; "$PY" rad/einheit.py <family> bau=1024 ao lack setzen bild`
- Your folder `H/hand-<family>/` holds `einheit.json` and one subfolder per piece with `modell.py`, which ends with
  `main("<texture>", "hand-<family>/<piece>", build)` (`main` from grunt_kit). Texture names: the present folder's name with `-hand` for `-hull` and so on; new names only.
- Steps can be run singly: `bau=1024:<piece>` for one piece, then `lack:<piece> setzen bild=35_25`. A changed piece loses its soft shade: run `ao` again before the last `lack`.
  Last round at 2048: `bau=2048 ao lack setzen bild=35_25,215_20,0_5,90_5`.
- For close-ups crop the single pictures (3300 px tiles come from `H/rad/bild/hand-<family>-…`); `H/rad/kacheln.py` makes sheets.
- Example `H/grunts/einheit.json`.
- Studio in the original's look: `bash rad/studio.sh <TYPE> o<TYPE> Original 35_25 215_20 0_5 90_5` (use `"$PY" rad/schwer.py - bash rad/studio.sh …`, it waits for a free slot).

## Must
- The computer has 16 GB. EVERY Blender or Godot start goes through `einheit.py` or `rad/schwer.py` (queue, two at a time). Several families are built at once;
  waiting is normal. Never start Blender directly, never kill processes you did not start. Commands over 2 minutes in the background, at most 10 minutes each.
- Write only inside your own folder, your own new texture folders in `classic/meshy/textures/`, `H/probe-hand/<your IDs>.json` and `H/rad/bild/hand-<family>*`.
  Shared files in `rad/` (kit included) stay untouched; if one has a fault, work around it in your folder and report it.
  `classic/built/models` stays untouched. No commit, no push, no deleting outside your folder, no web, no paid service.
- Long shell commands are refused on this Windows machine: write files with the Write tool, run them with short commands. Keep output short.
- 0 ERROR lines in the Studio.

## Report (your last message, short)
Triangles per model, pieces and their textures, what of the original you left out or changed, what you did not check, faults you know of,
and the paths of the sheet and of a comparison picture `H/rad/bild/hand-<family>-vergleich.png` (original | present | hand-built, one row per level, front view).
Report honestly what does not look good yet.
