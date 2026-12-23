"""Writes bestand.md for the three Technicians from the rigs (node table) and the findings below."""
import json, re, sys, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0, H + "labtech2")
from nackt import world
C = "C:/Projekte/machines/classic/remake/models/red/"
ARME = """## The arm set is shared by all three Technicians

- `arm`, `wrt` and `fin` are the same three meshes everywhere (16 + 16 + 32 triangles, `teile.py`, `geschwister.py`): Tech Boy 3 and Brain Box 5
  at the same size (arm and wrist cross-section 0.99 on the Brain Box), Lab Tech 2 at 0.74 to 0.75. Left and right are mirrored (y).
- One HD arm set therefore serves 8 arms: Lab Tech 2, Tech Boy 2, Brain Box 4. Its drawing is `../labtech2/arme.png` (upper arm, forearm and fork as
  three loose pieces from 50,25 / 130,20 / 90,0 / 270,0, at the Tech Boy's size).
- Only colour differs in the original: upper arm dark steel on the Tech Boy and Brain Box, red like the forearm on the Lab Tech; fork bright on the
  Lab Tech. The drawing has a dark upper arm. A red one for the Lab Tech would be a repaint.
- Local shape, left side, Tech Boy size: arm from y -0.13 to -2.09 (0.62 x 0.64 thick at the shoulder), wrist y 0.01 to -1.39 (0.43 x 0.37),
  fork y 0.25 to -1.00 (0.18 x 0.51). The pivot is the node's origin; the thick end of arm and wrist lies there, the fork overhangs its pivot by 0.25.
- The fork is ONE rigid node with two prongs; they do not open.
- No finished HD arm fits: the Builder 3's has two claw halves and thick tubular armour, a different shape. No finished node matches either.
- Budget: arm 250, wrist 200, fork 150 = 600 triangles an arm.
"""
D = {
 "labtech2": ("Lab Tech 2", "TECHNICIAN_2_LAB_TECH", "LAB_TECH", """## Wheels (not drawn: the shared HD wheel)

Four, nodes `l_w1`, `l_w2`, `r_w1`, `r_w2` under `hip`, texture whl_bt, 264 triangles each. Radius 0.46 (mesh 0.91 across; the rig's rolling radius
is 0.372), width 0.67. Centres x 0.50 / -0.61 to -0.63, y -0.84 / +0.86, z 0.46. The inner face lies at y 0.50 to 0.52, the base block's side at 0.47:
the wheel needs a hub or axle stub of about 0.05 m inwards. The drawings show a flush round disc on the side of the block; it does not sit on an axle
(x 0, the axles are at x 0.5 and -0.6), so it is decoration.

## Reuse
- Eye box: 0.41 x 0.72 x 0.40, two eyes, as Builder 3's (same width and depth). It sits on the front roof face, centre height 2.91, y -0.36 to 0.36.
- Wheels: the shared HD wheel. Arms: the shared arm set below. Rear emblem plate (bal4l1): a decal at the end.
## New
- `hip` (base block), `body` (column), `neck` (tray), `head`. All four are rigid to each other: nothing but arms and wheels moves, but keep the nodes.
  Build the column by hand as a plain cylinder (radius 0.23, z 0.90 to 2.16).
- Budget: hull 2000, column 100, eye box 90, two arms 1200, plus the wheels.
"""),
 "techboy3": ("Tech Boy 3", "TECHNICIAN_3_TECH_BOY", "TECH_BOY", """## Reuse
- Tracks: `r_trs` / `l_trs` are trks1_b, finished in HD (`aggressor-3-grunt-skirts`). The skirt is the Overseer 2's x 0.50 and the belt the Builder 3's
  x 0.55 to 0.56, both exactly. Not drawn.
- Eye box: 0.41 x 0.72 x 0.40, two eyes, as Builder 3's. It sits on the upper middle of the torso's front, z 2.74 to 3.14, y -0.36 to 0.36. The original
  face has a fold there at z 2.85; build that field as one flat face.
- Arms: the shared arm set below. They hang from the underside of the side pods (pivots y -1.08 / +1.08, z 2.36). Rear emblem plate: a decal at the end.
## New
- `body` (torso and both side pods), `hip` (neck ring, funnel and two struts that reach between the tracks). The torso does not turn against the hip
  (no upper body in the rig), but keep the two nodes.
- The torso's middle lies at y -0.03, not at 0. The two struts are paper-thin in the original and must become solid.
- Budget: torso and pods 2200, hip 700, eye box 90, two arms 1200, tracks as on the Builder.
"""),
 "brainbox5": ("Brain Box 5", "TECHNICIAN_5_BRAIN_BOX", "BRAIN_BOX", """## Reuse
- Eye box: 0.41 x 0.72 x 0.71, FOUR eyes (2 x 2), the size of the Behemoth 4 and 5's box. It sits on the front of the head, z 2.82 to 3.53, y -0.36 to
  0.36. The original face folds slightly there; build it flat.
- Arms: four of the shared arm set below, two pairs: `*_arm01` start at the top rear of the head and reach over it, `*_arm` at its lower sides.
- **The leg housings `l_hv` / `r_hv` are shared with unfinished machines**: the Spy Locator 5 has exactly the same mesh (this one is it x 1.64), the
  Resource Carrier 4 (0.33 / 0.33 / 0.41) and the Spy Locator 3 (1.33 / 1.33 / 1.64) the same with another height (`geschwister.py`). Building it once
  serves all four, so check before drawing those three.
- Rear emblem plate (bal4l1) and the side emblems (logo1): decals at the end; the outer side plates are drawn plain for them.
## New
- `body` (head with cheeks), `hip` (neck and wedge), one leg housing with its beam and toes (the other mirrored).
- The machine hovers: no walking animation, the housings do not move against the hip. No tracks, no wheels.
- The toes and the rear toe plate are paper-thin in the original and must become solid, about 0.05 m.
- Budget: head 1500, hip 300, two housings 2 x 1100, eye box 90, four arms 2400 = about 6500.
"""),
}
for d, (name, i, typ, text) in D.items():
    m = json.load(open(C + i + ".json")); T = world(m); ns = m["rig"]["nodes"]; a = m["rig"]["animations"]["research"]; mv = {ns[k["node"]]["name"] for k in a["tracks"]}
    o = [f"# {name} ({i}): inventory, 2026-12-22\n", f"Original (Overhauled) from 35,25 / 0,0 / 90,0 / 180,0 / 215,20 / 0,85: `original.png`. Studio type `{typ}`.\n",
         "## Rig (world metres in the rest pose, red, classic/remake)\n", "| node | parent | tris | size x y z | pivot | research animation |", "|---|---|---|---|---|---|"]; total = 0
    for n, (R, p) in zip(ns, T):
        P = np.concatenate([np.array(q["positions"]).reshape(-1, 3) @ R.T for q in n["parts"]]); t = sum(len(q["indices"]) // 3 for q in n["parts"]); total += t
        o.append(f"| {n['name']} | {ns[n['parent']]['name'] if n['parent'] >= 0 else '-'} | {t} | {' x '.join('%.2f' % v for v in np.ptp(P, 0))} | {' '.join('%.2f' % (v + 0) for v in p)} | {'turns' if n['name'] in mv else ''} |")
    o.append(f"\n{total} triangles. The `research` animation ({a['duration']} s) turns every arm, wrist and fork about its own pivot; nothing slides. Every one of them stays a node of its own.\n")
    o.append(text); o.append(ARME)
    open(H + d + "/bestand.md", "w", encoding="utf-8").write("\n".join(o))
