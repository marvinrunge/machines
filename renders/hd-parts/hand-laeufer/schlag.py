"""schlag.py: the walker's own keys where the Gorilla's do not fit his narrow build: the elbows, the hips' height in the walk, and the two punches (user round five: a plain straight punch instead of the blow on the ground).
punchA strikes with the right hand, punchB is the same with the left; the length (3.2 s, 65 samples) and the moment of the hit (Blast.PunchLanding, 42/25 = 1.68 s, sample 33.6) stay the Gorilla's."""
import copy, json
import numpy as np
from formen import KAPPE, OBERARM, RUMPF, pchip
from gelenke import HOCH, SRC, VORN, M4, world
# the punch by samples of .05 s, for the striking side: how it turns back, steps with the other foot, strikes at 33.6, holds and comes back
PUNCH = dict(
    vor=[(0, 0), (14, -.34), (22, -.30), (27, .25), (33, 1.0), (38, 1.05), (43, .85), (50, .12), (56, 0), (64, 0)],      # the hips, forward
    dreh=[(0, 0), (12, -20), (22, -34), (26, -30), (33, 36), (38, 38), (44, 24), (54, 0), (64, 0)],      # the torso; above 0 the striking shoulder is in front
    neig=[(0, 0), (14, -3), (24, -2), (33, 13), (38, 14), (46, 7), (56, 0), (64, 0)],      # its lean forward
    arm=[(0, 0), (12, -22), (23, -40), (27, -26), (33, 71), (38, 72), (44, 42), (56, 0), (64, 0)], beug=[(0, 38), (12, 46), (24, 52), (28, 46), (33, 6), (38, 6), (45, 42), (54, 38), (64, 38)],      # the striking arm: the whole swing at the shoulder, the whole bend at the elbow (its armour allows 54)
    arm2=[(0, 0), (12, 22), (24, 34), (33, -26), (38, -28), (46, -12), (56, 0), (64, 0)], beug2=[(0, 40), (24, 50), (33, 50), (38, 50), (48, 44), (64, 40)],
    fuss=[(0, 0), (14, 0), (20, .7), (26, 2.1), (31, 2.9), (44, 2.9), (49, 1.9), (54, .55), (58, 0), (64, 0)], hub=[(0, 0), (14, 0), (18, .22), (23, .42), (28, .25), (31, 0), (44, 0), (48, .30), (53, .26), (58, 0), (64, 0)])      # the other foot: its way forward and its lift


