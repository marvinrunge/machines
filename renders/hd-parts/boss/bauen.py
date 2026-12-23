"""The Boss 1 put together, red: the pieces of backen.py and rotor.py on the old rig, the eye box of the Commander 4 carried over
before (carry_piece.py). python bauen.py LIGHT|METAL   (Blender's Python: numpy)"""
import json, math, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; W = R + "renders/hd-parts/boss/"; KIND = sys.argv[1]
SNOUT = .30
ID = f"ADMINISTRATOR_1_BOSS_T_WASP_{KIND}_STING"
load = lambda p: json.load(open(C + p + "/models/red/" + ID + ".json"))
m = load("built"); orig = json.load(open(C + "remake/models/red/" + ID + ".json")); N = m["rig"]["nodes"]; O = orig["rig"]["nodes"]
i_of = {n["name"]: i for i, n in enumerate(N)}


def M(v):
    q = np.eye(4); q[:3, 0], q[:3, 1], q[:3, 2], q[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]; return q


def world(i): p = N[i]["parent"]; return (world(p) if 0 <= p < len(N) and p != i else np.eye(4)) @ M(N[i]["transform"])
def winding():
    p = next(p for p in O[i_of["body"]]["parts"] if p.get("normals")); t = np.array(p["positions"], float).reshape(-1, 3, 3); n = np.array(p["normals"], float).reshape(-1, 3, 3).mean(1)
    return np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * n).sum(1).mean())
WANT = winding()


def part(P, Nn, U, tex, energy=None):
    P, Nn, U = P.reshape(-1, 3, 3).copy(), Nn.reshape(-1, 3, 3).copy(), U.reshape(-1, 3, 2).copy()
    s = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * Nn.mean(1)).sum(1)); f = s != WANT
    for a in (P, Nn, U): a[f] = a[f][:, [0, 2, 1]]
    d = f"meshy/textures/administrator-1-boss-{tex}/"; maps = {k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}
    out = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()],
           "normals": [round(float(v), 4) for v in Nn.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if energy: maps["emission"] = d + "emission.png"; out["emissionEnergy"] = energy
    return out


def piece(n): z = np.load(W + n + ".npz"); return z["p"], z["n"], z["uv"]


def pick(a, keep): return tuple(v.reshape(-1, 3, v.shape[1])[keep].reshape(-1, v.shape[1]) for v in a)
FLIP = np.array([1, -1, 1.])
hip = world(i_of["body"])[:3, 3]  # the torso is baked about the body's own place
# --- torso, each triangle to the original's nearest segment
T = piece("rumpf")
# the drawn snout block stops short, square to the eye box's own axis: the box sits on it and shows its eyes
fp = world(i_of["fplat"]); d = fp[:3, 0]; d = d / np.linalg.norm(d); over = np.maximum((T[0] + hip - fp[:3, 3]) @ d + SNOUT, 0) * (T[0][:, 0] > 2.2); T[0][:] -= over[:, None] * d
mid = T[0].reshape(-1, 3, 3).mean(1); names = ["body", "head", "ab", "tail"]; cloud = []; own = []
for j, k in enumerate(names):
    for p in O[i_of[k]]["parts"]:
        t = np.array(p["positions"], float).reshape(-1, 3, 3); g = np.concatenate([t[:, 0] * (1 - u - v) + t[:, 1] * u + t[:, 2] * v for u in np.linspace(0, 1, 7) for v in np.linspace(0, 1, 7) if u + v < 1.01])
        cloud.append(g + world(i_of[k])[:3, 3] - hip); own += [j] * len(g)
cloud = np.concatenate(cloud); own = np.array(own); lab = np.array([own[((q - cloud) ** 2).sum(1).argmin()] for q in mid])
key = {}; weld = np.array([key.setdefault(tuple(v), len(key)) for v in T[0].round(3)]).reshape(-1, 3); by = {}
for t, tri in enumerate(weld):
    for v in tri: by.setdefault(v, []).append(t)
for _ in range(6):
    new = lab.copy()
    for t, tri in enumerate(weld):
        a = np.bincount(lab[[u for v in tri for u in by[v]]], minlength=4); new[t] = a.argmax()
    lab = new
lab[np.abs(mid[:, 1]) > 1.95] = 0  # the arm stubs stay with the body
for j, k in enumerate(names):
    q = pick(T, lab == j); o = world(i_of[k])[:3, 3] - hip; N[i_of[k]]["parts"] = [part(q[0] - o, q[1], q[2], "torso", 4.0)]
N[i_of["hip"]]["parts"] = []
# --- engines; the left one is the right one's mirror image
E = piece("triebwerk"); N[i_of["r_wing"]]["parts"] = [part(*E, "engine")]; N[i_of["l_wing"]]["parts"] = [part(E[0] * FLIP, E[1] * FLIP, E[2], "engine")]
# --- fans, turning the way that pushes the air down
F = np.load(W + "rotor.npz"); fp, fn, fu = F["p"], F["n"], F["uv"].copy(); fu[:, 1] = 1 - fu[:, 1]; RADIUS, DEEP = float(sys.argv[2]), float(sys.argv[3])
for k in ("r_fan", "l_fan"):
    s = next(c for c in m["rig"]["idle"] if c["node"] == i_of[k])["samples"]; a = [math.atan2(v[1], v[0]) for v in s[:2]]; turn = np.sign(math.sin(a[1] - a[0])); g = np.array([1, turn, 1.])
    N[i_of[k]]["parts"] = [part(fp * RADIUS * g + [0, 0, DEEP], fn * g, fu, "rotor")]; print(k, "turns", turn)
# --- antenna blades: the original's lines with thickness, on the body so that they do not tilt with the engines
A = [t for p in O[i_of["r_wing"]]["parts"] for t in np.array(p["positions"], float).reshape(-1, 3, 3) if t[:, 2].max() > 3]
t = max(A, key=lambda t: np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0]))); foot = t[t[:, 2].argmin()]; top = sorted([v for v in t if v is not foot and not np.allclose(v, foot)], key=lambda v: v[1])
print("blade", t.round(2).tolist()); off = np.array(N[i_of["r_wing"]]["transform"][9:12])
inner, outer = (v + off for v in top[:2]) if len(top) >= 2 else (None, None); foot = foot + off
foot = foot + (foot - (inner + outer) / 2) * .06; w = np.array([0, .07, 0]); X = np.array([1, 0, 0.])
S = [(foot - w, foot + w), (inner, outer)]; UVQ = [((.1, .99), (.9, .99)), ((.01, .01), (.99, .01))]; V = []; U = []
th = (.05, .035); pt = lambda j, k, s: S[j][k] + X * th[j] * s
def quad(p, u):
    for a in ((0, 1, 2), (0, 2, 3)): V.extend(p[b] for b in a); U.extend(u[b] for b in a)
