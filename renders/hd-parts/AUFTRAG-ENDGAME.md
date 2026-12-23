# Addendum to AUFTRAG-HAND.md: Wired's endgame machines

The owner on 2026-12-23 about all hand-built units: "Mega geil geworden, alles. Also komplett geil. Genauso." So: the same finish, plates, relief and colours
(about half red in LARGE plates, half dark metal, yellow as accents). Look first at H/rad/bild/hand-reaper.png, hand-ballista.png, hand-commander.png,
hand-behemoth.png, hand-boss.png and gh.png. Everything in AUFTRAG-HAND.md holds, except where this file says otherwise.

- What you build are Wired's own machines. Present models: `classic/wired/models/red/<ID>.json`, recipes in `tools/wired-models/recipes.js`. They give the RIG (nodes, pivots,
  parents, gun mounts, animations, outer size): keep all of it. The reference picture (Gemini, chosen by the owner) gives the SHAPE and character. Where both clash,
  the rig wins and the shape is bent to it; say so in the report. Pictures: `H/../concepts/endgame/<name>/`.
- From the pictures leave out: emblems, painted logos, pistons and hydraulics, hoses that would have to move with a joint. Hoses that begin and end on the same
  part are welcome (the owner likes ribbed hoses). An eye box is never modelled: reuse the finished one of the related machine (all eyes visible from the front).
- `rad/einheit.py` (setzen, ao, bild) and `rad/einbau.py` cannot take Wired models. The Thresher solved all of it: copy from `H/hand-thresher/` (setzen.py, bau.sh, s.sh,
  gang.sh, pose.py, posebild.sh) into your folder and adapt. Studio: `MACHINES_STUDIO_WIRED=1`, trial models from `MACHINES_HD_TRIAL=<folder>`.
- After every `bau` run `rad/rein.py hand-<family>/<piece>` and only then `ao` and `lack` (it repairs mixed paint numbers at plate rims; without it red flecks and glowing dots).
- Reuse the hand-built weapons and parts of the finished families without copying or repainting their textures: hand-reaper, hand-commander, hand-boss, hand-ballista,
  hand-behemoth, hand-gruntwaffen, bolter, hbolter, shared wheel, belts `tread-plates`, multi-launcher-5-hand.
- Each piece that a gun mount carries must sit so that ANOTHER weapon can take its place too (Wired puts loadouts together at runtime, HeroRig.Compose):
  the weapon in its own node, the mount closed and good-looking without it.
- A variant or earlier stage gets its own trial JSON on the same rig: `H/probe-hand/<ID>_VORSTUFE.json` or `_VARIANTE.json`, sharing pieces and textures where it can.
- Budget 8000 triangles per machine, textures 2048 at the end (1024 while trying). Textures `<present name>-hand`. Trial JSONs in `H/probe-hand/`.
- Comparison picture `H/rad/bild/hand-<name>-vergleich.png`: reference | present | new | new beside its smaller sister in true relative size. Sheet `hand-<name>.png`
  with 35_25, 215_20, 0_5, 90_5, and one picture with the four races. Walking or driving: look at two directions, no gaps, no parts through each other.
- Other agents build at the same time, the queue has two places: use the waiting time for modelling, run pieces singly, never poll in tight loops.
