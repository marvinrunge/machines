"""Beacon 3, the turning head (node Turner, its own space, z from 21.45): housing, dish, feed arm. The tail fin is Beacon 1's blade (its texture too), turned to stand in the middle plane."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *
A, D, E, C, B_, P, G, H, I = (1.3, 0, 2.53), (-2.86, 1.56, 2.07), (-2.45, 2.54, .01), (.59, 2.86, .38), (2.80, 2.23, -1.75), (-.65, 2.30, -1.81), (-6.02, 0, -2.19), (-3.91, 1.87, -3.41), (-4.42, 0, -3.91); m = lambda p: (p[0], -p[1], p[2])
M = V((3.685, 0, 1.105)); NN = V((11.11, 0, 4.15)).normalized(); VV = V((-4.15, 0, 11.11)).normalized(); UU = V((0, 1, 0)); R, DEEP = 5.93, 1.66      # the dish: middle of its rim, where it looks, up, side; radius, depth


def d(r, a, h=0.): a = math.radians(a); return M + (UU * math.sin(a) + VV * math.cos(a)) * r + NN * (h - DEEP * (1 - r / R))      # a point on the dish, a from the top, h in front of it


def piece(k, r0, r1, a0, a1, h0, h1, mat, seg, **kw):
    """a part of the bowl between two radii and two angles"""
    p = [(r, a0 + (a1 - a0) * i / seg) for r in (r1, r0) for i in (range(seg + 1) if r == r1 else range(seg, -1, -1))]; k.loft([[d(r, a, h) for r, a in p] for h in (h0, h1)], mat, **{"fold": 1., **kw})


def build(k):
    k.group("kopf", mirror=True); k.g["boden"] = -99; k.mid = V((-1.2, 0, -.6)); pts = [A, D, E, C, B_, P, G, H, I, m(D), m(E), m(C), m(B_), m(P), m(H)]; a, d_, e, c, b, p, g, h, i, d2, e2, c2, b2, p2, h2 = range(15)
    side = [(c, a, b), (d_, c, a), (e, p, c), (p, c, b), (d_, e, c), (i, h, p), (g, i, h), (h, e, p), (g, h, e), (g, d_, e)]; twin_ = {d_: d2, e: e2, c: c2, b: b2, p: p2, h: h2}; mitte = [(a, d_, d2), (a, b, b2), (p, p2, b2, b), (i, p, p2), (g, d_, d2)]
    k.solid(pts, side + [tuple(twin_.get(v, v) for v in reversed(f)) for f in side] + mitte, "black", wh=.03, fold=0)
    q = lambda f: [V(pts[v]) for v in f]

    def zone(x0, x1, faces):
        """the parts of the faces between two heights along x"""
        out = []
        for f in faces:
            P_ = q(f)
            for sg, lim in ((1, x0), (-1, -x1)):
                Q = []
                for n_, v in enumerate(P_):
                    w = P_[(n_ + 1) % len(P_)]; a_, b_ = sg * v.x - lim, sg * w.x - lim
                    if a_ >= -1e-6: Q.append(v)
                    if a_ * b_ < -1e-9: Q.append(v.lerp(w, a_ / (a_ - b_)) if v.x < w.x else w.lerp(v, b_ / (b_ - a_)))
                P_ = Q
            if len(P_) > 2 and max(v.x for v in P_) - min(v.x for v in P_) > .03: out.append(P_)
        return out
    haube = [f for f in side if f not in ((i, h, p), (g, i, h))]; haube = haube + [tuple(twin_.get(v, v) for v in reversed(f)) for f in haube] + [(a, d_, d2), (g, d_, d2)]
    for x0, x1, mat, t in ((-7, -2.72, "red", .13), (-2.72, -.36, "red", .13), (-.36, 1.02, "extra", .19), (1.02, 4, "red", .13)): k.skin(zone(x0, x1, haube), t, mat, inset=.035, h0=-.03, wh=.04)
    for f in ((i, h, p), (g, i, h)): k.panel(q(f), "gun", inset=.05, h=.10, h0=-.03, bolts=.06, bolt_in=.24, wh=.03)
    k.panel(q((i, p, p2)), "gun", inset=.06, h=.10, h0=-.03, wh=.03); F = Frame((-4.35, 0, -.02), (0, 1, 0), V((-3.16, 0, -4.26)).normalized() * -1, (-.8, 0, .6)); vents(k, Frame(F(0, 0, .13), F.u, F.v, F.n), -.62, .62, -1.0, .6, n=6, h=.12, low=False)
    k.loft([ring(12, 1.95, -1.86, 15), ring(12, 1.95, -1.60, 15), ring(12, 1.7, -1.3, 15)], "steel", cap1=False, wh=.05)
    # the strut of the tail fin
    k.loft([[V((x, y, z)) for x, y in ((x0, -w), (x1, -w), (x1, w), (x0, w))] for x0, x1, w, z in ((-5.95, -4.25, .34, -2.1), (-5.75, -4.35, .26, .2), (-5.95, -4.15, .26, .55), (-5.95, -4.15, .26, .95))], "gun", cap0=False, wh=.05)
    for x in (-5.6, -4.5): bolt(k, Frame((x, .26, .75), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, .06, 0)
    # ------------------------------------------------ the dish. In front: dark bowl with bent ribs, red ring and cross, a green eye
    N = 28; full = lambda r, h: [d(r, 360 * j / N, h) for j in range(N)]
    k.loft([full(.5, -.1), full(4.9, -.1), full(4.9, 0), full(.5, 0)], "black", hide=[*range(N), *range(N, 2 * N)], cap0=False, cap1=False, wh=0); prof = [full(R - .05, -.26), full(R, -.20), full(R, .10), full(R - .12, .17), full(4.72, .17), full(4.60, -.02)]; q_ = len(prof)      # a closed ring: a loft's hidden caps would lie over the bowl and darken it
    k.solid([p_ for r in prof for p_ in r], [(i_ * N + j, i_ * N + (j + 1) % N, (i_ + 1) % q_ * N + (j + 1) % N, (i_ + 1) % q_ * N + j) for i_ in range(q_) for j in range(N)], "red", hide=range((q_ - 1) * N, q_ * N), soft=lambda i_, j: i_ % N == j % N or i_ // N == j // N, wh=.05)
    for a_ in (0, 90, 180): beam(k, a_)
    for a0 in (0, 90):
        for r in np.arange(1.25, 4.5, .46):
            t = math.degrees(math.asin(min(.9, .62 / r))); piece(k, r, r + .17, a0 + t, a0 + 90 - t, -.02, .11, "steel" if int(r / .46) % 2 else "gun", 8, low=False, wh=.035)
    c0 = d(0, 0, .02); k.loft([[c0 + (UU * math.cos(math.tau * j / 16) + VV * math.sin(math.tau * j / 16)) * r + NN * h_ for j in range(16)] for r, h_ in ((1.05, -.1), (1.05, .30), (.92, .42), (.56, .42), (.50, .30))], "red", cap0=False, wh=.05)
    k.tube(c0 + NN * .29, c0 + NN * .52, .47, "screen", n=16, r2=.30, cap0=False, low=True, wh=.06); [bolt(k, Frame(c0, UU, VV, NN), .74 * math.cos(math.radians(j)), .74 * math.sin(math.radians(j)), .055, .42) for j in range(30, 391, 60)]
    for j in range(0, 360, 30): bolt(k, Frame(d(5.33, j + 15, .17), UU, VV, NN), 0, 0, .08, 0)
    # behind: eight red plates, ribs between them, a hub
    k.loft([full(.6, -.24), full(R - .05, -.24), full(R - .05, -.14), full(.6, -.14)], "black", hide=range(N, 3 * N), cap0=False, cap1=False, wh=0)
    for j in range(8):
        a0 = j * 45 + 2.2; piece(k, 1.7, 3.75, a0 + 1.4, a0 + 39.2, -.20, -.36, "red", 3, wh=.035); piece(k, 3.82, R - .22, a0, a0 + 40.6, -.20, -.36, "red", 3, wh=.035)
        s0, s1 = d(1.3, j * 45, -.42), d(R - .5, j * 45, -.36); edge_beam(k, s0, s1, .10, "gun", out=-NN, h=.16, cap0=False)
    k.tube(c0 - NN * .1, c0 - NN * 1.1, 1.45, "gun", n=14, r2=1.05, cap0=False, wh=.06)
    # the feed: an arm from the lower rim, bent, its head looking back into the dish
    f0, f1, f2 = d(5.25, 180, .1), V((5.95, 0, -.9)), V((6.62, 0, 2.15)); edge_beam(k, f0, f1, .17, "gun", out=(1, 0, 0), h=.24); edge_beam(k, f1 - (f2 - f1).normalized() * .1, f2, .14, "gun", out=(1, 0, 0), h=.19)
    piece(k, 4.85, 5.72, 172.5, 187.5, .12, .42, "steel", 1, wh=.05); k.tube(f1 - UU * .24, f1 + UU * .24, .30, "steel", n=10, wh=.04)
    pipe(k, [f0 + V((-.15, .1, .1)), f1 + V((-.34, .1, 0)), f2 + V((-.3, .1, -.2))], .06, "rubber", n=5, bend=.4, seg=2, cap=(False, False), wh=0)
    u = V((1.96, 0, .80)).normalized(); n = V((-.80, 0, 1.96)).normalized(); K = lambda t, y, z: V((5.72, 0, 2.02)) + u * t + UU * y + n * z
    k.loft([[K(t, y, z) for y, z in ((-w_, -z_), (w_, -z_), (w_ + .10, 0), (w_, z_), (-w_, z_), (-w_ - .10, 0))] for t, w_, z_ in ((0, .24, .16), (.10, .30, .24), (1.85, .30, .24), (2.05, .22, .14))], "extra", wh=.04)
    k.rect(Frame(K(.95, 0, -.22), UU, u, -n), -.2, .2, -.5, .5, .06, "steel", low=False, wh=.02)


def beam(k, a):
    """an arm of the red cross, from the eye to the ring"""
    a0 = math.radians(a); s = UU * math.cos(a0) - VV * math.sin(a0); rows = [[d(r, a) + s * x + NN * h for x, h in ((-w_, -.02), (w_, -.02), (w_, .17), (-w_, .17))] for r, w_ in ((.8, .62), (4.8, .42))]; k.loft(rows, "red", cap0=False, cap1=False, wh=.05)


main("beacon-3-head-hand", "bau-beacon-3/kopf", build)
