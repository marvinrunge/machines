"""Bunker, front (mirrored half): wall plates, the deep steel door frame leaning out of them, the dark slot the leaves go into, sill and ramp;
the two leaves (tuer_r with slots, tuer_l with the white and red field)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/bau-teile", "C:/Projekte/machines/renders/hd-parts/bau-bunker"]; from masse import *
D = "bau-bunker/vorn"


def clip(P, Q):
    """the polygon P inside the convex Q"""
    area = lambda P: sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2; Q = Q if area(Q) > 0 else Q[::-1]
    for i in range(len(Q)):
        (x0, y0), (x1, y1) = Q[i], Q[(i + 1) % len(Q)]; f = lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0); out = []
        for j, p in enumerate(P):
            q = P[(j + 1) % len(P)]; a, b = f(p), f(q)
            if a >= 0: out.append(p)
            if a * b < 0: t = a / (a - b); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = out
        if len(P) < 3: return []
    return P if abs(area(P)) > .03 else []


def build(k):
    k.group("front", mirror=True); k.stripe = ((1, 1, 1), .62); F, *_ = FRONT(1); e = edge(9.09); BI = {**RED, "bolt_in": .3}
    for s in (1, -1):
        leib(k, [(XF(0), s * 4.9, 0), (XF(0), s * 9, 0), (XF(6.9), s * Y(6.9), 6.9), (XF(6.9), s * 4.3, 6.9)], (1, 0, .1)); q = lambda *P: [(s * a, b) for a, b in P]
        armour(k, F, q((5.32, .42), (e(.42), .42), (e(4.35), 4.35), (4.9, 4.35)), **RED); armour(k, F, q((4.9, 4.35), (e(4.35), 4.35), (e(8.45), 8.45), (4.9, 8.45)), **RED)
        armour(k, F, q((1.65, 7.3), (4.9, 7.3), (4.9, 8.45), (1.65, 8.45)), **BI)
        k.loft([[V((XF(z, o), s * 5.3, z)) for o, z in PL], [corner(1, z, o) * V((1, s, 1)) for o, z in PL]], "extra", cap0=False, cap1=False, wh=.04)
    armour(k, F, [(-1.65, 7.3), (1.65, 7.3), (1.65, 8.45), (-1.65, 8.45)], **BI); leib(k, [corner(1, 6.9) * FLIP, corner(1, 6.9), corner(1, ZT), corner(1, ZT) * FLIP], (1, 0, .1))
    # ---- the frame: jambs and lintel in one fold, its front leaning back less than the wall does
    I, O = [(HF, 0), (HT, ZD), (-HT, ZD), (-HF, 0)], [(5.60, 0), (4.72, 7.42), (-4.72, 7.42), (-5.60, 0)]; c = .11; n = 4
    xf = lambda z: 10.05 - .20 * z; mid = lambda t: [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(I, O)]
    R = [[V((x(z), y, z)) for y, z in mid(t)] for t, x in ((0, lambda z: XD + .06), (0, lambda z: xf(z) - c), (c, xf), (1 - c, xf), (1, lambda z: xf(z) - c), (1, lambda z: XF(z) - .25))]
    k.solid([p for r in R for p in r], [(r * n + i, r * n + i + 1, (r + 1) % 6 * n + i + 1, (r + 1) % 6 * n + i) for r in range(6) for i in range(3)] + [tuple(r * n for r in range(6)), tuple(r * n + 3 for r in range(6))], "extra", hide=(15, 16, 17, 18, 19), wh=.04, fold=1.)
    Q = Frame((xf(0), 0, 0), (0, 1, 0), (-.20, 0, 1), (1, 0, .2)); [niet(k, Q, s * (4.92 - .098 * b), b, .12) for s in (1, -1) for b in (.6, 2.6, 4.6, 6.6)]; [niet(k, Q, y, 6.95, .12) for y in (-2.6, -.9, .9, 2.6)]
    # ---- the slot behind the frame: dark all round
    z, x, x1 = 6.6, 6.42, 7.24; k.fine = .08; face(k, [(x, -8.6, 0), (x, 8.6, 0), (x, 6.95, z), (x, -6.95, z)], (1, 0, 0), "hole"); face(k, [(x, -6.95, z), (x, 6.95, z), (x1, 6.95, z), (x1, -6.95, z)], (0, 0, -1), "hole")
    face(k, [(x, -8.6, .04), (x, 8.6, .04), (x1, 8.6, .04), (x1, -8.6, .04)], (0, 0, 1), "hole", t=.03)
    for s in (1, -1): face(k, [(x, s * 8.9, 0), (x1, s * 8.9, 0), (x1, s * 7.1, z), (x, s * 7.1, z)], (0, -s, 0), "hole")
    k.fine = 1.; k.loft([[V((a, y, b)) for a, b in ((7.22, 0), (7.22, SILL), (10., SILL), (10., 0))] for y in (-4.4, 4.4)], "gun", cap0=False, cap1=False, wh=.02)
    G = Frame((0, 0, SILL), (0, 1, 0), (1, 0, 0), UP); [k.rect(G, y0, y1, 7.5, 9.75, .03, "extra", wh=.02, low=False) for y0, y1 in ((-4.0, -.05), (.05, 4.0))]
    # ---- the ramp: three plates between striped strips
    k.loft([[V((a, y, b)) for a, b in ((9.98, 0), (9.98, SILL + .01), (15., .05), (15., 0))] for y in (-4.75, 4.75)], "gun", wh=.02); a, b = V((9.98, 0, SILL + .01)), V((15., 0, .05)); G = Frame(a, (0, 1, 0), (b - a).normalized(), UP)
    for i in range(3): b0 = .10 + i * 1.62; k.rect(G, -3.72, 3.72, b0, b0 + 1.56, .035, "extra", wh=.02, low=False); [bolt(k, G, y, v, .07, .035) for y in (-3.45, 3.45) for v in (b0 + .24, b0 + 1.32)]
    for s in (1, -1): k.rect(G, *sorted((s * 3.85, s * 4.62)), .10, 4.92, .03, "stripe", wh=.015, low=False)
    # ---- the leaves, about the points (XD, +-2.1, 3.3)
    for name, s in (("tuer_r", 1), ("tuer_l", -1)):
        k.group(name); k.g["boden"] = -99; w = lambda y: s * (y - 2.1); T = [(w(.015), -3.24), (w(4.35), -3.24), (w(3.70), 3.26), (w(.015), 3.26)]; o = lambda b: 4.35 - .10 * (b + 3.24)
        k.loft([[V((x, y, b)) for y, b in T] for x in (-.62, 0)], "gun", wh=.03); F = Frame((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); m = dict(low=False, wh=.015, h0=-.02)
        P = lambda i, b0, b1: [(w(i), b0), (w(o(b0) - i - .04), b0), (w(o(b1) - i - .04), b1), (w(i), b1)]
        k.plate(F, P(.07, -3.0, -2.12), .05, "stripe", **m); k.plate(F, P(.07, -2.02, 3.2), .05, "red", **m); k.plate(F, P(.42, -1.62, 2.80), .065, "black", h0=-.02, low=False, wh=.03)
        [bolt(k, F, w(y), b, .07, .05) for y, b in ((.24, -1.85), (.24, .6), (.24, 3.0), (3.95, -1.85), (3.45, 3.0))]
        if s > 0:
            k.plate(F, P(.50, -1.54, 2.72), .09, "red", **m); k.rect(F, *sorted((w(.85), w(3.05))), -.55, 2.25, .10, "red", cut=.12, **m)
            [k.rect(F, w(1.02 + i * .235), w(1.02 + i * .235 + .11), -.35, 2.05, .106, "hole", low=False, wh=.004) for i in range(8)]
        else:
            q = P(.50, -1.54, 2.72); k.plate(F, q, .08, "rubber", **m)
            for i in range(-5, 6):      # red bars across the white, clipped to the panel
                d = i * 1.36; b = clip([(-6, -6 + d), (6, 6 + d), (6, 6.94 + d), (-6, -5.06 + d)], q)
                if len(b) > 2: k.plate(F, b, .088, "red", h0=0, low=False, wh=.006)
            c0 = (w(1.98), .55); k.tube(F(*c0, .02), F(*c0, .105), 1.12, "gun", n=32, low=False, wh=.02); k.tube(F(*c0, .02), F(*c0, .115), 1.02, "red", n=32, low=False, wh=.015)      # the round field for the race's sign


main("bunker-front-hand", D, build)
