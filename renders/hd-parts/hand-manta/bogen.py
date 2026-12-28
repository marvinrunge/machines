"""Free arc of every mount, from probe-hand/AGGRESSOR_7_MANTA.json: from where the barrel's axis starts, turned all round in 5 degree steps, the lowest pitch at which a shot clears the machine's own hull and its other default weapons (a pencil of rays as wide as the barrels)."""
import json, sys, numpy as np
D = "C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0, D + "hand-manta"); import gestell as G
m = json.load(open(D + "probe-hand/AGGRESSOR_7_MANTA.json", encoding="utf8")); N = m["rig"]["nodes"]


def world(i):
    t = np.array(N[i]["transform"]); R, p = t[:9].reshape(3, 3).T, t[9:]
    if N[i]["parent"] < 0: return R, p
    a, b = world(N[i]["parent"]); return a @ R, a @ p + b


def under(i, name):
    while i >= 0:
        if N[i]["name"] == name: return True
        i = N[i]["parent"]
    return False


T = {}
for i, n in enumerate(N):
    if i and n["parts"]: R, p = world(i); T[i] = np.concatenate([(np.array(q["positions"]).reshape(-1, 3)[q["indices"]] @ R.T + p).reshape(-1, 3, 3) for q in n["parts"]])
ix = {n["name"]: i for i, n in enumerate(N)}


def hit(o, d, tri):
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-9; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = o - tri[:, 0]; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ d); t = f * (e2 * q).sum(1); return bool((ok & (u > 0) & (v > 0) & (u + v < 1) & (t > .05)).any())


for name, pivot, wide, tall in (("l_gun", (0, 0, 0), .29, .29), ("r_gun", (0, 0, 0), .29, .29), ("auto1", (0, 0, G.LIFT["werfer"] + .10), .62, .30), ("auto2", (0, 0, G.LIFT["werfer"] + .10), .62, .30), ("auto3", (0, 0, G.LIFT["turm"][2]), .20, .07)):
    R, p = world(ix[name]); o = p + np.array(pivot); tri = np.concatenate([t for i, t in T.items() if not under(i, name)]); hull = np.concatenate([t for i, t in T.items() if not under(i, name) and not under(i, "auto1") and not under(i, "auto2") and not under(i, "auto3") and not under(i, "l_gun") and not under(i, "r_gun")]); res = {}
    for label, tr in (("hull", hull), ("all", tri)):
        low = []
        for yaw in range(-180, 180, 5):
            y = np.radians(yaw); best = 90
            for pitch in range(-40, 91, 4):
                e = np.radians(pitch); d = np.array([np.cos(e) * np.cos(y), np.cos(e) * np.sin(y), np.sin(e)]); s = np.array([-np.sin(y), np.cos(y), 0]); u = np.cross(d, s); u = u if u[2] > 0 else -u
                if not any(hit(o + s * a * wide + u * b * tall, d, tr) for a, b in ((0, 0), (1, -1), (-1, -1), (0, -1))): best = pitch; break
            low.append(best)
        res[label] = low
    print(name, "at", (p - world(ix["hip"])[1] + G.HIP).round(2).tolist(), "in the head's axes", list(G.MOUNTS[name]))
    for label, low in res.items():
        a = np.array(low); y = np.arange(-180, 180, 5); print("  ", label, "level shot free:", round((a <= 0).mean() * 360), "deg of 360; blocked at", [int(v) for v in y[a > 0]][:40], "| lowest pitch forwards", low[36], "right", low[54], "back", low[0], "left", low[18])
