"""lampen.py -- [ID ...]: the lamps of the HD interiors as lights of their own (user 2026-12-24: "weniger Ambient Light in den Gebäuden und mehr von den echten Lampen ausgehend").
Every glowing patch of the node `interior` (emission maps) becomes a rectangle that shines the way it faces -> rig.lamps in classic/built/models/red/<ID>.json: position, normal, across (model axes, z up), size [across, other way], colour (linear, brightest part 1),
energy (its share by what it gives off), range, shadow. The original's own coloured lights (green screens, the furnace) stay with it, its grey ones, hung in the air and under the floor, go. rig.fill: what little comes back from the walls. Run with Blender."""
import bpy, sys, json, numpy as np
R = "C:/Projekte/machines/classic/"; IDS = "GARRISON_1 HARDWARE_LAB_1_CIVILIAN HARDWARE_LAB_1_MILITARY HARDWARE_LAB_3_CIVILIAN HARDWARE_LAB_3_MILITARY POD_1_T_ION_ORBITAL_CANNON SMELTER_1 SMELTER_3 GARRISON_1_BUNKER".split()
ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; ids = ids or IDS; MOST = 14; STEP = .12; lum = np.array([.2126, .7152, .0722]); PICS = {}


def pic(p):
    if p not in PICS:
        b = bpy.data.images.load(R + p); b.colorspace_settings.name = "Non-Color"; w, h = b.size; a = np.empty(w * h * 4, np.float32); b.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]
        PICS[p] = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    return PICS[p]


def samples(n):
    P, N, C, A = [], [], [], []
    for p in n["parts"]:
        e = (p.get("maps") or {}).get("emission")
        if not e: continue
        im = pic(e); h, w = im.shape[:2]; v = np.array(p["positions"], float).reshape(-1, 3); o = np.array(p["normals"], float).reshape(-1, 3); t = np.array(p["uvs"], float).reshape(-1, 2)
        for a, b, c in np.array(p["indices"]).reshape(-1, 3):
            q = v[[a, b, c]]; area = np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) / 2
            if area < 1e-5: continue
            k = min(120, max(2, int(np.ceil(np.sqrt(area) / STEP)))); i, j = np.meshgrid(np.arange(k), np.arange(k)); i, j = (i.ravel() + .33) / k, (j.ravel() + .33) / k; ok = i + j < 1; B = np.c_[1 - i - j, i, j][ok]
            u = B @ t[[a, b, c]]; col = im[np.clip((u[:, 1] % 1 * h).astype(int), 0, h - 1), np.clip((u[:, 0] % 1 * w).astype(int), 0, w - 1)] * p.get("emissionEnergy", 1); on = col @ lum > .04
            if on.any(): m = on.sum(); P.append((B @ q)[on]); N.append(np.repeat(o[[a, b, c]].mean(0)[None], m, 0)); C.append(col[on]); A.append(np.full(m, area / len(B)))
    return [np.concatenate(x) for x in (P, N, C, A)] if P else None


def groups(P, N, C, A):
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); green = (C[:, 1] > C[:, 0] * 1.6) & (C[:, 1] > C[:, 2] * 1.4); key = {}
    for i, k in enumerate(map(tuple, np.c_[np.floor(P / .5), np.round(N * 1.5), green].astype(int))): key.setdefault(k, []).append(i)
    left = set(key); out = []
    while left:
        s = [left.pop()]; g = []
        while s:
            k = s.pop(); g += key[k]
            for d in np.ndindex(3, 3, 3):
                q = (k[0] + d[0] - 1, k[1] + d[1] - 1, k[2] + d[2] - 1) + k[3:]
                if q in left: left.remove(q); s.append(q)
        out.append(dict(i=np.array(g), green=bool(k[-1])))
    return out


def shine(c):
    c = c / c.max(); return .35 * c + .65 * np.array([1, .72, .42]) if c[0] == 1 and c[2] < .3 else c      # an orange lens is seen as warm white: so is its light


def lamp(g, P, N, C, A):
    i = g["i"]; f = (C[i] * A[i, None]).sum(0); w = (C[i] @ lum) * A[i]; n = (N[i] * w[:, None]).sum(0); n /= np.linalg.norm(n) + 1e-9
    if abs(n[2]) > .9: q = P[i, :2] - P[i, :2].mean(0); e = np.linalg.eigh(q.T @ q)[1][:, 1]; e = np.array([1., 0.]) if abs(e[0]) > .97 or len(i) < 4 else np.array([0., 1.]) if abs(e[1]) > .97 else e; u = np.r_[e, 0]; u -= n * (u @ n)
    else: u = np.cross(n, [0., 0., 1.])
    u /= np.linalg.norm(u); v = np.cross(n, u); a, b, d = P[i] @ u, P[i] @ v, P[i] @ n; mid = u * (a.min() + a.max()) / 2 + v * (b.min() + b.max()) / 2 + n * d.max()
    return dict(at=mid, n=n, u=u, size=[max(.15, np.ptp(a)), max(.15, np.ptp(b))], c=f, flux=float(f @ lum), green=g["green"])


for ID in ids:
    import os; F = os.environ.get("WO", R + "built/models/red") + f"/{ID}.json"; m = json.load(open(F, encoding="utf8")); r = m["rig"]; n = next(q for q in r["nodes"] if q["name"] == "interior"); s = samples(n); L = []
    own = [l for l in r["lights"] if max(l["colour"]) > 1.3 * min(l["colour"]) + .1]      # the original's coloured lights
    if s:
        G = [g for g in groups(*s)]; Q = [(g, lamp(g, *s)) for g in G]
        Q = [(g, l) for g, l in Q if l["flux"] > .12 and not (l["green"] and any(np.linalg.norm(l["at"] - np.array(o["position"])) < 7 for o in own))]
        while len(Q) > MOST:      # neighbours facing the same way shine as one
            best = min(((np.linalg.norm(a[1]["at"] - b[1]["at"]) + 40 * (1 - a[1]["n"] @ b[1]["n"]) + 1.5 * min(a[1]["flux"], b[1]["flux"]) + 50 * (a[1]["green"] != b[1]["green"]), x, y) for x, a in enumerate(Q) for y, b in enumerate(Q) if x < y)); _, x, y = best
            g = dict(i=np.r_[Q[x][0]["i"], Q[y][0]["i"]], green=Q[x][0]["green"]); Q = [q for k, q in enumerate(Q) if k not in (x, y)] + [(g, lamp(g, *s))]
        L = sorted((l for _, l in Q), key=lambda l: -l["flux"])
    out = [dict(position=[round(float(x), 3) for x in l["at"] + l["n"] * .06], normal=[round(float(x), 4) for x in l["n"]], across=[round(float(x), 4) for x in l["u"]], size=[round(float(x), 2) for x in l["size"]], colour=[round(float(x), 3) for x in shine(l["c"])], flux=round(l["flux"], 3), shadow=k < 3) for k, l in enumerate(L)]
    r["lamps"] = out; r["lampsKept"] = own; print("LAMPS", ID, "kept", len(own), "flux", round(sum(l["flux"] for l in L), 2)); [print("   ", l["position"], l["normal"], l["size"], l["colour"], l["flux"]) for l in out]
    if "PROBE" not in __import__("os").environ: json.dump(m, open(F, "w", encoding="utf8"), separators=(",", ":"))
