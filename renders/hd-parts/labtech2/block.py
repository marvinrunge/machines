"""Blocks the planned plates, ribs and rods onto the emptied templates as plain coloured geometry, so that all four Studio
views agree before Gemini gives them their surface. Writes block-A.json and block-B.json per Technician."""
import json, sys, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0, H + "labtech2")
from nackt import world
COL = dict(red=(.62, .06, .04), black=(.045, .045, .05), steel=(.2, .2, .215), yellow=(.85, .5, .03), orange=(1., .3, .02))
AX = dict(x=0, y=1, z=2)


class Block:
    def __init__(s, folder, base, keep=()):
        s.folder = folder; s.m = json.load(open(H + folder + "/nackt.json")); T = world(s.m); s.new = {}; s.tri = {}
        for n, (R, o) in zip(s.m["rig"]["nodes"], T):
            for p in n["parts"]:
                P = np.array(p["positions"]).reshape(-1, 3)[p["indices"]] @ R.T + o; t = p["texture"].split("/")[-1].split(".")[0]
                if np.ptp(P, 0).max() < 1e-3: continue
                s.tri.setdefault(n["name"] + ":" + t, []).append(P.reshape(-1, 3, 3))
                if t in keep: continue
                c = next((base[k] for k in base if k in n["name"] + ":" + t), "black")
                p["texture"] = ""; p["diffuse"] = [*COL[c], 1]; p["ambient"] = [*COL[c]]; p["emissive"] = [0, 0, 0]

    def poly(s, P, h, c, n=None, off=None, back=.005):
        """A convex flat polygon in space, raised by h along its normal n."""
        P = np.array(P, float); k = np.cross(P[1] - P[0], P[2] - P[0])
        if len(P) > 3 and np.linalg.norm(k) < 1e-9: k = np.cross(P[2] - P[0], P[3] - P[0])
        if np.linalg.norm(k) < 1e-9: return
        k /= np.linalg.norm(k)
        if n is not None and k @ n < 0: P = P[::-1]; k = -k
        A, B = (P + k * h, P - k * back) if off is None else (P + off, P - off * .2); out = s.new.setdefault(c, [])
        for i in range(1, len(P) - 1): out.append((A[0], A[i], A[i + 1], k))
        for i in range(len(P)):
            j = (i + 1) % len(P); q = np.cross(A[j] - A[i], B[i] - A[i]) * -1
            if np.linalg.norm(q) < 1e-9: continue
            q = q / np.linalg.norm(q); out += [(A[i], B[i], B[j], q), (A[i], B[j], A[j], q)]

    def skin(s, part, side, pts, h, c, lo=.2, mirror=None):
        """The polygon pts (the two axes other than side's) laid onto the part's surface as seen from that side."""
        if mirror is not None:  # also at -y (or about y = mirror); pts must hold y
            a = AX[side[1]]
            if a == 1: s.skin(part, ("-" if side[0] == "+" else "+") + "y", pts, h, c, lo)
            else: s.skin(part, side, [(2 * mirror - p[0], p[1]) if a != 2 else (p[0], 2 * mirror - p[1]) for p in pts], h, c, lo)
        a = AX[side[1]]; sg = 1 if side[0] == "+" else -1; o = [i for i in range(3) if i != a]; C = np.array(pts, float)
        if np.cross(C[1] - C[0], C[2] - C[0]) < 0: C = C[::-1]
        for name, L in s.tri.items():
            if not any(q in name for q in part.split("|")): continue
            for t in np.concatenate(L):
                n = np.cross(t[1] - t[0], t[2] - t[0]); w = np.linalg.norm(n)
                if w < 1e-7: continue
                n /= w
                if n[a] * sg < lo: continue
                Q = [q for q in t[:, o]]
                for i in range(len(C)):  # Sutherland-Hodgman
                    p, q = C[i], C[(i + 1) % len(C)]; d = lambda v: (q[0] - p[0]) * (v[1] - p[1]) - (q[1] - p[1]) * (v[0] - p[0]); R = []
                    for j in range(len(Q)):
                        u, v = Q[j], Q[(j + 1) % len(Q)]; du, dv = d(u), d(v)
                        if du >= 0: R.append(u)
                        if du * dv < 0: R.append(u + (v - u) * du / (du - dv))
                    Q = R
                    if not Q: break
                if len(Q) < 3: continue
                P = np.zeros((len(Q), 3)); P[:, o] = Q; P[:, a] = t[0, a] - ((P[:, o] - t[0, o]) @ n[o]) / n[a]
                ax = np.zeros(3); ax[a] = sg * h * 1.12; s.poly(P, h, c, n, ax)  # raised along the view axis: the pieces of a folded plate stay joined

    def box(s, lo, hi, c):
        x0, y0, z0 = lo; x1, y1, z1 = hi; v = lambda i: np.array([(x0, x1)[i & 1], (y0, y1)[i >> 1 & 1], (z0, z1)[i >> 2]])
        for f, n in (((0, 2, 3, 1), (0, 0, -1)), ((4, 5, 7, 6), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)), ((2, 6, 7, 3), (0, 1, 0)), ((0, 4, 6, 2), (-1, 0, 0)), ((1, 3, 7, 5), (1, 0, 0))):
            s.poly([v(i) for i in f], 0, c, np.array(n, float))

    def rod(s, a, b, r, c, k=20):
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [1, 0, 0] if abs(d[0]) < .8 else [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
        D = [np.cos(t) * u + np.sin(t) * w for t in np.linspace(0, 2 * np.pi, k, endpoint=False)]
        for i in range(k):
            p, q = D[i], D[(i + 1) % k]; s.poly([a + p * r, a + q * r, b + q * r, b + p * r], 0, c, p + q)
        s.poly([b + p * r for p in D], 0, c, d); s.poly([a + p * r for p in D], 0, c, -d)

    def surf(s, part, side, u, v):
        """The outermost y of the part at (x, z)."""
        sg = 1 if side[0] == "+" else -1; best = None
        for name, L in s.tri.items():
            if part not in name: continue
            for q in np.concatenate(L):
                a, b, c = q[:, [0, 2]]; M = np.array([b - a, c - a]).T
                if abs(np.linalg.det(M)) < 1e-9: continue
                w = np.linalg.solve(M, np.array([u, v]) - a)
                if w.min() < -1e-6 or w.sum() > 1 + 1e-6: continue
                y = q[0, 1] + w @ (q[1:, 1] - q[0, 1]); best = y if best is None or y * sg > best * sg else best
        return best

    def thicken(s, node, tex, h):
        """Paper-thin sheets become solid plates: both faces moved apart by h each, dark edges between."""
        T = world(s.m)
        for nd, (R, o) in zip(s.m["rig"]["nodes"], T):
            if node not in nd["name"]: continue
            new = []
            for p in nd["parts"]:
                if tex not in p["texture"]: continue
                ix = np.array(p["indices"]).reshape(-1, 3); P = np.array(p["positions"]).reshape(-1, 3); U = np.array(p["uvs"]).reshape(-1, 2); G = []
                for q in ix:
                    n = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]); w = np.linalg.norm(n)
                    if w < 1e-7: continue
                    n /= w
                    if abs(n[2]) > .9: G.append([n, [q], True]); continue
                    g = next((g for g in G if not g[2] and abs(g[0] @ n) > .98 and abs((P[q[0]] - P[g[1][0][0]]) @ g[0]) < .06), None)
                    if g: g[1].append(q)
                    else: G.append([n, [q], False])
                pos, nor, uv = [], [], []
                for n, L, cap in G:
                    E = {}
                    for q in L:
                        for sg in ((1,) if cap else (1, -1)):
                            for i in (q if sg > 0 else q[::-1]): pos.append(P[i] + (0 if cap else n * h * sg)); nor.append(n * sg); uv.append(U[i])
                        for i, j in zip(q, np.roll(q, -1)):
                            k = tuple(sorted((tuple(P[i].round(3)), tuple(P[j].round(3))))); E.setdefault(k, []).append((P[i], P[j]))
                    if cap: continue
                    for e in E.values():
                        if len(e) == 1:
                            a, b = e[0]; Q = np.array([a + n * h, b + n * h, b - n * h, a - n * h]) @ R.T + o; m = np.array([P[i] for q in L for i in q]).mean(0) @ R.T + o; s.poly(Q, 0, "steel", Q.mean(0) - m)
                q = dict(p); m = len(pos); q["positions"] = np.array(pos).round(5).ravel().tolist(); q["normals"] = np.array(nor).round(4).ravel().tolist(); q["uvs"] = np.array(uv).ravel().tolist(); q["indices"] = list(range(m)); q["ao"] = [1] * m; new.append((p, q))
            for p, q in new: nd["parts"][[x is p for x in nd["parts"]].index(True)] = q

    def save(s, name):
        tpl = s.m["rig"]["nodes"][0]["parts"][0]
        for c, L in s.new.items():
            q = dict(tpl); q["texture"] = ""; q["diffuse"] = [*COL[c], 1]; q["ambient"] = [*COL[c]]; q["emissive"] = [0, 0, 0]; n = len(L) * 3
            q["positions"] = np.array([v for t in L for v in t[:3]]).round(5).ravel().tolist(); q["normals"] = np.array([t[3] for t in L for _ in range(3)]).round(4).ravel().tolist()
            q["uvs"] = [0] * (2 * n); q["indices"] = list(range(n)); q["ao"] = [1] * n; s.m["rig"]["nodes"][0]["parts"].append(q)
        json.dump(s.m, open(H + s.folder + "/" + name + ".json", "w"), separators=(",", ":")); print(s.folder, name, sum(len(l) for l in s.new.values()))


