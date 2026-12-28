"""The story's heavy gait (game/scripts/RigView.Gait.cs) worked out for the Harvester (after hand-thresher/pose.py): pose.py <speed> <sideways> <turn rad/s> [phase]...   (speeds in the model's own metres per second)
pose.py gang: the rig's own walk instead, any number of legs (the Widow with STUFE=6; the heavy gait takes four-legged machines only)
prints where the legs cut into pelvis, body and each other over a cycle; with phases, writes the model standing in those poses -> probe-hand/bild-hand-harvester-pose/<phase>/<id>.json"""
import json, sys, os, numpy as np
sys.argv = sys.argv[sys.argv.index("--"):]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = "C:/Projekte/machines/renders/hd-parts/"; ID = "AGGRESSOR_" + os.environ.get("STUFE", "5") + "_ASSASSIN_LR_PLASMA_RIFLE_X2"; m = json.load(open(os.environ.get("MODELL") or H + "probe-hand/" + ID + ".json")); N = m["rig"]["nodes"]


def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M


def flat(M): return [round(float(x), 6) for x in np.concatenate([M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3]])]


def rot(a, w): a = a / np.linalg.norm(a); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(w) * K + (1 - np.cos(w)) * K @ K


def axis(R): w = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)); a = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); return (a / max(1e-9, np.linalg.norm(a)), w)


REST = [mat(n["transform"]) for n in N]; ix = {n["name"]: i for i, n in enumerate(N)}


def world(L, i): p = N[i]["parent"]; return world(L, p) @ L[i] if p >= 0 else L[i]


def mesh(i):
    P, F, o = [], [], 0
    for q in N[i].get("parts") or []:
        p = np.array(q["positions"], float).reshape(-1, 3); f = np.array(q["indices"], int).reshape(-1, 3) if q.get("indices") else np.arange(len(p)).reshape(-1, 3)
        if len(f) < 3: continue
        P.append(p); F.append(f + o); o += len(p)
    return (np.concatenate(P), np.concatenate(F)) if P else None


