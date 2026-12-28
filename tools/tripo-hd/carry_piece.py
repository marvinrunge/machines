"""Carries finished HD pieces from one built machine to a sibling (user 2026-12-20: "bei Knight 5 die Düsenkästen
wiederverwenden und die Plasmakanonen auch"). For each named node, the source's built parts (new mesh, flaps, glow,
everything) are laid from the box of the source original's node onto the box of the target original's node, in
the nodes' own space, each axis on its own: a sibling's pod that is shorter gets the pod shorter, one that sits
further out gets it further out. Changes made to the source after fitting (squashed tubes, a smaller pod) come along,
since they are measured against the same original box. Nodes of the same name (three "recoil" nodes) are paired in
order; a target with more of them takes the first again. Emblem plates of the original are left out of the boxes. The target's built export starts from its Overhauled
one if missing; the target's own parts in those nodes are replaced. Normals are scaled with the inverse, so they stay
true. Then flat_parts.py, race_built.py.
    python carry_piece.py <classic> <source id> <target id> <node>[,<node>...] [--roll]     (Blender's Python: numpy)
A node written <source name>=<target name> goes to a node of another name; --roll turns the piece a quarter about its long
axis (x) first (the Knight 5's multi launcher lies on its side, the Knight 4's stands)."""
import json, os, re, shutil, sys
import numpy as np

ROLL = "--roll" in sys.argv
if ROLL:
    sys.argv.remove("--roll")
classic, src_id, dst_id, names = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(",")
EMBLEM = re.compile(r"(logo\d(_b)?|gnt2l\d_b|bal4l\d_b|ksymb_b)\.bmp$")
load = lambda *p: json.load(open(os.path.join(classic, *p)))
built = os.path.join(classic, "built", "models", "red", dst_id + ".json")
if not os.path.exists(built):
    shutil.copyfile(os.path.join(classic, "remake", "models", "red", dst_id + ".json"), built)
    print("built export started from the Overhauled one")
src, dst = load("built", "models", "red", src_id + ".json"), json.load(open(built))
src_o, dst_o = load("remake", "models", "red", src_id + ".json"), load("remake", "models", "red", dst_id + ".json")


def box(node):
    pts = [np.array(p["positions"]).reshape(-1, 3) for p in node["parts"] if not EMBLEM.search(p.get("texture") or "")]
    P = np.concatenate(pts)
    return P.min(0), P.max(0)


def of_name(model, name):
    return [k for k, n in enumerate(model["rig"]["nodes"]) if n["name"] == name]


def rolled(P):
    return P[:, [0, 2, 1]] * (1, -1, 1) if ROLL else P   # a turn, not a mirror: y' = -z, z' = y


for pair in names:
    name, _, to = pair.partition("=")
    to = to or name
    # a target with more such nodes than the source (the Knight 5's third cannon) takes the source's first again
    s_nodes, d_nodes = of_name(src, name), of_name(dst, to)
    s_orig, d_orig = of_name(src_o, name), of_name(dst_o, to)
    s_nodes += [s_nodes[0]] * (len(d_nodes) - len(s_nodes))
    s_orig += [s_orig[0]] * (len(d_orig) - len(s_orig))
    for si, di, so, do in zip(s_nodes, d_nodes, s_orig, d_orig):
        (s0, s1), (d0, d1) = box(src_o["rig"]["nodes"][so]), box(dst_o["rig"]["nodes"][do])
        s0, s1 = (lambda c: (c.min(0), c.max(0)))(rolled(np.array([s0, s1])))
        scale = (d1 - d0) / np.maximum(s1 - s0, 1e-6)
        parts = []
        for p in src["rig"]["nodes"][si]["parts"]:
            q = dict(p)
            P = rolled(np.array(p["positions"]).reshape(-1, 3))
            q["positions"] = [round(float(v), 5) for v in (d0 + (P - s0) * scale).ravel()]
            if p.get("normals"):
                N = rolled(np.array(p["normals"]).reshape(-1, 3)) / scale
                N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
                q["normals"] = [round(float(v), 4) for v in N.ravel()]
            parts.append(q)
        dst["rig"]["nodes"][di]["parts"] = parts
        print(f"{name} #{si} -> #{di}: {len(parts)} parts, scales {np.round(scale, 3).tolist()}")
for piece, entry in src.get("meshy", {}).get("pieces", {}).items():  # where the maps came from, for later refits
    if piece in names or any(n in names for n in entry.get("shared with", [])):
        dst.setdefault("meshy", {}).setdefault("pieces", {})[piece] = dict(entry, carried_from=src_id)
json.dump(dst, open(built, "w"), separators=(",", ":"))
