"""ecken.py <ID> <texture> : every triangle group of one texture by its corners, coarse"""
import json, sys, numpy as np
d = json.load(open(f"C:/Projekte/machines/classic/built/models/red/{sys.argv[1]}.json")); n = next(n for n in d["rig"]["nodes"] if n["name"] == "interior")
for q in n["parts"]:
    t = q["texture"].split("/")[-1].split(".")[0]
    if t != sys.argv[2]: continue
    p = np.array(q["positions"]).reshape(-1, 3)[np.array(q["indices"])].reshape(-1, 3, 3)
    for a in p:
        A = np.linalg.norm(np.cross(a[1] - a[0], a[2] - a[0])) / 2
        if A > float(sys.argv[3]): print(round(A, 1), [tuple(float(v) for v in c) for c in a.round(1)])