MESH = {i: q for i in range(1, len(N)) for q in [mesh(i)] if q};
LEG = {i for i, n in enumerate(N) if n["name"][0] in "lr" and n["name"][1:3] in ("1t", "1s", "2t", "2s")}
def tree(L, i): P, F = MESH[i]; M = world(L, i); return BVHTree.FromPolygons([Vector(p) for p in P @ M[:3, :3].T + M[:3, 3]], [tuple(map(int, f)) for f in F])
def cut(L): T = {i: tree(L, i) for i in MESH}; return {(a, b): len(T[a].overlap(T[b])) for a in MESH for b in MESH if a < b and (a in LEG or b in LEG)}
R0 = cut(REST); nm = lambda a, b: N[a]["name"] + "/" + N[b]["name"]; print("touching at rest:", {nm(*q): c for q, c in R0.items() if c})
if sys.argv[1] == "gang":
    T = m["rig"]["animations"]["walk"]["tracks"]; n = max(len(t["samples"]) for t in T); hits = {}; print("walk", n, "samples")
    for f in range(0, n, max(1, n // 24)):
        L = [M.copy() for M in REST]
        for t in T: L[t["node"]] = mat(t["samples"][f % len(t["samples"])])
        for q, o in cut(L).items():
            r = R0[q]; joint = N[q[0]]["parent"] == q[1] or N[q[1]]["parent"] == q[0]
            if o > r * (2 if joint else 1):
                v = hits.setdefault(nm(*q), [r, 0, 0, 0]); v[1] += 1
                if o > v[2]: v[2], v[3] = o, f
    print("more touching than at rest {pair: [at rest, moments of 24, most, at sample]}"); [print("  ", a, b) for a, b in sorted(hits.items(), key=lambda x: -x[1][1])]; sys.exit()
W = m["rig"]["animations"]["walk"]["tracks"]; best = (None, 0); legs = []
for t in W:
    if N[t["node"]]["name"] in ("l1s", "l2s", "r1s", "r2s"):
        for s in t["samples"]:
            a, w = axis(REST[t["node"]][:3, :3].T @ mat(s)[:3, :3])
            if best[1] < w < np.pi: best = (a, w)
HINGE = best[0]; print("hinge", HINGE.round(2), "most bend", round(np.degrees(best[1])))
for n in ("l1", "l2", "r1", "r2"):
    t, s = ix[n + "t"], ix[n + "s"]; M = world(REST, s); P = mesh(s)[0]; Q = P @ M[:3, :3].T + M[:3, 3]; foot = P[Q[:, 2] <= Q[:, 2].min() + .05].mean(0); home = M[:3, :3] @ foot + M[:3, 3]; b = [0]
    for q in W:
        if q["node"] == s: b += [w * np.sign(a @ HINGE) for a, w in (axis(REST[s][:3, :3].T @ mat(x)[:3, :3]) for x in q["samples"])]
    B = np.linspace(min(b) - .35, max(b) + .35, 97); R = [np.linalg.norm(REST[t][:3, :3] @ (REST[s][:3, :3] @ rot(HINGE, w) @ foot + REST[s][:3, 3])) for w in B]
    legs.append(dict(n=n, t=t, s=s, foot=foot, home=home, at=home.copy(), frm=home.copy(), up=False, knee=0., B=B, R=np.array(R)))
mid = np.mean([l["home"] for l in legs], 0); height = world(REST, ix["hip"])[2, 3] - np.mean([l["home"][2] for l in legs])
for l in legs: l["front"], l["left"] = bool(l["home"][0] > mid[0]), bool(l["home"][1] < mid[1]); l["ph"] = {(False, True): 0, (True, True): .25, (False, False): .5, (True, False): .75}[l["front"], l["left"]]
sp, side, tr = map(float, sys.argv[1:4]); want = [float(x) for x in sys.argv[4:]]; Ve = np.array([sp, side, 0]); Sw = .22; reach = max(np.hypot(*l["home"][:2]) for l in legs); pace = np.linalg.norm(Ve) + abs(tr) * reach
stride = 1.3 * height; cyc = float(np.clip(stride / (pace * .78), .8, 4.2)); quick = np.clip((cyc - 2.1) / (.8 - 2.1), 0, 1); lift = (.38 + (.2 - .38) * quick) * height; far = .9 * height
print("hip height", round(height, 2), "cycle", round(cyc, 2), "s, lift", round(lift, 2)); phase = 0; dt = cyc / 200; lean = np.zeros(3); sag = roll = pitch = 0; kn = []; hits = {}
for k in range(601):
    tu = rot(np.array([0, 0, 1.]), -tr * dt)
    for l in legs:
        if not l["up"]:
            l["at"] = tu @ (l["at"] - Ve * dt); off = l["at"] - l["home"]; off[2] = 0; n = np.linalg.norm(off)
            if n > far: z = l["at"][2]; l["at"] = l["home"] + off / n * far; l["at"][2] = z
    phase = (phase + dt / cyc) % 1
    for l in legs:
        o = (phase - l["ph"]) % 1; up = o < Sw
        if up and not l["up"]: l["frm"] = l["at"].copy()
        d = Ve + tr * np.array([-l["home"][1], l["home"][0], 0]); land = l["home"] + d * (cyc * .78 / 2); q = min(1.6 * height / 2, far); e = land - l["home"]; n = np.linalg.norm(e)
        if n > q: land = l["home"] + e / n * q
        if up:
            u = o / Sw; x = np.clip((u - .08) / .54, 0, 1); x = x * x * (3 - 2 * x); h = 1 - (1 - u / .3) ** 2 if u < .3 else 1 + .06 * np.sin((u - .3) / .32 * np.pi) if u < .62 else 1 - ((u - .62) / .38) ** 2.6
            l["at"] = l["frm"] * (1 - x) + land * x + np.array([0, 0, lift * h]); l["at"][2] = max(l["at"][2], l["home"][2])
        elif l["up"]: l["at"] = land.copy(); l["at"][2] = l["home"][2]; w = 1 if l["front"] else .6; sag = max(sag, .03 * height * w); roll = 1.5 * w * (-1 if l["left"] else 1)
        l["up"] = up
    st = [l["home"] for l in legs if not l["up"]]; le = (np.mean(st, 0) - mid) * .35; le[2] = 0; lean = lean + (le - lean) * (1 - np.exp(-dt * 5)); U = lambda f: max([(l["at"][2] - l["home"][2]) / height for l in legs if l["up"] and l["front"] == f] + [0])
    pitch += (np.radians(6) * (U(True) - .6 * U(False)) - pitch) * (1 - np.exp(-dt * 8)); mv = lambda v, s: np.sign(v) * max(0, abs(v) - s); sag = mv(sag, dt * .03 * height * 2.5); roll = mv(roll, dt * 1.5 * 2.5)
    L = [M.copy() for M in REST]; h = ix["hip"]; tilt = rot(np.array([0, 1., 0]), -pitch) @ rot(np.array([1., 0, 0]), np.radians(roll)); L[h][:3, :3] = tilt @ REST[h][:3, :3]; L[h][:3, 3] = REST[h][:3, 3] + np.array([lean[0], lean[1], -sag]); Hw = np.linalg.inv(world(L, h))
    for l in legs:
        w = Hw[:3, :3] @ l["at"] + Hw[:3, 3] - REST[l["t"]][:3, 3]; D = np.linalg.norm(w); a = l["R"] - D; c = [i for i in range(96) if a[i] * a[i + 1] <= 0]
        if c: l["knee"] = min((l["B"][i] + (l["B"][i + 1] - l["B"][i]) * a[i] / (a[i] - a[i + 1]) for i in c), key=lambda x: abs(x - l["knee"]))
        else: l["knee"] = l["B"][np.argmin(abs(a))]
        S = REST[l["s"]].copy(); S[:3, :3] = S[:3, :3] @ rot(HINGE, l["knee"]); L[l["s"]] = S; has = REST[l["t"]][:3, :3] @ (S[:3, :3] @ l["foot"] + S[:3, 3]); a, b = has / np.linalg.norm(has), w / D; x = np.cross(a, b); n = np.linalg.norm(x); T_ = REST[l["t"]].copy()
        if n > 1e-7: T_[:3, :3] = rot(x, np.arctan2(n, a @ b)) @ T_[:3, :3]
        L[l["t"]] = T_; kn.append(l["knee"])
    if k >= 200 and k % 10 == 0:
        for q, o in cut(L).items():
            r = R0[q]; joint = N[q[0]]["parent"] == q[1] or N[q[1]]["parent"] == q[0]
            if o > r * (2 if joint else 1):
                v = hits.setdefault(nm(*q), [r, 0, 0, 0]); v[1] += 1
                if o > v[2]: v[2], v[3] = o, round(phase, 2)
    for p in want:
        if k >= 400 and abs(phase - p) < .0026:
            keep = [n["transform"] for n in N]; an = m["rig"]["animations"]; m["rig"]["animations"] = {}
            for i, M in enumerate(L): N[i]["transform"] = flat(M)
            d = H + f"probe-hand/bild-hand-harvester-pose/{p}/"; os.makedirs(d, exist_ok=True); json.dump(m, open(d + ID + ".json", "w")); m["rig"]["animations"] = an
            for n, t in zip(N, keep): n["transform"] = t
print("knee bend", np.degrees([min(kn), max(kn)]).round(), "\nmore touching than at rest {pair: [at rest, moments of 41, most, at phase]}")
for a, b in sorted(hits.items(), key=lambda x: -x[1][1]): print("  ", a, b)
