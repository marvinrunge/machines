"""Behemoth 5 with the Builder 3's finished left arm scaled onto both arms (a test of reuse), and empty eye box, tracks and skirts if asked.
    python arme-probe.py <out.json> [nackt]"""
import json, sys, numpy as np
C = "C:/Projekte/machines/classic/"
m = json.load(open(C + "remake/models/red/CONSTRUCTOR_5_BEHEMOTH.json")); b = json.load(open(C + "built/models/red/CONSTRUCTOR_3_BUILDER.json"))
N = {n["name"]: n for n in m["rig"]["nodes"]}; E = {n["name"]: n for n in b["rig"]["nodes"]}
box = lambda n: (lambda P: (P.min(0), P.max(0)))(np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in n["parts"]]))
S = 2.3
for s in "lr":
    for new, old, nxt, onxt in (("arm02", "arm01", "arm03", "arm02"), ("arm03", "arm02", "clawT", "clawT"), ("clawT", "clawT", None, None), ("clawB", "clawB", None, None)):
        n, e = N[s + "_" + new], E["l_" + old]; a, z = box(n); c, d = box(e)
        sx = N[f"{s}_{nxt}"]["transform"][9] / E["l_" + onxt]["transform"][9] if nxt else S
        k = np.array([sx, S, S]); o = (a + z) / 2 - (c + d) / 2 * k; o[0] = 0
        if not nxt: o[2] = 0
        print(s, new, "scale", k.round(2), "box", ((d - c) * k).round(2), "old box", (z - a).round(2))
        n["parts"] = [dict(p, positions=(np.array(p["positions"]).reshape(-1, 3) * k + o).round(5).ravel().tolist()) for p in e["parts"]]
json.dump(m, open(sys.argv[1], "w"))
