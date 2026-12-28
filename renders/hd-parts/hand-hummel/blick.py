"""blick.py <out png> <az_el>... [trial json]   quick look without Blender or Godot: the model's triangles, coloured by the paint each spot was given, lit from above"""
import json, struct, sys, zlib, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"
COL = np.array([(200, 55, 45), (40, 38, 40), (125, 122, 118), (215, 155, 35), (10, 10, 10), (215, 165, 25), (255, 180, 60), (30, 30, 30), (70, 68, 72), (90, 200, 230), (150, 150, 150)], float); IDS = {}


def ids(tex):
    if tex not in IDS:
        f = {"administrator-4-boss-hand": "hand-hummel/rumpf", "administrator-4-boss-weapons-hand": "hand-hummel/waffen", "boss-engine-hand": "hand-boss/duese", "boss-rotor-hand": "hand-boss/rotor"}.get(tex)
        try: z = np.load(H + str(f) + "/bau/karten.npz"); IDS[tex] = (z["id"], z["wn"].astype(np.float32))
        except Exception as e: IDS[tex] = None
    return IDS[tex]


def png(f, a):
    h, w, _ = a.shape; r = b"".join(b"\0" + a[i].tobytes() for i in range(h)); c = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(f, "wb").write(b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + c(b"IDAT", zlib.compress(r)) + c(b"IEND", b""))


J = next((a for a in sys.argv[2:] if a.endswith(".json")), H + "probe-hand/ADMINISTRATOR_4_BOSS.json"); N = json.load(open(J, encoding="utf8"))["rig"]["nodes"]; W = {}; T = []


def world(i):
    if i not in W: t = np.array(N[i]["transform"], float); R, p = t[:9].reshape(3, 3), t[9:]; j = N[i]["parent"]; W[i] = (R, p) if j < 0 or j == i else (R @ world(j)[0], p @ world(j)[0] + world(j)[1])
    return W[i]


for i, n in enumerate(N):
    if n["name"].startswith("adb"): continue
    for p in n["parts"]: ix = np.array(p["indices"]); R, o = world(i); T.append(((np.array(p["positions"]).reshape(-1, 3) @ R + o)[ix].reshape(-1, 3, 3), np.array(p["uvs"]).reshape(-1, 2)[ix].reshape(-1, 3, 2), ((p.get("maps") or {}).get("albedo") or "//").split("/")[2]))
A = np.concatenate([t[0] for t in T]).reshape(-1, 3); mid = (A.min(0) + A.max(0)) / 2; print("box", A.min(0).round(2), A.max(0).round(2)); S = int(next((a[2:] for a in sys.argv if a.startswith("S=")), 760)); out = []; L = np.array((.35, .3, .9)); L /= np.linalg.norm(L)
for v in [a for a in sys.argv[2:] if "_" in a and not a.endswith(".json")]:
    az, el = [np.radians(float(q)) for q in v.split("_")]; f = np.array((np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el))); r = np.array((-np.sin(az), np.cos(az), 0)); E = np.stack([r, np.cross(f, r), f])
    Q = (A - mid) @ E.T; s = S * .94 / max(np.ptp(Q[:, 0]), np.ptp(Q[:, 1])); im = np.full((S, S, 3), 225.); zb = np.full((S, S), -1e9)
    for P, UV, tex in T:
        m = ids(tex)
        for w, t, uv in zip(P, (P - mid) @ E.T, UV):
            x, y = t[:, 0] * s + S / 2, S / 2 - t[:, 1] * s; d = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if abs(d) < 1e-6: continue
            X, Y = np.meshgrid(np.arange(max(0, int(x.min())), min(S, int(x.max()) + 2)), np.arange(max(0, int(y.min())), min(S, int(y.max()) + 2)))
            b = ((X - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (Y - y[0])) / d; c = ((x[1] - x[0]) * (Y - y[0]) - (X - x[0]) * (y[1] - y[0])) / d; a = 1 - b - c; k = (a >= -.001) & (b >= -.001) & (c >= -.001); z = a * t[0, 2] + b * t[1, 2] + c * t[2, 2]; k &= z > zb[Y, X]
            if not k.any(): continue
            Y, X, a, b, c = Y[k], X[k], a[k], b[k], c[k]; zb[Y, X] = z[k]
            if m is None: im[Y, X] = 235; continue
            q = a[:, None] * uv[0] + b[:, None] * uv[1] + c[:, None] * uv[2]; h = m[0].shape[0]; px, py = (q[:, 0] * h).astype(int).clip(0, h - 1), (q[:, 1] * h).astype(int).clip(0, h - 1)
            g = m[0][h - 1 - py, px]; n = np.cross(w[1] - w[0], w[2] - w[0]); n = n / (np.linalg.norm(n) + 1e-9); n = n if n @ f > 0 else -n; im[Y, X] = np.where((g == 6)[:, None], COL[6], COL[g.clip(0, 10)] * (.4 + .7 * max(n @ L, 0) + .15 * (n @ f))).clip(0, 255)
    out.append(im)
A = np.concatenate(out, 1).astype(np.uint8); C = next((a[2:].split(",") for a in sys.argv if a.startswith("C=")), None); png(sys.argv[1], A if C is None else np.ascontiguousarray(A[int(C[1]):int(C[3]), int(C[0]):int(C[2])]))
