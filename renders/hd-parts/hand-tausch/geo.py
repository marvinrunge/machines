"""Helpers for tausch.py: parts of the exports moved, cut, sorted into connected pieces. Plain Python."""
import copy, json, numpy as np
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; Z = H + "probe-hand/"; B = R + "classic/built/models/red/"
load = lambda f: json.load(open(f, encoding="utf8")); D = {}


def donor(ID, node, k=0, tex=""):
    """the parts of a node of a hand-built trial machine, copied"""
    if ID not in D: D[ID] = load(Z + ID + ".json")
    return [copy.deepcopy(p) for p in [n for n in D[ID]["rig"]["nodes"] if n["name"] == node][k]["parts"] if tex in p["maps"]["albedo"]]


arr = lambda p, k, w: np.array(p[k], float).reshape(-1, w)[np.array(p["indices"])]
box = lambda parts: (lambda q: (q.min(0), q.max(0)))(np.concatenate([arr(p, "positions", 3) for p in parts]))


def put(p, P, K, U): p.update(positions=P.round(5).ravel().tolist(), normals=K.round(4).ravel().tolist(), uvs=U.round(6).ravel().tolist(), indices=list(range(len(P)))); return p


def move(parts, M=1., t=(0, 0, 0)):
    """points as rows times M (a number: uniform) plus t; a mirroring winds the triangles the other way round"""
    M = np.eye(3) * M if np.isscalar(M) else np.array(M, float); o = []
    for p in parts:
        P, K, U = arr(p, "positions", 3) @ M + np.array(t), arr(p, "normals", 3) @ np.linalg.inv(M).T, arr(p, "uvs", 2); K /= np.maximum(np.linalg.norm(K, axis=1, keepdims=True), 1e-9)
        if np.linalg.det(M) < 0: P, K, U = (a.reshape(-1, 3, a.shape[1])[:, [0, 2, 1]].reshape(-1, a.shape[1]) for a in (P, K, U))
        o.append(put(dict(p), P, K, U))
    return o


def clip(p, axis, at, side, only=None, cap=False):
    """keeps what lies on side (1: above, -1: below) of the plane; only: mask of the triangles the plane may touch; cap closes a convex cut"""
    A = np.hstack([arr(p, k, w) for k, w in (("positions", 3), ("normals", 3), ("uvs", 2))]).reshape(-1, 3, 8); o = []; edge = []
    for i, t in enumerate(A):
        if only is not None and not only[i]: o.append(t); continue
        q = []
        for j in range(3):
            a, b = t[j], t[(j + 1) % 3]; da, db = (a[axis] - at) * side, (b[axis] - at) * side
            if da >= 0: q.append(a)
            if da * db < 0: q.append(a + (b - a) * da / (da - db)); edge.append(q[-1])
        o += [np.array([q[0], q[j], q[j + 1]]) for j in range(1, len(q) - 1)]
    A = np.array(o); face = lambda t: np.sign((np.cross(t[:, 1, :3] - t[:, 0, :3], t[:, 2, :3] - t[:, 0, :3]) * t[:, :, 3:6].mean(1)).sum(1))
    if cap and edge:
        E = np.array(edge); c = E.mean(0); u, v = [a for a in range(3) if a != axis]; E = E[np.argsort(np.arctan2(E[:, v] - c[v], E[:, u] - c[u]))]; N = np.zeros(3); N[axis] = -side; F = []
        for a, b in zip(E, np.roll(E, -1, 0)):
            if np.linalg.norm(a[:3] - b[:3]) > 1e-4: t = np.array([c, a, b]); t[:, 3:6] = N; t[:, 6:] = E[0][6:]; F.append(t)
        F = np.array(F); f = face(F) != np.sign(face(A).mean()); F[f] = F[f][:, [0, 2, 1]]; A = np.concatenate([A, F])
    A = A.reshape(-1, 8); return put(dict(p), A[:, :3], A[:, 3:6], A[:, 6:])


def pieces(p):
    """which connected piece each triangle belongs to, and the triangles' corners"""
    P = arr(p, "positions", 3); _, i = np.unique(P.round(4), axis=0, return_inverse=True); i = i.reshape(-1, 3); r = np.arange(i.max() + 1)
    def f(a):
        while r[a] != a: r[a] = r[r[a]]; a = r[a]
        return a
    for a, b, c in i: r[f(b)] = f(a); r[f(c)] = f(a)
    return np.array([f(a) for a in i[:, 0]]), P.reshape(-1, 3, 3)
