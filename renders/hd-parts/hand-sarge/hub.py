"""How far each weapon is lifted from its mount: the shift between the shown weapon and the muzzle point (which stays at the mount), for the top of the Titan; and what lies under the Colossus' tilted side mounts."""
import json
H = "C:/Projekte/machines/renders/hd-parts/probe-hand/"
def load(m): return json.load(open(H + m + ".json"))["rig"]["nodes"]
def mul(t, p): return [sum(t[3 * j + i] * p[j] for j in range(3)) + t[9 + i] for i in range(3)]
def up(N, i, p, stop=-1):
    while i != stop and i >= 0: p = mul(N[i]["transform"], p); i = N[i]["parent"]
    return p
def tris(N, i, stop=-1):
    for q in N[i]["parts"]:
        P, I = q["positions"], q["indices"]
        for t in range(0, len(I), 3): yield [up(N, i, P[3 * v:3 * v + 3], stop) for v in I[t:t + 3]]
def ray(T, o, d):       # farthest hit along d from o (either way)
    best = None
    for a, b, c in T:
        e = [b[i] - a[i] for i in range(3)]; f = [c[i] - a[i] for i in range(3)]; h = [d[1] * f[2] - d[2] * f[1], d[2] * f[0] - d[0] * f[2], d[0] * f[1] - d[1] * f[0]]; k = sum(e[i] * h[i] for i in range(3))
        if abs(k) < 1e-9: continue
        s = [o[i] - a[i] for i in range(3)]; u = sum(s[i] * h[i] for i in range(3)) / k; q = [s[1] * e[2] - s[2] * e[1], s[2] * e[0] - s[0] * e[2], s[0] * e[1] - s[1] * e[0]]; v = sum(d[i] * q[i] for i in range(3)) / k
        if u < -1e-6 or v < -1e-6 or u + v > 1.000001: continue
        w = sum(f[i] * q[i] for i in range(3)) / k; best = w if best is None else max(best, w)
    return best
def under(N, i):        # nodes hanging below i, itself too
    r = [i]; [r.append(k) for k in range(len(N)) if N[k]["parent"] in r and k not in r]; return r
W = {"ML2": ("AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2", "l_gun"), "ML7": ("AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7", "l_gun"), "PC2": ("AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3", "gun"), "HB2": ("AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2", "l_gun"), "BOLTER": ("AGGRESSOR_2_GRUNT_L_BOLTER", "l_gun")}
low = {}
for w, (m, g) in W.items():
    N = load(m); i = [k for k, n in enumerate(N) if n["name"] == g][-1]; Z = [p[2] for k in under(N, i) if "shoulder" not in N[k]["name"] for t in tris(N, k, i) for p in t]; low[w] = min(Z); print(w, "lowest point under its mount %.2f, highest %.2f" % (min(Z), max(Z)))
for m, gs in (("CONSTRUCTOR_6_BEHEMOTH", ["gun"]), ("AGGRESSOR_5_BALLISTA_LRT_MULTI_LAUNCHER2_X3", ["l_gun", "r_gun", "gun"])):
    N = load(m); T = [t for i, n in enumerate(N) if n["name"] in ("hip", "body") for t in tris(N, i)]
    for g in gs:
        i = [k for k, n in enumerate(N) if n["name"] == g][-1]; o = up(N, i, [0, 0, 0]); d = [a - b for a, b in zip(up(N, i, [0, 0, 1]), o)]; s = ray(T, o, d); own = [p[2] for k in under(N, i) for t in tris(N, k, i) for p in t]
        print(m[:28], g, "place", [round(x, 2) for x in o], "skin along the mount's up %.2f" % s if s is not None else "no skin", "own weapon from %.2f" % min(own) if own else "own mount empty", {w: round(s - .15 - l, 2) for w, l in low.items()} if s is not None else "")