def rect(a0, b0, a1, b1): return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def lab(v):
    b = Block("labtech2", {"body": "steel", "hip": "red" if v == "A" else "black"}); hd = "head:"; nk = "neck"; hp = "hip"
    # triangular ends: red frame, black recess, glass rods
    for g in (1, -1):
        sd = ("+" if g > 0 else "-") + "y"
        for x in (1, -1):
            b.skin(hd, sd, [(x * .5, 2.63), (0, 3.21), (0, 3.06), (x * .37, 2.63)], .05, "red", .5)
        b.skin(hd, sd, rect(-.5, 2.60, .5, 2.645), .05, "black", .5)
        for x in np.linspace(-.3, .3, 9):
            z = 2.66 + .1 + .1 * (1 - abs(x) / .3); b.rod((x, g * .635, 2.64), (x, g * .635, 2.68), .031, "steel"); b.rod((x, g * .635, 2.68), (x, g * .635, z), .023, "orange")
    for sd in ("+x", "-x"):
        k = 1 if sd == "+x" else -1
        if v == "A":
            if k > 0:
                b.skin(hd, sd, [(-.57, 2.65), (.55, 2.65), (.52, 2.93), (-.53, 2.93)], .03, "red", .7); b.skin(hd, sd, [(-.53, 2.94), (.515, 2.94), (.485, 3.12), (-.49, 3.12)], .03, "black", .5); b.skin(hd, sd, rect(-.5, 3.13, .5, 3.17), .03, "red", .5)
            else: b.skin(hd, sd, [(-.57, 2.65), (.55, 2.65), (.48, 3.12), (-.49, 3.12)], .03, "red", .7)
        elif k > 0:
            b.skin(hd, sd, [(-.44, 2.63), (.44, 2.63), (.44, 3.1), (.36, 3.17), (-.36, 3.17), (-.44, 3.1)], .035, "red", .5)
            for g in (1, -1): b.skin(hd, sd, [(g * .5, 2.63), (g * .585, 2.63), (g * .54, 2.95), (g * .5, 2.95)], .03, "red", .5); b.skin(hd, sd, rect(*sorted((g * .485, g * .505)), 3.0, 1) if 0 else [(g * .475, 2.99), (g * .5, 2.99), (g * .5, 3.15), (g * .475, 3.15)], .02, "yellow", .5)
        else:
            for g in (1, -1): b.skin(hd, sd, [(g * .19, 2.63), (g * .57, 2.63), (g * .49, 3.15), (g * .19, 3.15)], .035, "red", .5)
            for z in np.linspace(2.68, 3.1, 8): b.skin(hd, sd, rect(-.15, z, .15, z + .025), .025, "steel", .5)
    if v == "B": b.box((-.06, -.46, 3.25), (.075, .48, 3.31), "black"); b.box((-.012, -.3, 3.305), (.028, .32, 3.322), "yellow")
    # tray below the head
    for sd in ("+x", "-x"):
        if v == "A":
            b.skin(nk, sd, rect(-.62, 2.47, .62, 2.53), .02, "red")
            for g in (1, -1): b.skin(nk, sd, [(g * .19, 2.2), (g * .24, 2.2), (g * .33, 2.47), (g * .1, 2.47)], .02, "red"); b.skin(nk, sd, [(g * .5, 2.4), (g * .56, 2.47), (g * .44, 2.47)], .02, "red")
            ys = np.r_[np.linspace(-.13, .13, 5), .3, .36, .42, -.3, -.36, -.42]
        else:
            for g in (1, -1): b.skin(nk, sd, [(g * .3, 2.2), (g * .5, 2.2), (g * .66, 2.53), (g * .42, 2.53)], .025, "red")
            ys = np.linspace(-.27, .27, 9)
        for y in ys: b.skin(nk, sd, rect(y - .008, 2.21, y + .008, 2.45 if abs(y) < .3 or v == "B" else 2.38), .015, "steel")
    for sd in ("+y", "-y"):
        if v == "A": b.skin(nk, sd, rect(-.62, 2.47, .62, 2.53), .02, "red")
        else:
            for g in (1, -1): b.skin(nk, sd, [(g * .36, 2.2), (g * .5, 2.2), (g * .66, 2.53), (g * .46, 2.53)], .025, "red")
        for z in ((2.25, 2.33, 2.41) if v == "A" else (2.23, 2.28, 2.33, 2.38, 2.43)): b.skin(nk, sd, rect(-.45 if v == "A" else -.36, z, .47 if v == "A" else .38, z + .02), .02, "steel")
    # column: one even round tube
    b.rod((0, 0, .88), (0, 0, 2.17), .232, "steel" if v == "A" else "black", 40); b.rod((0, 0, .875), (0, 0, .93), .262, "steel", 40); b.rod((0, 0, 2.12), (0, 0, 2.175), .262, "steel", 40)
    if v == "B":
        b.rod((0, 0, 1.49), (0, 0, 1.56), .236, "yellow", 40)
    # base block
    if v == "A":
        b.skin(hp, "+z", [(-.05, -.27), (.6, -.27), (.6, .27), (-.05, .27)], .012, "black", .7)
        for y in np.linspace(-.22, .22, 6): b.skin(hp, "+z", rect(.0, y - .014, .6, y + .014), .028, "steel", .7); b.skin(hp, "+x", rect(y - .014, .34, y + .014, .76), .028, "steel", .3)
        b.skin(hp, "+x", [(-.3, .84), (.3, .84), (.2, .3), (-.2, .3)], .012, "black", .3)
        b.skin(hp, "-x", rect(-.2, .4, .2, .68), .012, "black", .3)
        for y in np.linspace(-.15, .15, 5): b.skin(hp, "-x", rect(y - .012, .42, y + .012, .66), .025, "steel", .3)
        for g in (1, -1): b.rod((0, g * .45, .6), (0, g * .485, .6), .085, "steel", 28)
    else:
        for x in (1, -1): b.skin(hp, "+z", [(x * .3 - .28 * (x < 0) * 0, -.3), (x * .56, -.3), (x * .56, .3), (x * .3, .3)] if x > 0 else rect(-.45, -.3, -.28, .3), .02, "red", .7)
        for i in range(10):
            y = -.33 + i * .066; b.skin(hp, "+z", [(-.57, y), (-.49, y), (-.49, y + .066), (-.57, y + .066)], .015, "yellow" if i % 2 else "black", .7)
        b.skin(hp, "+x", rect(-.37, .66, .37, .82), .025, "red", .3)
        for y in np.linspace(-.3, .3, 9): b.skin(hp, "+x", rect(y - .012, .34, y + .012, .63), .02, "steel", .3); b.skin(hp, "-x", rect(y - .012, .4, y + .012, .7), .02, "steel", .3)
        for g in (1, -1): b.skin(hp, ("+" if g > 0 else "-") + "y", [(-.42, .78), (.42, .78), (.42, .73), (.03, .4), (-.03, .4), (-.42, .73)], .03, "red", .5); b.rod((0, g * .46, .63), (0, g * .515, .63), .08, "steel", 28)
    b.save("block-" + v)


