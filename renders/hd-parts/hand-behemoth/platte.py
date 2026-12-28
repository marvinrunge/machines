"""platte.py: the shoulder drums against the hull's front without the rails: overlap and least gap over the building animation (Blender)"""
import sys, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M
for L, lim in (("4", 5.52), ("5", 6.15), ("6", 6.15)):
    m = json.load(open(f"C:/Projekte/machines/renders/hd-parts/probe-hand/CONSTRUCTOR_{L}_BEHEMOTH.json")); N = m["rig"]["nodes"]; ix = {n["name"]: i for i, n in enumerate(N)}; tri = lambda n: np.concatenate([np.array(p["positions"], float).reshape(-1, 3)[np.array(p["indices"], int)].reshape(-1, 3, 3) for p in N[ix[n]]["parts"]])
    H = tri("hip"); H = H[(H[:, :, 0].max(1) < lim)]; tree = lambda T: BVHTree.FromPolygons([Vector(v) for v in T.reshape(-1, 3)], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(T))]); B = tree(H)
    for a in ("l_arm02", "r_arm02"):
        s = next(t["samples"] for t in m["rig"]["animations"]["construct"]["tracks"] if t["node"] == ix[a]); A = tri(a); best = (9,); hit = 0
        for q in s:
            M = mat(q); T = A @ M[:3, :3].T + M[:3, 3]; hit += bool(B.overlap(tree(T)))
            for v in T.reshape(-1, 3): d = B.find_nearest(Vector(v))[3]; best = min(best, (d, *v.round(2)))
        print("RESULT", L, a, "moments touching", hit, "of", len(s), "least gap", [round(float(x), 3) for x in best])
