"""Behemoth 5: the Builder 3's finished HD arm on both arms (bestand.md, arme-probe.py), in the built export.
The Builder's left arm (at -y) goes onto the Behemoth's r_ arm (also at -y), and mirrored in y onto the l_ arm (at +y): the
names are swapped between the two machines. Each piece laid from the box of its Builder node onto the box of the
Behemoth's original node, about 2.3 times, joints on the Behemoth's own pivots; the claws widened to CLAW_WIDE times the
scaled Builder blade (the original's broad claws).        python arme.py <built.json>     (Blender's Python: numpy)"""
import json, sys, numpy as np
C = "C:/Projekte/machines/classic/"; J = sys.argv[1]
m = json.load(open(J)); o = json.load(open(C + "remake/models/red/CONSTRUCTOR_5_BEHEMOTH.json"))
b = json.load(open(C + "built/models/red/CONSTRUCTOR_3_BUILDER.json"))
N = {n["name"]: n for n in m["rig"]["nodes"]}; O = {n["name"]: n for n in o["rig"]["nodes"]}; E = {n["name"]: n for n in b["rig"]["nodes"]}
S, CLAW_WIDE = 2.3, 3.0
pts = lambda parts: np.concatenate([np.array(p["positions"], float).reshape(-1, 3) for p in parts])
for s in "lr":
    mir = np.array([1, -1 if s == "l" else 1, 1.])
    for new, old, nxt, onxt in (("arm02", "arm01", "arm03", "arm02"), ("arm03", "arm02", "clawT", "clawT"), ("clawT", "clawT", None, None), ("clawB", "clawB", None, None)):
        e = E["l_" + old]; a, z = pts(O[s + "_" + new]["parts"]).min(0), pts(O[s + "_" + new]["parts"]).max(0)
        src = pts(e["parts"]) * mir; c, d = src.min(0), src.max(0)
        sx = O[f"{s}_{nxt}"]["transform"][9] / E["l_" + onxt]["transform"][9] if nxt else S
        k = np.array([sx, S * (CLAW_WIDE if not nxt else 1), S]); off = (a + z) / 2 - (c + d) / 2 * k; off[0] = 0
        if not nxt: off[2] = 0
        parts = []
        for p in e["parts"]:
            P = np.array(p["positions"], float).reshape(-1, 3) * mir * k + off
            Nn = np.array(p["normals"], float).reshape(-1, 3) * mir / k; Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
            U = np.array(p["uvs"], float).reshape(-1, 2) if p.get("uvs") else None
            if s == "l":  # mirrored: each triangle's corners the other way round
                P = P.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3); Nn = Nn.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)
                if U is not None: U = U.reshape(-1, 3, 2)[:, ::-1].reshape(-1, 2)
            q = dict(p, positions=P.round(5).ravel().tolist(), normals=Nn.round(5).ravel().tolist())
            if U is not None: q["uvs"] = U.round(6).ravel().tolist()
            q["indices"] = list(range(len(P)))
            parts.append(q)
        N[s + "_" + new]["parts"] = parts
        print(s, new, "scale", k.round(2), "box", ((d - c) * k).round(2), "original", (z - a).round(2))
json.dump(m, open(J, "w"), separators=(",", ":"))