def boy(v):
    b = Block("techboy3", {}); t = "body:co256"; pod = "body:ktrak1"; f = "hip"; c = -.03
    S = lambda side, pts, h, col, lo=.2: b.skin(t, side, [(c + p[0], p[1]) for p in pts], h, col, lo, c)  # both halves
    M = lambda side, pts, h, col, lo=.2: b.skin(t, side, [(c + p[0], p[1]) for p in pts], h, col, lo)      # the middle
    if v == "A":
        M("+x", rect(-.5, 2.72, .5, 3.1), .03, "red"); M("+x", [(-.44, 2.66), (.44, 2.66), (.76, 2.08), (-.76, 2.08)], .04, "red")
        S("+x", [(.57, 2.8), (.96, 2.8), (.96, 2.04), (.88, 2.04), (.53, 2.68)], .03, "red"); S("+x", [(.05, 1.84), (.05, 2.02), (.93, 2.02), (.93, 1.98), (.3, 1.84)], .035, "red")
        M("-x", [(-.4, 2.72), (.4, 2.72), (.52, 1.98), (-.52, 1.98)], .04, "red"); S("-x", [(.48, 2.78), (.95, 2.78), (.95, 2.05), (.6, 2.05)], .03, "red")
        for z in (2.1, 2.27, 2.44, 2.61):
            for g in (1, -1): y = c + g * (.52 - (z - 1.98) * .162 - .05); x = -.9 + (z - 1.72) * .286 - .02; b.rod((x + .03, y, z), (x - .035, y, z), .022, "steel", 14)
    else:
        M("+x", [(-.46, 2.62), (.46, 2.62), (.46, 3.1), (-.46, 3.1)], .035, "red"); M("+x", [(-.42, 2.52), (.42, 2.52), (.62, 2.2), (.3, 2.08), (-.3, 2.08), (-.62, 2.2)], .055, "red")
        S("+x", [(.62, 2.82), (.96, 2.82), (.96, 2.3), (.78, 2.2), (.56, 2.54), (.56, 2.76)], .035, "red"); S("+x", [(.72, 2.1), (.96, 2.18), (.96, 1.97), (.8, 1.97)], .03, "red")
        M("+x", rect(-.24, 2.0, .24, 2.03), .03, "yellow")
        for z in (1.84, 1.89, 1.94): M("+x", rect(-.02 - (z - 1.72) * 1.8, z, .02 + (z - 1.72) * 1.8, z + .02), .03, "steel")
        M("-x", [(-.42, 2.76), (.42, 2.76), (.42, 2.1), (-.42, 2.1)], .045, "red"); S("-x", [(.68, 2.78), (.96, 2.78), (.96, 2.05), (.74, 2.05)], .03, "red")
        for y in np.linspace(.49, .63, 4): S("-x", rect(y, 2.1, y + .02, 2.74), .02, "steel")
        for i in range(12): y = -.42 + i * .07; M("-x", rect(y, 1.95, y + .07, 2.04), .02, "yellow" if i % 2 else "black")
    # roof: two halves beside a black spine; the front middle stays a plain field
    for k in ((.1, .97) if v == "A" else (.16, .92),): S_y = k; b.skin(t, "+z", [(-.55, c + S_y[0]), (.24, c + S_y[0]), (.5, c + S_y[1]), (-.55, c + S_y[1])], .03, "red", .7); b.skin(t, "+z", [(-.55, c - S_y[0]), (.24, c - S_y[0]), (.5, c - S_y[1]), (-.55, c - S_y[1])], .03, "red", .7)
    for g in (1, -1):
        sd = ("+" if g > 0 else "-") + "y"
        b.skin(t, sd, rect(-.62, 2.74, .56, 2.83), .025, "red", .8); b.skin(t, sd, rect(-.63, 1.94, .56, 2.02), .025, "red", .8)
        if v == "A": b.skin(t, sd, rect(-.63, 2.06, -.54, 2.7), .025, "red", .8); b.skin(t, sd, rect(.47, 2.06, .56, 2.7), .025, "red", .8)
        else:
            for x in (-.56, -.46, -.36, .34, .44): b.skin(t, sd, [(x, 2.08), (x + .04, 2.08), (x + .1, 2.68), (x + .06, 2.68)], .02, "steel", .8)
        # shoulder pods
        for q in ([rect(-.17, 2.36, .3, 2.68), rect(-.3, 1.9, -.24, 2.42), rect(.24, 1.9, .3, 2.34)] if v == "A" else [[(-.3, 2.42), (.3, 2.42), (.3, 2.56), (-.3, 2.56)], [(-.3, 2.1), (-.24, 2.1), (-.13, 2.4), (-.3, 2.4)], [(.3, 2.1), (.24, 2.1), (.13, 2.4), (.3, 2.4)]]): b.skin(pod, sd, q, .03, "red", .1)
        b.skin(pod, sd, rect(-.3, 2.46, -.2, 2.68) if v == "A" else rect(-.27, 2.61, .27, 2.64), .035, "yellow", .1)
        for x in np.linspace(-.2, .2, 7):
            z0, z1 = 2.0 - .38 * abs(x), 2.23; q = [np.array([x, b.surf("body:ktrak1", sd, x, z) + g * .012, z]) for z in (z0, z1)]; b.rod(q[0], q[1], .021, "orange"); d = q[1] - q[0]; b.rod(q[1] - d * .02, q[1] + d * .12, .026, "steel")
    # funnel
    for sd in ("+x", "-x"):
        for g in (1, -1):
            if v == "A": b.skin(f, sd, [(c + g * .3, 1.57), (c + g * .55, 1.57), (c + g * .06, .76), (c + g * .03, .76)], .025, "red", .3)
        if v == "A":
            for y in (-.68, -.62, -.2, -.1, 0, .1, .2, .62, .68): b.skin(f, sd, rect(c + y - .012, .8 + abs(y) * 1.1, c + y + .012, 1.55), .015, "steel", .3)
        else:
            b.skin(f, sd, [(c - .24, 1.57), (c + .24, 1.57), (c + .03, .75), (c - .03, .75)], .035, "red", .3)
            for z in np.arange(.95, 1.5, .1): b.skin(f, sd, rect(-.9, z, .9, z + .035), .018, "steel", .3)
    for sd in ("+y", "-y"):
        if v == "A":
            b.skin(f, sd, [(-.5, 1.18), (.4, 1.18), (-.02, .75), (-.06, .75)], .025, "red", .3)
            for z in (1.24, 1.33, 1.42, 1.5): b.skin(f, sd, rect(-.9, z, .9, z + .025), .018, "steel", .3)
        else:
            b.skin(f, sd, [(-.29, 1.57), (.19, 1.57), (-.02, .75), (-.08, .75)], .035, "red", .3)
            for z in np.arange(.95, 1.5, .1): b.skin(f, sd, rect(-.9, z, .9, z + .035), .018, "steel", .3)
    b.save("block-" + v)


