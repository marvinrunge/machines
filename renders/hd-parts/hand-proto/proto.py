"""The two old Grunts from their pieces to trial models. The rig of classic/wired is carried over untouched; nothing of the game is written.
  proto.py bau=<1024|2048>[:<piece>,..]  ao  lack[=<age>][:<piece>,..]  setzen        steps in this order, pieces: zwei vier kette
setzen writes renders/hd-parts/probe-hand/AGGRESSOR_1_GRUNT_PROTO.json and _QUAD.json, and beside this file log/mit-<two|quad>.json: the same with the hand-built bolter on r_gun, for pictures only"""
import sys, os, json, copy, subprocess, numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-proto/"; Z = H + "probe-hand/"; sys.path.insert(0, H + "rad"); from schwer import run
BL = ["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "--factory-startup", "--python-exit-code", "1", "-P"]; rd = lambda f: json.load(open(f, encoding="utf8")); node = lambda m, n: next(q for q in m["rig"]["nodes"] if q["name"] == n)
TEX = {"zwei": ("grunt-proto-two-hand", .32), "vier": ("grunt-proto-quad-hand", .34), "kette": ("grunt-proto-skirt-hand", .25)}; AGE = "1"
IDS = {"two": "AGGRESSOR_1_GRUNT_PROTO", "quad": "AGGRESSOR_1_GRUNT_PROTO_QUAD"}; PIECE = {"two": "zwei", "quad": "vier"}
G3, KN, BO = (rd(C + f"built/models/red/{i}.json") for i in ("AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", "AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2", "AGGRESSOR_1_GRUNT_R_BOLTER"))
xs = lambda p: np.array(p["positions"], float).reshape(-1, 3); put = lambda p, v: p.update(positions=[round(float(q), 5) for q in v.ravel()])


def tell(log, *w):
    for l in open(log, encoding="utf8", errors="replace"):
        if any(x in l for x in w): print("   ", l.strip()[:240])


def step(cmd, log):
    c = run(cmd, D + "log/" + log); tell(D + "log/" + log, "RESULT tri", "RESULT panel", "RESULT weit", "RESULT lack", *(("Error", ", line ") if c else ())); print(log, "ok" if c == 0 else f"FAILED {c}", flush=True)
    if c: sys.exit(1)


def winding(m):
    t = next(p for n in m["rig"]["nodes"] for p in n["parts"] if p.get("maps")); P, K = xs(t)[np.array(t["indices"])].reshape(-1, 3, 3), np.array(t["normals"], float).reshape(-1, 3)[np.array(t["indices"])].reshape(-1, 3, 3).mean(1)
    return np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K).sum(1).mean())


def piece(folder, group, want, flip=False, scale=(1, 1, 1), move=(0, 0, 0), glow=True):
    """a built group as a part of a model (einbau.py's part)"""
    z = np.load(D + f"{folder}/bau/{group}.npz"); f = np.array([1, -1 if flip else 1, 1.]); s = np.array(scale, float); P, K, U = z["p"] * f * s + np.array(move) * f, z["n"] * f / s, z["uv"]; K = K / np.linalg.norm(K, axis=1, keepdims=True)
    P, K, U = P.reshape(-1, 3, 3), K.reshape(-1, 3, 3).copy(), U.reshape(-1, 3, 2).copy(); w = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.mean(1)).sum(1)) != want
    for a in (P, K, U): a[w] = a[w][:, [0, 2, 1]]
    d = f"meshy/textures/{TEX[folder][0]}/"; maps = {**{q: d + q + ".jpg" for q in ("albedo", "orm", "normal")}, **{q: d + q + ".png" for q in ("lack", "maske", "fest")}}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in K.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = 1.6
    return o


def box(which, old):
    """the hand-built machines' eye box with solid antennae, round the machine's own eyes"""
    eyes = [p for p in old if sum(p["emissive"][:3]) > 0]; g = [copy.deepcopy(p) for p in node(G3, "fplat")["parts"] if sum(p["emissive"][:3]) == 0]
    if which == "two": return eyes + g
    fins = next(p for p in g if p.get("fins")); v = xs(fins); T = v.reshape(-1, 3, 3); right = np.repeat(T.mean(1)[:, 1] > 0, 3)      # the four eyes' antennae stand further apart and higher, where the old ones turned
    for side, y in ((right, .335), (~right, -.349)): c = (v[side, 1].min() + v[side, 1].max()) / 2; v[side, 1] = y + (v[side, 1] - c) * 1.15; v[side, 2] = v[side, 2].min() + (v[side, 2] - v[side, 2].min()) * 1.33 + .02
    put(fins, v); return eyes + [copy.deepcopy(p) for p in node(KN, "fplat")["parts"] if sum(p["emissive"][:3]) == 0] + [fins]