u = lambda j, k: UVQ[j][k]
quad([pt(0, 0, 1), pt(0, 1, 1), pt(1, 1, 1), pt(1, 0, 1)], [u(0, 0), u(0, 1), u(1, 1), u(1, 0)]); quad([pt(0, 0, -1), pt(0, 1, -1), pt(1, 1, -1), pt(1, 0, -1)], [u(0, 0), u(0, 1), u(1, 1), u(1, 0)])
for k in (0, 1): quad([pt(0, k, 1), pt(1, k, 1), pt(1, k, -1), pt(0, k, -1)], [u(0, k), u(1, k), u(1, k), u(0, k)])
quad([pt(1, 0, 1), pt(1, 1, 1), pt(1, 1, -1), pt(1, 0, -1)], [u(1, 0), u(1, 1), u(1, 1), u(1, 0)])
V = np.array(V); U = np.array(U); f = V.reshape(-1, 3, 3); n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); c = V.mean(0)
n *= np.sign(((f.mean(1) - c) * n).sum(1))[:, None]; n = np.repeat(n, 3, 0)
N[i_of["body"]]["parts"] += [part(V, n, U, "blade"), part(V * FLIP, n * FLIP, U, "blade")]
# --- sting
if KIND == "LIGHT": 
    # the chamber's floor lay inside the tail: a glowing floor of its own just before it
    f = .03; w = .44; q = np.array([[f, -w, -w], [f, w, -w], [f, w, w], [f, -w, -w], [f, w, w], [f, -w, w]]); uv = np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1.]])
    N[i_of["recoil"]]["parts"] = [part(*piece("licht"), "light-sting", 2.4), part(q, np.tile([1., 0, 0], (6, 1)), uv, "core", 2.6)]
else:
    S = piece("metall"); x = S[0].reshape(-1, 3, 3).mean(1)[:, 0]; o = np.array(N[i_of["recoil"]]["transform"][9:12]); gun, rec = pick(S, x < .33), pick(S, x >= .33)
    N[i_of["gun"]]["parts"] = [part(*gun, "metal-sting")]; N[i_of["recoil"]]["parts"] = [part(rec[0] - o, rec[1], rec[2], "metal-sting")]
for k in ("gun", "recoil", "body", "head", "ab", "tail", "r_wing", "l_wing", "r_fan", "l_fan"): N[i_of[k]]["spinners"] = []
# the box keeps the Boss's own pair of eyes, on the carried box's screen
lit = lambda p: sum(p.get("emissive", [0])[:3]) > 0 and sum(p.get("diffuse", [1])[:3]) == 0
F_ = N[i_of["fplat"]]; own = [dict(p) for p in O[i_of["fplat"]]["parts"] if lit(p)]; old = [p for p in F_["parts"] if lit(p)]; xs = lambda p: np.array(p["positions"], float).reshape(-1, 3)
for p in own: v = xs(p); v[:, 0] += xs(old[0])[:, 0].max() - v[:, 0].max(); p["positions"] = [round(float(q), 5) for q in v.ravel()]
print("eyes", xs(own[0]).min(0).round(2), xs(own[0]).max(0).round(2), "were", xs(old[0]).min(0).round(2), xs(old[0]).max(0).round(2)); F_["parts"] = own + [p for p in F_["parts"] if not lit(p)]
F_["spinners"] = []; m["spinners"] = []
json.dump(m, open(C + "built/models/red/" + ID + ".json", "w"), separators=(",", ":"))
print("triangles", {n["name"]: sum(len(p["positions"]) // 9 for p in n["parts"]) for n in N if n["parts"]}, sum(len(p["positions"]) // 9 for n in N for p in n["parts"]))