def brain(v):
    b = Block("brainbox5", {"in256": "red" if v == "A" else "black"}, keep=("mach_b", "fangrl_t") if v == "A" else ("mach_b", "fangrl_t")); hd = "body:"; leg = "hv:midgar"; hp = "hip:kfgrl1"; bm = "hv:in256"
    # head
    b.thicken("hv", "mach_b", .035)
    b.poly([(.625, -.42, 2.7), (.625, .42, 2.7), (.555, .44, 3.5), (.555, -.44, 3.5)], 0, "red", np.array([1., 0, .09]), back=.12); b.skin(hd, "-x", [(-.42, 2.7), (.42, 2.7), (.44, 3.5), (-.44, 3.5)], .03, "red", .6)
    for y in np.linspace(-.54, .54, 9 if v == "A" else 8): b.rod((-.4, y, 3.655), (.5, y, 3.665), .037, "orange", 16)
    for x in ((-.41, .46) if v == "A" else (-.41, .0, .46)): b.box((x, -.62, 3.6), (x + .06, .62, 3.68 if x in (-.41, .46) else 3.72), "black" if v == "A" else "steel")
    for g in (1, -1):
        for sd in ("+x", "-x"):
            if v == "A": b.skin(hd, sd, [(g * .5, 2.72), (g * .56, 2.72), (g * .66, 3.0), (g * .5, 3.0)], .025, "red", .3); b.skin(hd, sd, [(g * .52, 3.2), (g * .9, 3.2), (g * 1.08, 3.38), (g * .8, 3.52), (g * .52, 3.52)], .025, "red", .3)
            else: b.skin(hd, sd, [(g * .62, 2.8), (g * .68, 2.8), (g * 1.06, 3.37), (g * .74, 3.55), (g * .66, 3.55)], .04, "red", .3)
        sd = ("+" if g > 0 else "-") + "y"
        b.skin(hd, sd, rect(-.36, 2.7, .42, 2.82) if v == "A" else rect(-.36, 2.7, .42, 2.74), .03, "yellow", .3)
        if v == "A":
            for z in (3.0, 3.08, 3.16): b.skin(hd, sd, rect(-.34, z, .38, z + .025), .02, "steel", .3)
            b.skin(hd, sd, rect(-.36, 2.85, .42, 2.95), .025, "red", .3); b.skin(hd, sd, rect(-.36, 3.24, .42, 3.38), .025, "red", .3)
    # hip and beams
    for sd in ("+x", "-x"):
        for y in np.linspace(-.3, .3, 6): b.skin(hp, sd, rect(y - .012, 1.8 + abs(y), y + .012, 2.18), .015, "steel")
        for g in (1, -1):
            if v == "A": b.skin(bm, sd, [(g * .3, 1.95), (g * .72, 1.62), (g * .74, 1.68), (g * .32, 2.01)], .02, "black"); b.skin(bm, sd, [(g * .24, 1.83), (g * .56, 1.5), (g * .58, 1.55), (g * .26, 1.89)], .02, "black")
    if v == "B":
        for g in (1, -1): b.skin(bm, "+z", [(-.14, g * .26), (.14, g * .26), (.34, g * .76), (-.34, g * .76)], .03, "red", .7)
        b.skin(hp, "+x", [(-.1, 2.2), (.1, 2.2), (.02, 1.75), (-.02, 1.75)], .03, "red"); b.skin(hp, "-x", [(-.14, 2.2), (.14, 2.2), (.02, 1.75), (-.02, 1.75)], .03, "red")
    # leg housings: inset red plates on a black body
    e = .05 if v == "A" else .1; z0 = .64 if v == "A" else .84
    w = lambda z, i, o: (i + (z - .46) * (.4 - .35) / 1.55, o - (z - .46) * .28 / 1.55)
    for g in (1, -1):
        for sd in ("+x", "-x"):
            i0, o0 = w(z0, .35, 1.67); i1, o1 = w(1.94, .35, 1.67)
            if sd == "+x":  # the louvred vent stays free at y .55-1.0, z 1.38-1.8
                b.skin(leg, sd, [(g * (i0 + e), z0), (g * (o0 - e), z0), (g * (o0 - e - .1), 1.32), (g * (i0 + e), 1.32)], .035, "red", .5)
                i2, o2 = w(1.36, .35, 1.67); b.skin(leg, sd, [(g * 1.04, 1.36), (g * (o2 - e), 1.36), (g * (o1 - e), 1.92), (g * 1.04, 1.92)], .035, "red", .5)
                if v == "A": b.skin(leg, sd, rect(*sorted((g * .54, g * 1.0)), 0, 0) if 0 else [(g * .46, 1.84), (g * 1.0, 1.84), (g * 1.0, 1.92), (g * .46, 1.92)], .035, "red", .5)
                else: b.skin(leg, sd, [(g * .55, 1.335), (g * 1.0, 1.335), (g * 1.0, 1.362), (g * .55, 1.362)], .03, "yellow", .5)
            else: b.skin(leg, sd, [(g * (i0 + e), z0), (g * (o0 - e), z0), (g * (o1 - e), 1.92), (g * (i1 + e), 1.92)], .035, "red", .5)
        for sd in ("+y", "-y"):
            x = lambda z: .78 - (z - .46) * .3 / 1.55 - e
            b.skin(leg, sd, [(-x(z0), z0), (x(z0), z0), (x(1.92), 1.92), (-x(1.92), 1.92)] if v == "A" else [(-x(z0), z0), (x(z0), z0), (x(z0), 1.5), (x(1.92) - .1, 1.92), (-x(1.92) + .1, 1.92), (-x(z0), 1.5)], .035, "red", .5)
        a = sorted((g * .46, g * 1.34)); q = e * .8; b.skin(leg, "+z", rect(-.48 + q, a[0], .48 - q, a[1]), .03, "red", .8)
        if v == "B":
            for z in (.54, .62, .7):
                for sd in ("+x", "-x"): b.skin(leg, sd, [(g * .37, z), (g * 1.62, z), (g * 1.62, z + .035), (g * .37, z + .035)], .025, "steel", .5)
                for sd in ("+y", "-y"): b.skin(leg, sd, rect(-.72, z, .72, z + .035), .025, "steel", .5)
    b.save("block-" + v)


