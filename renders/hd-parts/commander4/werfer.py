# The Commander 4's launcher: the Knight 4's without its tail fins, brought to the Commander's size, and with the six
# tubes at the back too, as the original has them (the front plate s rings laid mirrored on the plain black back panel).
import json, copy, numpy as np
M = "C:/Projekte/machines/classic/%s/models/red/%s.json"
K, C = "AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2", "ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2"
L = lambda s, i: json.load(open(M % (s, i)))
kr, kb, cr, m = L("remake", K), L("built", K), L("remake", C), L("built", C)
pts = lambda n: np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in n["parts"]])
def comps(P, I):
    par = list(range(len(P)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    seen = {}
    for i, p in enumerate(P.round(3)): par[f(i)] = f(seen.setdefault(tuple(p), i))
    for t in I: par[f(t[0])] = f(t[1]); par[f(t[1])] = f(t[2])
    return np.array([f(i) for i in range(len(P))])
for c, k in ((9, 8), (10, 9)):
    p = copy.deepcopy(kb["rig"]["nodes"][k]["parts"][0]); a = pts(kr["rig"]["nodes"][k]); a = a[a[:, 0] >= -1.31]; b = pts(cr["rig"]["nodes"][c])
    P = np.array(p["positions"]).reshape(-1, 3); I = np.array(p["indices"]).reshape(-1, 3); N = np.array(p["normals"]).reshape(-1, 3); U = np.array(p["uvs"]).reshape(-1, 2)
    g = comps(P, I); far = {q for q in set(g) if P[g == q][:, 0].min() < -1.5}; I = I[[g[t[0]] not in far for t in I]]
    T, TN, TU = P[I], N[I], U[I]; mid = T.mean(1); g_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(g_, axis=1); gn = g_ / np.maximum(ar, 1e-9)[:, None]
    sgn = np.sign((gn * TN.mean(1)).sum(1).mean())
    face = lambda s: (gn[:, 0] * sgn * s > .95) & (ar > .02) & (np.abs(mid[:, 1]) < .7) & (np.abs(mid[:, 2]) < 1.05)
    xf, xb = np.average(T[face(1)][:, :, 0].mean(1), weights=ar[face(1)]), np.average(T[face(-1)][:, :, 0].mean(1), weights=ar[face(-1)])
    # only the tubes' rings: what stands out of the plate, their insides cut off flush with it (the back panel is black)
    inside = (np.abs(T[:, :, 1]).max(1) < .66) & (np.abs(T[:, :, 2]).max(1) < 1.0); ring = T[:, :, 0].max(1) > xf + .02
    front = inside & ring; Q = T[front].copy(); Q[:, :, 0] = np.maximum(Q[:, :, 0], xf - .004); Q[:, :, 0] = xb - (Q[:, :, 0] - xf); QN = TN[front] * (-1, 1, 1)
    print("plates at", round(xf, 3), round(xb, 3), "front faces laid behind", front.sum(), "box", Q.min((0, 1)).round(2), Q.max((0, 1)).round(2), "fins off", len(P) // 3 - len(I))
    T = np.concatenate([T, Q[:, ::-1]]); TN = np.concatenate([TN, QN[:, ::-1]]); TU = np.concatenate([TU, TU[front][:, ::-1]])
    s = (b.max(0) - b.min(0)) / (a.max(0) - a.min(0)); X = (T.reshape(-1, 3) - a.min(0)) * s + b.min(0); n = TN.reshape(-1, 3) / s; n /= np.linalg.norm(n, axis=1, keepdims=True)
    p["positions"] = X.round(5).ravel().tolist(); p["normals"] = n.round(4).ravel().tolist(); p["uvs"] = TU.reshape(-1, 2).round(6).ravel().tolist(); p["indices"] = list(range(len(X)))
    m["rig"]["nodes"][c]["parts"] = [p]
json.dump(m, open(M % ("built", C), "w"), separators=(",", ":"))
