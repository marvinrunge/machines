# Ballista 3: inventory (2026-12-21)

Loadouts: `AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1` and `AGGRESSOR_3_BALLISTA_T_VORTEX`.
Models: `classic/remake/models/red/<ID>.json` (Overhauled). No HD file in `classic/built` yet.
Pictures of the present model: `original.png` (row 1 multi launcher, row 2 vortex; 35/25, 0/0, 90/0, 180/0, 215/20, 0/85).

## Rig (metres, x forward, y left, z up)

| node | parent | pivot | size | triangles | note |
|---|---|---|---|---|---|
| agb3.cdf | - | 0,0,0 | 3.72 x 3.21 x 0 | 10 | ground shadow quad, not a part |
| hip | agb3 | 0, -0.01, 1.25 | 3.30 x 2.24 x 3.48 (with antenna; box alone up to z 0.97 local) | 200 | hull: flat box, keel block below, two horn plates on the rear deck, one thin antenna blade (1 tri, left rear) |
| gun | hip | -1.33, 0.01, 0.65 | - / vortex 3.41 x 2.78 x 2.32 | 0 / 278 | turret pivot; the vortex sits directly in it |
| mult1.cdf | gun | 0,0,0 | 2.77 x 1.53 x 1.86 | 225 | multi launcher 1 (only in that loadout) |
| fplat | hip | 1.69, 0.01, 0.76 | 0.41 x 0.72 x 0.40 | 14 | eye box, 2 spinners, 2 sprites |
| l_w1..3, r_w1..3 | hip | x +1.15 / 0 / -1.15, y +-1.05, z -0.65 | 1.21 x 0.89 x 1.21 each | 264 each | six identical wheels (whl_bt) |

Whole model: 2033 triangles (launcher), 2086 (vortex).

**Hull and wheels are shared.** Compared node by node: hip, fplat and all six wheels have the same transforms; the wheels'
and fplat's positions are identical, the hip differs by at most 7 mm (rounding of the export). So hull and wheels are drawn
once (`A.png`/`B2.png`, `rad.png`) and serve both loadouts; only the `gun` contents differ.

Vortex details: the gun node holds a 2-triangle platter (whl_bt, 2.0 m round, lying on the deck), three tapered arms
meeting in a knot in front (dome_b/mach_b), six loose small triangles round the effect (left out of the drawing) and the
dark disc, which is a **sprite** (whl_bt, 2.79 m), not geometry: it is the effect and stays an effect. The lower arm's foot
touches the platter's front edge; the upper arms end free, held by the knot.

Multi launcher 1: box with one round tube in a square face, rear grille, four striped fins with antenna rods, and a black
3-triangle wedge below (z -0.01..0.67 local) that is the only link down to the deck: in HD it must be a solid mount
block, so the launcher does not float between the horns.

## What can be reused

- **Eye box**: never drawn. Original box 0.41 x 0.72 x 0.40 m on the front face; take one of the HD boxes
  (`aggressor-2-assassin-fplat`, `aggressor-3-assassin-fplat`, `administrator-5-commander-fplat`) scaled to these sizes.
- **Antenna**: a thin blade; build it as a blade (`fin_spinners.py`-style) or take `aggressor-3-assassin-antenna`; left out of the hull sheet.
- **Wheels**: no HD wheel of this kind exists yet (whl_bt is also used by Grunt 1, Knight 4, Behemoth 4, Resource
  Carrier 1, Lab Tech 2, so one HD wheel could serve them too). Drawn once in `rad.png`; one model, used six times.
  Round part: building it by hand in Blender from the Overhauled form and texturing it may be better than generating.
- **Multi launcher**: `administrator-4-commander-launcher` (multi launcher 5, HD) and `aggressor-4-knight-multi` exist,
  but they are six-tube boxes of other proportions; the launcher 1 has one tube. The look (red ribbed box, striped
  edges, steel fins) can follow them; the shape is new. The Ballista 4's multi launcher 2 is drawn by the other agent.
- **Vortex**: the memory notes an earlier Overhauled rework of the vortex (ribbed arms, platter); no HD vortex exists. New.
- No tracks, no skirts on this machine.

## What must be new

Hull (hip), one wheel, multi launcher 1, vortex claw with turntable. Budget guess: hull 2000-2400, wheel 300-400 (x6 = ~2100),
launcher 1000-1300, vortex 1000-1300, eye box and antenna ~300: inside 8000 per loadout.

## Drawings (Gemini, red race)

Templates: `vorlage-hull.png` (Studio Hd render with only the hip, antenna removed, badge painted out, green turned
yellow-orange/black), `vorlage-wheel.png`, `vorlage-launcher.png`, `vorlage-vortex.png` (six effect triangles removed).
Scripts: `nackt.py`, `nackt2.py`, `vorlage.py`, `badge.py`, `studio.sh`, `sheet.sh`, `run.sh`; temporary models `temp-*.json`, `temp2-*.json`.

| picture | prompt | verdict |
|---|---|---|
| `A.png` | hull-A.txt | close to the original, outline held in all four views, deck seat plate, louvre field; rather red-heavy (keel black, the rest mostly red) |
| `B.png` | hull-B.txt | rejected: outline lost (horns became blocks, side view cut off and turned into a tracked vehicle) |
| `B2.png` | hull-B2.txt on A.png | the B: outline of A kept, more plates, bolts and seams, recessed glowing strips; still mostly red, the asked black skirt band did not come |
| `rad.png` | wheel.txt | good: round, block tread, steel ring, yellow-orange rim ring; heavy brown dust on the rubber |
| `werfer.png` | launcher.txt | close to the original incl. size; tube round and hollow; paint still a bit glossy, the mount wedge stays a flat black triangle |
| `werfer2.png` | launcher-matt.txt on werfer.png | rejected: the front face turned red in the front view only (views disagree) |
| `vortex.png` | vortex.txt | good: turntable, three ribbed arms with red/yellow caps, knot with emitter tip; lower arm stands on the turntable edge; tiny letters on the lower arm |

8 pictures, about 1.12 $ (one more call for the launcher returned no answer and is not in spend.json).
