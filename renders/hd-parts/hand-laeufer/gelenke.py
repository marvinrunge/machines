"""gelenke.py: the walker's joints: the Gorilla's rig with shoulders, elbows, hands, knees, feet and weapon mounts moved sideways towards the middle (user 2026-12-24: "wesentlich schmaler").
Only y changes, and the height of hips and waist (HOCH, round two); keys that hold a moved node's own place move by the same constant.      python gelenke.py [old]   -> clearances over all cycles"""
import copy, json, sys
import numpy as np
SRC = "C:/Projekte/machines/classic/remake/models/red/AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7.json"
WORLD = dict(arm01=2.62, arm02=3.48, hand=3.92, shin=1.54, toe=1.54, gun=1.90)      # the new distance from the middle in the rest pose, the same left and right
HOCH = .40; HOEHE = dict(hip_old=HOCH, shin=0, arm01=0, arm02=-.19, r_hand=1.87, l_hand=1.62, gun=0, fplat=0); VORN = .55; VOR = dict(toe=-.49, arm01=VORN, gun=VORN)      # hips and waist stand higher by this, everything named with 0 and what hangs on it keeps its height; elbow and hands higher: shorter arms (round three); VOR: the toe further back; VORN: the torso and all on it further to the front (round four; the waist's own pivot stays over the pelvis)
M4 = lambda t: np.array([[t[0], t[3], t[6], t[9]], [t[1], t[4], t[7], t[10]], [t[2], t[5], t[8], t[11]], [0, 0, 0, 1]], float)


def world(N, T=None):
    W = []
    for i, n in enumerate(N): m = M4((T or {}).get(i, n["transform"])); W.append(W[n["parent"]] @ m if n["parent"] >= 0 else m)
    return W


def narrow(R, move=True):
    """changes the rig, returns {node: (old, new) world place}"""
    N = R["nodes"]; W0 = world(N); new = {}
    if move:
        want, up, vor = {}, {}, {}
        for i, n in enumerate(N):
            q = n["name"]; p = n["parent"]; y = W0[i][1, 3]; k_ = q[2:] if q[:2] in ("l_", "r_") else q; up[i] = HOEHE.get(q, HOEHE.get(k_, up[p] if p >= 0 else 0)); vor[i] = VOR.get(k_, vor[p] if p >= 0 else 0)
            if q[:2] in ("l_", "r_") and q[2:] in WORLD: want[i] = (-1 if q[0] == "l" else 1) * WORLD[q[2:]]
            else: want[i] = y + (want[p] - W0[p][1, 3] if p >= 0 else 0)      # children go along
        for i, n in enumerate(N):
            p = n["parent"]
            if p < 0: continue
            d = np.linalg.solve(W0[p][:3, :3], np.array([vor[i] - vor[p], (want[i] - W0[i][1, 3]) - (want[p] - W0[p][1, 3]), up[i] - up[p]]))      # in the parent's axes
            if np.abs(d).max() < 1e-6: continue
            n["transform"][9:12] = [round(float(a + b), 6) for a, b in zip(n["transform"][9:12], d)]; new[i] = d
        for a in R["animations"].values():
            for t in a["tracks"]:
                if t["node"] in new:
                    for s in t["samples"]: s[9:12] = [round(float(a_ + b_), 6) for a_, b_ in zip(s[9:12], new[t["node"]])]
    W1 = world(N); return {n["name"] + f"#{i}": (W0[i][:3, 3].round(2).tolist(), W1[i][:3, 3].round(2).tolist()) for i, n in enumerate(N) if i in new or n["name"] in ("r_thigh", "l_thigh")}


def spreizen(R, weit=.30, halb=17):
    """turning on the spot the shins pass each other: both step out by `weit` around the middle of that moment (the shins stand further in since "bündig mit dem Oberschenkel", user 2026-12-24)"""
    N = R["nodes"]
    for a, mitte in (("turnLeft", 19.5), ("turnRight", 18.5)):
        for t in R["animations"][a]["tracks"]:
            if (q := N[t["node"]]["name"])[1:] != "_shin": continue
            for f, s in enumerate(t["samples"]): s[10] = round(s[10] + (-1 if q[0] == "l" else 1) * weit * (.5 + .5 * np.cos(np.pi * min(1, abs(f - mitte) / halb))), 6)


if __name__ == "__main__":
    m = json.load(open(SRC, encoding="utf8")); R = m["rig"]; print(*narrow(R, "old" not in sys.argv).items(), sep="\n"); N = R["nodes"]; I = {}; [I.setdefault(n["name"], i) for i, n in enumerate(N)]; rest = world(N)
    g = lambda *a: np.stack(np.meshgrid(*[np.linspace(p, q, 5) for p, q in a]), -1).reshape(-1, 3)
    shin = {-1: g((-1.1, 1.0), (-.9, .9), (-3.2, -1)), 1: None}; leg = g((-1.0, .95), (-.78, .78), (-3.2, -.2)); toe = g((-.4, .9), (-.85, .85), (0, .8)); thigh = g((-.7, .7), (-.55, .62), (-2.1, -.4)); fist = g((-.45, .45), (-.35, .35), (-1.1, 0)); fore = g((-.4, .4), (-.35, .35), (-4.2, -.4)); upper = g((-.45, .45), (-.4, .4), (-2.3, 0))
    ap = lambda w, p: p @ w[:3, :3].T + w[:3, 3]
    def egg(w, p):      # in the torso's own space: below 1 inside
        q = (p - w[:3, 3]) @ w[:3, :3]; z = q[:, 2]; f = np.interp(z, [0, 1.3, 1.5, 2.4, 3.6, 4.6, 5.6, 6.2], [.55, .6, 1.0, 1.5, 1.72, 1.6, 1.1, .3]); return np.where((z < 0) | (z > 6.2), 9, np.hypot((q[:, 0] + .4) / (f * .85), q[:, 1] / f)).min()
    def gap(a, b): return np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1)).min()
    # signed sideways gap of the two shins where they overlap lengthwise
    for a, q in R["animations"].items():
        n = max(len(t["samples"]) for t in q["tracks"]); o = {k: [] for k in ("shins", "feet", "sole", "egg_l", "egg_r", "thigh_l", "thigh_r", "wide")}
        for f in range(n):
            w = world(N, {t["node"]: t["samples"][min(f, len(t["samples"]) - 1)] for t in q["tracks"]}); s = {k: ap(w[I[k + "_shin"]], leg) for k in "lr"}; t_ = {k: ap(w[I[k + "_toe"]], toe) for k in "lr"}
            o["shins"].append(gap(s["l"], s["r"])); o["feet"].append(min(gap(np.r_[s["l"][:], t_["l"]], t_["r"]), gap(s["r"], t_["l"]))); o["sole"].append(min(min(x[:, 2].min() for x in s.values()), min(x[:, 2].min() for x in t_.values())))
            for k in "lr":
                arm = np.r_[ap(w[I[k + "_hand"]], fist), ap(w[I[k + "_arm02"]], fore)]; o["egg_" + k].append(egg(w[I["head"]], arm)); o["thigh_" + k].append(min(gap(arm, ap(w[I[j + "_thigh"]], thigh)) for j in "lr"))
            o["wide"].append(max(abs(w[I[k + "_hand"]][1, 3]) for k in "lr"))
        print(a, n, {k: (round(float(min(v)), 2), int(np.argmin(v)), round(float(max(v)), 2)) for k, v in o.items()})
