"""Where the launchers of the Colossus cut into its hull, head, skirts and belts: at rest, turned about their own up axis and pitched (degrees); beside it the least distance to the body. blender -b -P schnitt.py"""
import json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
N = json.load(open("C:/Projekte/machines/renders/hd-parts/probe-hand/AGGRESSOR_5_BALLISTA_LRT_MULTI_LAUNCHER2_X3.json", encoding="utf8")); PT = N.get("parts"); N = N["rig"]["nodes"]


def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M


def world(i): p = N[i]["parent"]; return world(p) @ mat(N[i]["transform"]) if p >= 0 else mat(N[i]["transform"])


def mesh(i):
    P, F, k = [], [], 0
    for p in N[i]["parts"]: q = np.array(p["positions"]).reshape(-1, 3); P.append(q); F.append(np.array(p["indices"]).reshape(-1, 3) + k); k += len(q)
    return np.concatenate(P), np.concatenate(F)


def tree(P, F, M): Q = P @ M[:3, :3].T + M[:3, 3]; return BVHTree.FromPolygons([Vector(p) for p in Q], [tuple(map(int, f)) for f in F]), Q


def rot(ax, d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); M = np.eye(4); a, b = {"z": (0, 1), "y": (2, 0)}[ax]; M[a, a] = M[b, b] = c; M[a, b] = -s; M[b, a] = s; return M


body = {(n["name"], i): tree(*mesh(i), world(i)) for i, n in enumerate(N) if n["parts"] and not n["name"].startswith("mult") and n["name"] != "agb4.cdf"}
for i, n in enumerate(N):
    if not (n["parts"] and n["name"].startswith("mult")): continue
    P, F = mesh(i); print("RESULT", n["name"], "under", N[n["parent"]]["name"], "at", world(i)[:3, 3].round(2))
    for ax, L in (("z", (0, -40, -20, 20, 40, 90, 180) if "1" in n["name"] else (0, -30, -15, 15, 30)), ("y", (-30, -15, 15))):
        for d in L:
            T, Q = tree(P, F, world(i) @ rot(ax, d)); far = np.linalg.norm(P, axis=1) > 1.3      # without the foot of the mount
            print("RESULT  ", ax, d, {k[0]: len(T.overlap(b)) for k, (b, _) in body.items() if T.overlap(b)}, "nearest", round(min(b.find_nearest(Vector(q))[3] for q in Q[far][::3] for b, _ in body.values()), 2))