def dreh(a, b):
    """the shortest turn from direction a to b"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def um(ax, w): ax = ax / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(w) * K + (1 - np.cos(w)) * K @ K


def beuge(b): return b if b < 48 else 48 + (b - 48) * .15      # the elbow bends no further than its armour allows


def rein(s, M): s[:9] = [round(float(x), 6) for x in M[:3, :3].T.ravel()]


def tiefe(w, s, breit=False, toe=None):
    """the lowest corner of a foot, with the toe where it is given"""
    g = np.array([[x, y, -3.24] for x in ((-1.84, 1.6) if breit else (-1.2, 1.2)) for y in ((-1.44, 1.22) if breit else (-1.1, 1.1))]); g[:, 1] *= 1 if s == "r" else -1; z = (g @ w[:3, :3].T + w[:3, 3])[:, 2].min()
    if toe is not None: g = np.array([(.70, .32, .05), (.70, -.32, .05), (.16, .6, .05), (.16, -.6, .05)]); z = min(z, (g @ toe[:3, :3].T + toe[:3, 3])[:, 2].min())
    return float(z)


def eigen(R):
    N = R["nodes"]; I = {}; [I.setdefault(n["name"], i) for i, n in enumerate(N)]
    W = lambda R, a, f: world(R["nodes"], {t["node"]: t["samples"][min(f, len(t["samples"]) - 1)] for t in R["animations"][a]["tracks"]})
    for a in R["animations"]:
        for t in R["animations"][a]["tracks"]:
            if N[t["node"]]["name"][2:] != "arm02": continue
            for s in t["samples"]:
                m = M4(s); v = -m[:3, 2]; b = np.degrees(np.arccos(np.clip(-v[2], -1, 1)))
                if b > 48: h = np.array([v[0], v[1], 0]); h /= np.linalg.norm(h); c = np.radians(beuge(b)); m[:3, :3] = dreh(v, h * np.sin(c) - np.array([0, 0, np.cos(c)])) @ m[:3, :3]; rein(s, m)
    # the longer thighs would lift him off the ground in mid stride: the hips sink by the foot's height, evened out over several frames so that they swing as calmly as the Gorilla's; the cycles still join
    i, d = I["hip_old"], {}
    for a, q in R["animations"].items():
        T = {t["node"]: t["samples"] for t in q["tracks"]}; n = max(map(len, T.values()))
        if i in T: d[a] = np.array([-min(tiefe(w_[I[s + "_shin"]], s, toe=w_[I[s + "_toe"]]) for w_ in [W(R, a, f)] for s in "rl") - .02 for f in range(n)])
    k = np.hanning(15)[1:-1]; k /= k.sum(); m = 6; g = d["walk"][:-1]; null = np.zeros(m)
    for a, x in d.items():
        n = len(x); l, r = {"walk": (g[-m:], g[1:m + 1]), "startWalking": (null, g[1:m + 1]), "stopWalking": (g[-m:], null)}.get(a, (null, null))
        y = np.convolve(np.r_[l, x, r], k, "valid"); u = np.arange(n)
        if a != "walk": y *= np.clip((u if a != "stopWalking" else u + 6) / 6, 0, 1) * np.clip(((n - 1 - u) if a != "startWalking" else u * 0 + 6) / 6, 0, 1)
        T = {t["node"]: t["samples"] for t in R["animations"][a]["tracks"]}
        if len(T[i]) < n: T[i] += [list(T[i][-1]) for _ in range(n - len(T[i]))]
        for f in range(n): w = W(R, a, f); e = np.linalg.solve(w[N[i]["parent"]][:3, :3], [0, 0, y[f]]); T[i][f][9:12] = [round(float(p + v), 6) for p, v in zip(T[i][f][9:12], e)]
    for a, g in (("punchA", 1), ("punchB", -1)): R["animations"][a]["tracks"] = punch(R, I, W(R, "rest", 0), {t["node"]: t["samples"][0] for t in R["animations"]["rest"]["tracks"]}, g)


def punch(R, I, w0, T0, g):
    """the keys of one punch, from the rest cycle's first pose and back to it; g = 1 strikes right, -1 left. Both soles stay flat: the hips' height and roll follow from where the two knees stand"""
    N = R["nodes"]; n = 65; voll = pchip([0, 10, 50, 64], [0, 1, 1, 0], np.arange(n)); K = {k: pchip(*zip(*v), np.arange(n)) for k, v in PUNCH.items()}; s, o = ("r_", "l_") if g > 0 else ("l_", "r_"); loc = lambda i: M4(T0.get(i, N[i]["transform"])); rad = np.radians
    ry = lambda q: np.array([[np.cos(q), 0, np.sin(q)], [0, 1, 0], [-np.sin(q), 0, np.cos(q)]]); rz = lambda q: np.array([[np.cos(q), np.sin(q) * g, 0], [-np.sin(q) * g, np.cos(q), 0], [0, 0, 1]]); rx = lambda q: np.array([[1, 0, 0], [0, np.cos(q), -np.sin(q)], [0, np.sin(q), np.cos(q)]])
    hip, ha = I["hip_old"], I["head"]; H0 = w0[hip]; joint = {k: loc(I[k + "thigh"])[:3, 3] for k in (s, o)}; leg = {k: np.linalg.norm(loc(I[k + "shin"])[:3, 3]) for k in (s, o)}; out = {i: [] for i in [hip, I["waist"], ha] + [I[k + q] for k in (s, o) for q in ("thigh", "shin", "arm01", "arm02")]}; z, r = H0[2, 3], 0.
    for f in range(n):
        k = {q: float(v[f]) for q, v in K.items()}; knee = {s: w0[I[s + "shin"]][:3, 3], o: w0[I[o + "shin"]][:3, 3] + [k["fuss"], 0, k["hub"]]}; yaw = rz(rad(k["dreh"] * .28))
        def H(z, r): M = np.eye(4); M[:3, :3] = rx(r) @ yaw @ H0[:3, :3]; M[:3, 3] = [H0[0, 3] + k["vor"], H0[1, 3], z]; return M
        def err(z, r): M = H(z, r); return np.array([np.linalg.norm(knee[q] - (M[:3, :3] @ joint[q] + M[:3, 3])) - leg[q] for q in (s, o)])
        for _ in range(30): e = err(z, r); J = np.stack([(err(z + 1e-4, r) - e) / 1e-4, (err(z, r + 1e-4) - e) / 1e-4], 1); d = np.linalg.solve(J, -e); z += np.clip(d[0], -.1, .1); r += np.clip(d[1], -.05, .05)
        assert np.abs(err(z, r)).max() < 1e-4, (f, z, r); M = H(z, r); put = lambda i, m: out[i].append([round(float(x), 6) for x in [*m[:3, :3].T.ravel(), *m[:3, 3]]]); put(hip, np.linalg.inv(w0[N[hip]["parent"]]) @ M); wa = M @ loc(I["waist"]); put(I["waist"], loc(I["waist"]))
        t = wa @ loc(ha); t[:3, :3] = rz(rad(k["dreh"])) @ ry(rad(k["neig"])) @ w0[ha][:3, :3]; put(ha, np.linalg.inv(wa) @ t)
        for q in (s, o):
            i, j = I[q + "thigh"], I[q + "shin"]; th = M @ loc(i); th[:3, :3] = dreh(w0[j][:3, 3] - w0[i][:3, 3], knee[q] - th[:3, 3]) @ w0[i][:3, :3]; sh = w0[j].copy(); sh[:3, 3] = knee[q]; put(i, np.linalg.inv(M) @ th); m = np.linalg.inv(th) @ sh; m[:3, 3] = loc(j)[:3, 3]; put(j, m)
            for nm, a in (("arm01", -k["arm" if q == s else "arm2"]), ("arm02", -k["beug" if q == s else "beug2"])):
                m = loc(I[q + nm])
                a = (a + np.degrees(np.arctan2(-m[0, 2], m[2, 2]))) * voll[f]      # whole angles, from the rest pose's own and back to them
                m[:3, :3] = ry(rad(a)) @ m[:3, :3]
                put(I[q + nm], m)
    return [{"node": i, "samples": v} for i, v in sorted(out.items())] + [{"node": I[q + "hand"], "samples": [list(T0.get(I[q + "hand"], N[I[q + "hand"]]["transform"])) for _ in range(n)]} for q in (s, o)]


if __name__ == "__main__":
    from gelenke import narrow
    b = json.load(open(SRC, encoding="utf8"))["rig"]; narrow(b); eigen(b); I = {}; [I.setdefault(n["name"], i) for i, n in enumerate(b["nodes"])]
    for a in b["animations"]:
        o = []; prev = None; j = 0
        for f in range(max(len(t["samples"]) for t in b["animations"][a]["tracks"])):
            S = {t["node"]: M4(t["samples"][min(f, len(t["samples"]) - 1)]) for t in b["animations"][a]["tracks"]}; w = world(b["nodes"], {t["node"]: t["samples"][min(f, len(t["samples"]) - 1)] for t in b["animations"][a]["tracks"]}); o.append([tiefe(w[I[s + "_shin"]], s, toe=w[I[s + "_toe"]]) for s in "rl"])
            if prev: j = max(j, max((np.degrees(np.arccos(np.clip((np.trace(S[k][:3, :3].T @ prev[k][:3, :3]) - 1) / 2, -1, 1))), f, b["nodes"][k]["name"]) for k in S if "fng" not in b["nodes"][k]["name"]), key=lambda x: x[0] if x else 0) if j else max((np.degrees(np.arccos(np.clip((np.trace(S[k][:3, :3].T @ prev[k][:3, :3]) - 1) / 2, -1, 1))), f, b["nodes"][k]["name"]) for k in S if "fng" not in b["nodes"][k]["name"])
            prev = S
        o = np.array(o); print(a, "lowest r/l", o.min(0).round(2), o.argmin(0), "lower foot at its highest", o.min(1).max().round(2), "fastest turn in a frame", j)
