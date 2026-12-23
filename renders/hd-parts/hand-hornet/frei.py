"""frei.py   how far the tilting engines (l_wing with its rotor) stay from everything else at -40..40 degrees forwards. Metres of the game's model."""
import json, sys, numpy as np
Z = "C:/Projekte/machines/renders/hd-parts/probe-hand/ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING"


def cloud(T, d=.2):      # points all over the triangles
    o = []
    for a, b, c in T:
        n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / d) + 1; u, v = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n); q = u + v <= 1.0001; u, v = u[q][:, None], v[q][:, None]; o.append(a + (b - a) * u + (c - a) * v)
    return np.concatenate(o)


def near(A, B):
    B = B[((B > A.min(0) - 1) & (B < A.max(0) + 1)).all(1)]; best = (9, None)
    if not len(B): return best
    A = A[((A > B.min(0) - 1) & (A < B.max(0) + 1)).all(1)].astype(np.float32); B = B.astype(np.float32)
    for i in range(0, len(A), 400):
        d = np.sqrt(((A[i:i + 400, None] - B[None]) ** 2).sum(-1)); j = np.unravel_index(d.argmin(), d.shape)
        if d[j] < best[0]: best = (float(d[j]), (A[i + j[0]]).round(2).tolist())
    return best


for f in ("", "_VARIANTE_A"):
    N = json.load(open(Z + f + ".json", encoding="utf8"))["rig"]["nodes"]; W = {}
    def world(i):
        if i not in W: t = np.array(N[i]["transform"], float); R, p = t[:9].reshape(3, 3), t[9:]; j = N[i]["parent"]; W[i] = (R, p) if j < 0 or j == i else (R @ world(j)[0], p @ world(j)[0] + world(j)[1])
        return W[i]
    wing = next(i for i, n in enumerate(N) if n["name"] == "l_wing"); pivot = world(wing)[1]; eng, rest = [], {}
    for i, n in enumerate(N):
        for q, p in enumerate(n["parts"]):
            T = (np.array(p["positions"]).reshape(-1, 3) @ world(i)[0] + world(i)[1])[np.array(p["indices"])].reshape(-1, 3, 3)
            if n["name"] == "adb1.cdf" or n["name"] in ("r_wing", "r_fan"): continue
            if i == wing and q == 1: continue      # the arm: a drum round the axis, it lies in its socket at every angle
            if n["name"] in ("l_wing", "l_fan"): eng.append(cloud(T))
            else: C = cloud(T); C = C[C[:, 1] < .3]; len(C) and rest.setdefault(n["name"], []).append(C)
    E = np.unique(np.concatenate(eng).round(1), axis=0) - pivot
    for w in (-40, -30, -18, 0, 10, 20, 30, 40):
        c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); P = E @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + pivot; r = sorted((*near(P, np.unique(np.concatenate(v).round(1), axis=0)), k) for k, v in rest.items())[:3]; print("A" if f else "C", w, "degrees:", [(k, round(d, 2), at) for d, at, k in r])
