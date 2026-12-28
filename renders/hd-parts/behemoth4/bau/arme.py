"""Behemoth 4: the Builder 3's finished HD arms and claws on the Behemoth's arm nodes (as probe.py found), written into the built
export. Upper arm (Builder arm01) to arm02, forearm (Builder arm02) to arm03, each fitted from end to end of the original segment;
the claws ride with the forearm's fit and are stretched along their length so their tips reach the original's.
    python arme.py <built.json>      (Blender's Python: numpy)"""
import json, sys
import numpy as np
C = "C:/Projekte/machines/classic/"; ID = "CONSTRUCTOR_4_BEHEMOTH"; J = sys.argv[1]
m = json.load(open(J)); o = json.load(open(C + f"remake/models/red/{ID}.json")); b = json.load(open(C + "built/models/red/CONSTRUCTOR_3_BUILDER.json"))


def idx(M): return {n["name"]: n for n in M["rig"]["nodes"]}


def world(M):
    W = []
    for n in M["rig"]["nodes"]:
        t = np.array(n["transform"]).reshape(4, 3); R, x = t[:3].T, t[3]; p = n["parent"]
        if p >= 0: R, x = W[p][0] @ R, W[p][0] @ x + W[p][1]
        W.append((R, x))
    return {n["name"]: w for n, w in zip(M["rig"]["nodes"], W)}


N, O, E = idx(m), idx(o), idx(b); Wn, We = world(o), world(b)
def pts(n, W): return np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in n["parts"]]) @ W[0].T + W[1]
def frame(d, up=np.array([0, 0, 1.])):
    x = d / np.linalg.norm(d); y = np.cross(up, x); y /= np.linalg.norm(y); return np.stack([x, y, np.cross(x, y)], 1)


def ends(q, f=.12):
    x = q[:, 0]; lo, hi = x.min(), x.max(); L = hi - lo; a = q[x < lo + f * L]; c = q[x > hi - f * L]
    return (a.min(0) + a.max(0)) / 2, (c.min(0) + c.max(0)) / 2


def put(src, W_, tgt, k, R, A, P0, stretch=None):
    TW = Wn[tgt]; res = []
    for p in E[src]["parts"]:
        p = json.loads(json.dumps(p)); v = np.array(p["positions"]).reshape(-1, 3) @ W_[0].T + W_[1]; nn = np.array(p["normals"]).reshape(-1, 3) @ W_[0].T
        v = ((v - A) * k) @ R.T + P0; nn = nn @ R.T
        if stretch is not None:  # along the gripping direction, about the claw's own pivot
            piv, d, s = stretch; t = (v - piv) @ d; v = v + np.outer(t * (s - 1), d)
            nn = nn - np.outer((nn @ d) * (1 - 1 / s), d)
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        p["positions"] = ((v - TW[1]) @ TW[0]).round(5).ravel().tolist(); p["normals"] = (nn @ TW[0]).round(4).ravel().tolist(); res.append(p)
    N[tgt]["parts"] = res


SHOULDER = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
for s in "rl":
    for tgt, src, last in ((s + "_arm02", s + "_arm01", False), (s + "_arm03", s + "_arm02", True)):
        q = pts(E[src], We[src]); A, B = ends(q)
        orig = pts(O[tgt], Wn[tgt]); P0, P1 = ends(orig, .15)
        if not last: P0 = P0 + np.array([SHOULDER, 0, 0])
        k = np.linalg.norm(P1 - P0) / np.linalg.norm(B - A); R = frame(P1 - P0) @ frame(B - A).T
        put(src, We[src], tgt, k, R, A, P0)
        new = pts(N[tgt], Wn[tgt]); print(tgt, "scale", round(k, 3), "old box", np.ptp(orig, 0).round(2), "new", np.ptp(new, 0).round(2), "x", new[:, 0].min().round(2), new[:, 0].max().round(2))
        if last:  # one stretch for both halves, so the tips of the pair reach the original's farthest tip
            cl = (s + "_clawT", s + "_clawB"); want = max(pts(O[c], Wn[c])[:, 0].max() for c in cl); d = (P1 - P0) / np.linalg.norm(P1 - P0); st = []
            for c in cl:
                put(c, We[c], c, k, R, A, P0); now = pts(N[c], Wn[c]); piv = Wn[c][1]; st.append(((want - piv[0]) / d[0]) / ((now - piv) @ d).max())
            st = float(np.mean(st))
            for c in cl: put(c, We[c], c, k, R, A, P0, (Wn[c][1], d, st)); print(c, "stretch", round(st, 3), "tip", pts(N[c], Wn[c])[:, 0].max().round(2), "original", want.round(2))
json.dump(m, open(J, "w"), separators=(",", ":"))
