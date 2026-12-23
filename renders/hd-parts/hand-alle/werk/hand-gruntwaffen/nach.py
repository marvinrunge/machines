"""After every setzen: the borrowed belts' rate on the Grunt 2, as grunts.py sets it. After every lack (argument licht): the electric charge's own colour of light."""
import json, sys, numpy as np
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; T = "grunt-electric-hand"
if "licht" in sys.argv:
    sys.path.insert(0, H + "hand-alle/werk/rad"); import zutaten as Z; src = open(H + "hand-alle/werk/hand-overseer/licht.py", encoding="utf8").read().split("\ndef go(")[0]; ns = {}; exec(compile(src, "licht", "exec"), ns); read, ss = ns["read"], Z.ss
    z = np.load(H + "hand-gruntwaffen/elektro/bau/karten.npz"); I = z["id"]; P = z["p"].astype(np.float32); s = I.shape[0]; L = I == 6; x, y, q = P[L].T; r = np.sqrt(y ** 2 + (q + .045) ** 2); a, w = np.array((.07, .58, .86)), np.array((.72, .97, 1.)); dark = np.array((.03, .13, .20))
    m = np.where((r < .095) & (x > 1.0), 1 - ss(.04, .10, r) * .4, np.where(x < .95, .45, .75 * (1 - ss(.98, 1.30, x)) + .06)); e = np.zeros((s, s, 3), np.float32); e[L] = (a + (w - a) * m[:, None]) * (.70 + .30 * z["ao"][L].astype(np.float32))[:, None]
    for _ in range(4):
        h = e.max(-1) > 0; n = sum(np.roll(e, d, k) for k in (0, 1) for d in (1, -1)); c = sum(np.roll(h, d, k) * 1 for k in (0, 1) for d in (1, -1)); g = ~h & (c > 0) & (I < 0); e[g] = n[g] / c[g][:, None]
    X = R + "renders/hd-parts/hand-alle/stufe/" + T; Z.png(X + "/emission.png", e); f = read(X + "/fest.png"); o = (np.abs(f - (.40, .13, .01)).max(-1) < .06) | (np.abs(f - dark).max(-1) < .01); f[o] = dark; Z.png(X + "/fest.png", f); print("licht", round(float(L.mean()), 3), int(o.sum()))
D = json.load(open(R + "classic/built/models/red/CONSTRUCTOR_1_DOZER.json"))["rig"]["tracks"]["repeatsPerMeter"]
for i in ("ELECTRIC_CHARGE", "FLAME_THROWER2"):
    f = H + f"probe-hand/AGGRESSOR_2_GRUNT_L_{i}.json"
    try: m = json.load(open(f))
    except FileNotFoundError: continue
    m["rig"]["tracks"]["repeatsPerMeter"] = round(D * 7 / 4, 4); json.dump(m, open(f, "w"), separators=(",", ":")); print(i, "belt rate", m["rig"]["tracks"]["repeatsPerMeter"])
