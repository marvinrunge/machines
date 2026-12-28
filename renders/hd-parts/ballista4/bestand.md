# Ballista 4 (AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2), inventory 2026-12-21

Overhauled model `classic/remake/models/red/AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2.json`, no HD model yet
(`classic/built` has none; the temporary one for the templates was moved here as `rumpf.json` / `werfer.json`).
Pictures: `original.png` (35/25, 0/0, 90/0 top row; 180/0, 215/20, 0/85 bottom row).

## Rig nodes (Overhauled)

| node | parent | pivot (x, y, z) | size (l x w x h, m) | tris | texture | what |
|---|---|---|---|---|---|---|
| agb4.cdf | - | 0,0,0 | 10.4 x 6.5 x 0 | 10 | - | shadow plane |
| hip | agb4 | 0,0,0 | 10.0 x 7.1 x 7.9 | 110 | bal4l1_b, bal4s1_b | the whole hull: hood, two flank walls, middle block |
| l_gun / r_gun | hip | 0, -/+1.5, 6.7 | empty | 0 | - | launcher mounts on the shoulders, turned 45 deg outward about x |
| mult2.cdf (x2) | r_gun / l_gun | 0,0,0 | 4.1 x 3.9 x 2.8 (box 3.25 x 3.94 x 1.96) | 226 | misshole, fangrl_t, stripes1, mach_b | multi launcher 2, twin tubes, four flaps, wedge foot |
| fplat | hip | 6.31, 0, 2.83 | 0.41 x 0.72 x 0.40 | 14 | edges, midgar, mach_b | eye box on the nose, 2 flare sprites |
| l_trs / r_trs | hip | -0.66, -/+2.0, 2.5 | 7.26 x 2.67 x 4.41 | 10 | co256 | track skirts |
| l_trx / r_trx | hip | -0.63, -/+2.0, 2.5 | 7.7 x 2.0 x 4.9 | 140 | trax | track belts (tracks: left 8, right 6, -3 repeats/m) |

Both launchers are the *same* mesh (not mirrored); only the mount node turns them +45 / -45 deg. One HD launcher serves both.
The tracks sit almost completely inside the two tunnels of the hull; from outside only their front and lower edge show.

## Reused, not drawn

- **Eye box**: the Ballista 3 and 4 share the same faceplate shape (Studio faceplates.json lists both under one form), 0.41 x 0.72 x 0.40.
  Take one of the HD boxes (skill rule 2) brought to these sizes; the two flare sprites stay.
- **Tracks**: `belt_overhauled.py classic AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2 0.1 0.3` + `tread-plates`.
- **Skirts**: `skirts-co256` (HD done). Careful: the Ballista's co256 skirt is 7.26 x 4.41 m in side view (ratio 1.65),
  the Grunt 2's 2.37 x 0.67 (ratio 3.5). Scaled non-uniformly the drawn fields would be stretched about 2x in height. Most of the skirt hides
  behind the hull's flank walls, so it may be acceptable; check in the Studio before deciding (or cut the skirt to the visible strip).
- **Launcher, option**: the Knight 4/5 HD launchers (mult3/mult4, 708 tris, in classic/built) are the same family (same textures, about the same
  triangle count). The Commander 4 already took the Knight 4's launcher and brought it to its size (`renders/hd-parts/commander4/werfer.py`).
  Multi launcher 2 is much flatter and wider (3.25 x 3.94 x 1.96 against 2.6 x 1.57 x 2.36) and has two big tubes instead of six, so a stretched
  Knight launcher would look wrong. The sheet `w3.png` is meant for a new one; if the owner prefers reuse, the Knight shell with a new front plate
  is the fallback.

## New

- **Hull** (`hip`), one piece; target 2000-2600 tris. Sheets `a2.png` (A, close) and `b2.png` (B, freer).
- **Launcher** (`mult2.cdf`), one piece built once, used for both mounts; target about 1000-1300 tris. Sheet `w3.png`.

## Ballista 3 vs Ballista 4

| | Ballista 3 (AGGRESSOR_3_BALLISTA_T_*) | Ballista 4 |
|---|---|---|
| running gear | six wheels (whl_bt) | tracks with co256 skirts |
| hull | 3.3 x 2.25 x 3.5 m, 200 tris, a car body: low bonnet, raised rear deck, one antenna | 10.0 x 7.1 x 7.9 m, 110 tris, a hood over the tracks with three hanging walls |
| hull texture | bal4s1_b | bal4l1_b + bal4s1_b |
| weapon | one turret `gun` at (-1.33, 0, 0.65): multi launcher 1 or vortex | two launchers on the shoulders |
| eye box | same form | same form |

- **Hull geometry cannot be shared**: different outline and proportions (car body against hood with tunnels), different size by a factor of 3.
- **Shared paint**: both hulls carry bal4s1_b (the green bands, side louvre bands, emblem disc). The two drawings should keep the same paint
  language, so the A sheets of both should agree on how those bands are read (here: yellow-orange bands, black louvre fields, a glowing yellow
  bar on the nose).
- **Eye box**: one HD eye box for both.
- **Launchers**: multi launcher 1 (2.17 x 1.31 x 1.31, one tube) is the same construction as multi launcher 2 (box, four striped flaps, rear grille,
  ribbed sides). One HD launcher design could serve both: built once, scaled, with a front plate of one or two tubes. Worth deciding together
  with the Ballista 3 drawing before any model is made.

## Templates and pictures in this folder

- `nackt.py` writes the temporary built model (`rumpf` = bare hull, `werfer 0` = one launcher upright), `bild.sh <name>` renders its four views
  and moves the model JSON here; `farbe.py` turns the original's green into the red race's yellow-orange and lays red armour over the emblems
  (`rumpf-vorlage.png`, `werfer-vorlage.png`).
- `a.txt` / `b.txt` / `w.txt` (+ `gemeinsam.txt`) first drawings `a.png`, `b.png`, `w.png`.
- `flick.py` retouches (emblem patches red, letter-like marks to louvre blocks, orange louvre bays to gunmetal) -> `a-flick.png`, `b-flick.png`;
  `a2.txt`, `b2.txt` the clean-up passes -> `a2.png`, `b2.png`. `w2.txt` changed nothing (`w2.png`), `w3.txt` -> `w3.png`.
- 7 Gemini pictures, about 0.98 $.