def arms():
    """The shared arm set, loose: upper arm (dark steel segments), forearm (red plates), fork; thick ends at -x."""
    b = Block("techboy3", {}); b.m = json.load(open(H + "techboy3/arme.json")); b.tri = {}; R = b.m["rig"]["nodes"][0]
    for p in R["parts"]:
        P = np.array(p["positions"]).reshape(-1, 3)[p["indices"]]
        if np.ptp(P, 0).max() < 1e-3: continue
        k = "arm" if P[:, 2].mean() > 1.6 else "wrt" if P[:, 2].mean() > .8 else "fin"; b.tri.setdefault(k, []).append(P.reshape(-1, 3, 3)); c = "steel" if k == "fin" else "black"
        p["texture"] = ""; p["diffuse"] = [*COL[c], 1]; p["ambient"] = [*COL[c]]; p["emissive"] = [0, 0, 0]
    V = {k: np.concatenate(L).reshape(-1, 3) for k, L in b.tri.items()}
    for k, cuts, c in (("arm", (-.9, -.52, -.12, .3, .6, .84), "steel"), ("wrt", (-.62, -.36, -.02, .28, .5), "red")):
        x0, x1 = V[k][:, 0].min(), V[k][:, 0].max(); tip = V[k][V[k][:, 0] > x1 - .01].mean(0); end = V[k][V[k][:, 0] < x0 + .05].mean(0)
        for sd in ("+y", "-y", "+z", "-z"):
            for a, d in zip(cuts, cuts[1:]):
                q = [(a, -9), (d - .05, -9), (d - .05, 9), (a, 9)]; b.skin(k, sd, q, .022, c, .72)
            if k == "arm": b.skin(k, sd, [(x0 - .01, -9), (-.93, -9), (-.93, 9), (x0 - .01, 9)], .015, "yellow", .72)
        b.box((x1 - .2, tip[1] - .05, tip[2] - .05), (x1, tip[1] + .05, tip[2] + .05), "steel")
        r = .17 if k == "arm" else .11; b.rod((x0 + .02, end[1], end[2]), (x0 - .05, end[1], end[2]), r, "steel", 32)
    x0 = V["fin"][:, 0].min(); p = V["fin"][V["fin"][:, 0] < x0 + .01].mean(0); b.rod((x0 + .05, p[1] - .07, p[2]), (x0 + .05, p[1] + .07, p[2]), .075, "black", 28)
    b.box((x0 + .06, p[1] - .05, p[2] - .06), (x0 + .24, p[1] + .05, p[2] + .06), "black")
    b.save("block-arme")


for v in "AB": lab(v); boy(v); brain(v)
arms()
