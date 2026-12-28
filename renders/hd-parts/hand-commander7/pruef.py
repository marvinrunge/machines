"""pruef.py <json>...   (numpy alone) the Commander 7's room: the gap between arms, weapons and the skirt at any turn; per mount the triangles of the hull a weapon's edges pass through, and the free arc of a line of fire while the weapon swings on its mount"""
import json, sys, numpy as np
K = 1.45; rnd = np.random.default_rng(1)


def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M


def hits(T, o, d, far=np.inf):      # Moeller-Trumbore, every ray against every triangle: distance of the first hit and its triangle
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; best, who = np.full(len(o), np.inf), np.full(len(o), -1); far = np.broadcast_to(far, len(o))
    for i in range(len(o)):
        p = np.cross(d[i], e2); D = (e1 * p).sum(1); ok = abs(D) > 1e-9; q = np.where(ok, 1 / np.where(ok, D, 1), 0); s = o[i] - T[:, 0]; u = (s * p).sum(1) * q; r = np.cross(s, e1); v = (r @ d[i]) * q; t = (e2 * r).sum(1) * q
        h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6) & (t < far[i]); best[i], who[i] = (t[h].min(), np.flatnonzero(h)[t[h].argmin()]) if h.any() else (np.inf, -1)
    return best, who


for f in sys.argv[1:]:
    N = json.load(open(f, encoding="utf8"))["rig"]["nodes"]; name = {n["name"]: i for i, n in enumerate(N)}; up = name["body"]; W = lambda i: mat(N[i]["transform"]) if N[i]["parent"] < 0 else W(N[i]["parent"]) @ mat(N[i]["transform"]); inv = np.linalg.inv(W(up)); under = lambda i, a: i == a or (N[i]["parent"] >= 0 and under(N[i]["parent"], a))
    def tri(ids):
        o = [np.zeros((0, 3))]
        for i in ids:
            M = inv @ W(i)
            for p in N[i]["parts"]: o.append(np.array(p["positions"], float).reshape(-1, 3)[np.array(p["indices"], int)] @ M[:3, :3].T + M[:3, 3])
        return np.concatenate(o).reshape(-1, 3, 3)
    print("==", f.split("/")[-1]); guns = {g: tri([i for i in range(len(N)) if under(i, name[g])]) for g in ("l_gun", "r_gun", "auto1", "auto2", "auto3")}; hull = tri([i for i in range(len(N)) if under(i, up) and not any(under(i, name[g]) for g in guns)])
    g = rnd.dirichlet((.6, .6, .6), 40); S = lambda T: np.einsum("kj,njd->nkd", g, T).reshape(-1, 3); r = lambda P: np.hypot(P[:, 0], P[:, 1]); hip = S(tri([name["hip"]])); B = S(np.concatenate([hull, *guns.values()])); B = B[r(B) > 2.45]; z = [a for a in np.arange(-7, 1, .1) if (abs(B[:, 2] - a) < .1).any() and (abs(hip[:, 2] - a) < .1).any()]
    print("  gap to the skirt at any turn", round(min(r(B[abs(B[:, 2] - a) < .1]).min() - r(hip[abs(hip[:, 2] - a) < .1]).max() for a in z), 2), "m")
    for q, T in guns.items():
        if not len(T): continue
        E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); d = E[:, 1] - E[:, 0]; L = np.linalg.norm(d, axis=1); ok = L > .01; t, w = hits(hull, E[ok, 0], d[ok] / L[ok, None], L[ok]); c = (hull[w[w >= 0]].mean(1) / K); others = np.concatenate([x for h, x in guns.items() if h != q]); x = (hits(others, E[ok, 0], d[ok] / L[ok, None], L[ok])[1] >= 0).sum() if len(others) else 0
        ce = (inv @ W(name[q]))[:3, 3]; m = T.reshape(-1, 3); m = m[m[:, 0] > m[:, 0].max() - .3].mean(0); A = np.radians(np.arange(-180, 180, 5)); R = np.array([[[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]] for a in A]); free = np.isinf(hits(hull, ce + R @ (m - ce), R @ np.array([1., 0, 0]))[0])
        arc = lambda s: next((a for a in range(0, 180, 5) if not free[(36 + s * a // 5) % 72]), 180); print(f"  {q}: through the hull {len(c)}", *((c.min(0).round(2), c.max(0).round(2)) if len(c) else ()), "| other weapons", x, "| muzzle", (m / K).round(2), "| free towards +y (machine's right)", arc(1), "towards -y (left)", arc(-1))