def model(which, arm=True):
    m = rd(C + f"wired/models/red/{IDS[which]}.json"); want = winding(m); N = lambda n: node(m, n); hull = PIECE[which]
    N("hip")["parts"] = [piece(hull, "hull", want)] + ([piece(hull, "arm", want, glow=False)] if arm and which == "two" else []); f = N("fplat"); f["parts"] = box(which, f["parts"]); f["spinners"] = []; m["spinners"] = []
    ay = np.mean([abs(N(s + "_trx")["transform"][10]) for s in "rl"]); ax = np.mean([N(s + "_trx")["transform"][9] for s in "rl"]); belt = node(G3, "r_trx")["parts"][0]; g = xs(belt); lo, hi = g.min(0), g.max(0)
    size = np.mean([np.ptp(np.concatenate([xs(p) for p in N(s + "_trx")["parts"]]), axis=0) for s in "rl"], axis=0); z0 = np.concatenate([xs(p) for p in N("r_trx")["parts"]])[:, 2].min(); sc = size / (hi - lo)
    for s, sg in (("r", 1), ("l", -1)):      # the nodes stand 5 cm to one side on the two-eyed one; the pieces are laid so that both tracks are equally far from the middle
        t = N(s + "_trx")["transform"]; off = np.array([ax - t[9], sg * ay - t[10], 0]); b = copy.deepcopy(belt); v = (g - (lo + hi) / 2) * sc; v[:, 2] += z0 + size[2] / 2; put(b, v + off); N(s + "_trx")["parts"] = [b]
        q = (1, 1, 1) if which == "two" else (size[0] / 2.57, size[1] / 1.09, size[2] / .88); N(s + "_trs")["parts"] = [piece("kette", "skirt", want, flip=sg < 0, scale=q, move=(off[0], sg * off[1], 0 if which == "two" else z0 + size[2] / 2 - .02 * q[2]), glow=False)]
    m["rig"]["tracks"]["repeatsPerMeter"] = round(G3["rig"]["tracks"]["repeatsPerMeter"] / sc[0], 4); m["upgrade"] = {"recipe": "renders/hd-parts/hand-proto/proto.py", "variant": which}
    return m


def save(m, f):
    json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":")); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-600:])
    q = rd(f); return {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in q["rig"]["nodes"]}


def armed(m):
    m = copy.deepcopy(m); r = BO["rig"]["nodes"]; gun = next(n for n in r if n["name"] == "bltr.cdf"); ps = [copy.deepcopy(gun)]; k = len(m["rig"]["nodes"]); at = next(i for i, n in enumerate(m["rig"]["nodes"]) if n["name"] == "r_gun"); ps[0]["parent"] = at; ps[0]["transform"] = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; m["rig"]["nodes"] += ps; return m


for w in sys.argv[1:]:
    k, _, v = w.partition("="); v, _, only = v.partition(":")
    if ":" in k: k, _, only = k.partition(":")
    only = only.split(",") if only else list(TEX)
    if k == "bau":
        for t in only: os.makedirs(D + t + "/bau", exist_ok=True); step(BL + [D + t + "/modell.py", "--", v or "1024"], f"bau-{t}.log")
        subprocess.run([sys.executable, H + "rad/rein.py", *["hand-proto/" + t for t in only]])
    elif k == "ao":
        for which in IDS: save(model(which, arm=False), D + f"log/ao-{which}.json")
        step(BL + [H + "rad/weit_ao.py", "--", D + "log/ao-two.json", "1.1", "hand-proto/zwei:grunt-proto-two-hand=hip", "hand-proto/kette:grunt-proto-skirt-hand=r_trs"], "ao-two.log"); step(BL + [H + "rad/weit_ao.py", "--", D + "log/ao-quad.json", "1.1", "hand-proto/vier:grunt-proto-quad-hand=hip"], "ao-quad.log")
    elif k == "lack":
        for t in only:
            u = TEX[t][1]; b = D + t + "/bau"; json.dump({"textur": TEX[t][0], "mass": u, "toene": {}}, open(b + "/lack.json", "w"))
            step([BL[0], "-b", b + "/szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", b, f"{u * .17:.3f}", f"{u * 1.05:.3f}"], f"karten-{t}.log"); step(BL + [H + "rad/lackiere.py", "--", "hand-proto/" + t, "zutaten", "age=" + (v or AGE)], f"lack-{t}.log")
    elif k == "setzen":
        for which, i in IDS.items():
            m = model(which); c = save(m, Z + i + ".json"); print(i, "triangles", sum(c.values()), c); save(armed(m), D + f"log/mit-{which}.json")
    else: sys.exit("unknown step " + w)
