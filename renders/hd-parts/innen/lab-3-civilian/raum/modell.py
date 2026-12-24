"""Civilian lab 3, the cross-shaped hall (node interior), built round its middle (y is the game's y + .13): two pairs of arms with sloping ceilings and slanting edges in black and yellow, the lantern in the middle, instrument walls at the ends, the gate wall, the dark roofs between the arms. Sheet hardware-lab-3-interior-hand; floor, columns and terminals come from the kit."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from masse import *
WAND = Frame((0, 0, 0), (0, 1, 0), UP, (1, 0, 0)); X = (1, 0, 0)


def arm(k, name, h, e, A, B, C, D, E_, seiten, streifen):
    """one arm along +x, mirrored at y = 0: ceiling C-D over the half width h, side wall over the slanting edge A-B, which is e wide; points are (x, z)"""
    k.group(name, mirror=True); k.g["boden"] = -99; W = lambda p, y: V((p[0], y, p[1])); S = Frame((0, h, 0), X, UP, (0, -1, 0)); poly = [A, B, E_, D, C] if E_[0] - B[0] > .5 else [A, B, D, C]
    leib(k, [W(p, h) for p in poly], (0, -1, 0)); lang = lambda p, q: math.dist(p, q)
    # side wall: a strong rim along the slanting edge, plates over it
    d = (V((B[0], 0, B[1])) - V((A[0], 0, A[1]))).normalized(); n_ = V((-d.z, 0, d.x)); n_ = n_ if n_.z > 0 else -n_; q = lambda p, u, y: V((p[0], y, p[1])) + n_ * u
    k.loft([[q(p, 0, h - .16), q(p, .50, h - .16), q(p, .50, h + .02), q(p, 0, h + .02)] for p in (A, B)], "gun", cap0=False, cap1=False, hide=(2, 3), wh=.035)
    m = lang(A, B); G = Frame(q(A, .25, h - .16), d, n_, (0, -1, 0))
    for i in range(int(m / 1.6)): bolt(k, G, .8 + 1.6 * i, 0, .06, 0)
    s_ = (B[1] - A[1]) / (B[0] - A[0]); up = .56 * math.sqrt(1 + s_ * s_); rand = [(A[0], A[1] + up), (B[0] + up / -s_, B[1])]      # what is left above the rim
    frei = [rand[0], rand[1], E_, D, C] if E_[0] - B[0] > .5 else [rand[0], (B[0], A[1] + up + s_ * (B[0] - A[0])), D, C]; felder(k, S, frei, seiten[0], seiten[1], h=.10, gap=.04, bolts=.075, bolt_in=.30)
    face(k, [W(A, h - .02), W(B, h - .02), W(B, h + e), W(A, h + e)], (-d.z if d.z > 0 else d.z, 0, -1), "stripe")      # the edge's broad underside
    # ceiling: red plates in the middle, a dark channel with yellow lamps at the side
    L = lang(C, D); c = (V((D[0], 0, D[1])) - V((C[0], 0, C[1]))).normalized(); F = Frame((C[0], 0, C[1]), c, (0, 1, 0), DOWN); leib(k, [F(0, -.1), F(L, -.1), F(L, h), F(0, h)], DOWN, "gun", share=1.); y1, y2 = h * .60, h * .93; a, b = L * .16, L * .84
    armour(k, F, [(0, -y1), (L * .30, -y1), (L * .30, y1), (0, y1)], h=.10, bolts=.075, low=False); armour(k, F, [(L * .72, -y1), (L, -y1), (L, y1), (L * .72, y1)], h=.10, bolts=.075, low=False); armour(k, F, [(L * .30, 2.0), (L * .72, 2.0), (L * .72, y1), (L * .30, y1)], h=.10, bolts=.075, low=False); armour(k, F, [(0, y1), (a, y1), (a, h), (0, h)], h=.10, bolts=.075, low=False); armour(k, F, [(b, y1), (L, y1), (L, h), (b, h)], h=.10, bolts=.075, low=False)
    feld(k, F, a, b, y1, h); k.rect(F, a + .05, b - .05, y1 + .04, h - .05, .03, "gun", **FERN)
    for i in range(streifen): x = a + (b - a) * (i + .5) / streifen; k.rect(F, x - .42, x + .42, y1 + .22, h - .27, .07, "black", cut=.08, low=False, wh=.02, h0=.0); k.rect(F, x - .15, x + .15, y1 + .40, h - .45, .10, "lamp", low=False, wh=.02, h0=.05)
    # the middle: a round ventilator and two hoses that swing out from it
    M = Frame(F(L * .51, 0, 0), c, (0, 1, 0), DOWN); r = 1.42; n = 10; R = lambda q, z: [M(q * math.cos(math.tau * i / n), q * math.sin(math.tau * i / n), z) for i in range(n)]; k.rect(F, L * .30 + .04, L * .72 - .04, -1.96, 1.96, .035, "gun", **FERN); feld(k, F, L * .30, L * .72, -2., 2.)
    k.loft([R(r, -.02), R(r, .24), R(r - .26, .30), R(r - .30, .04)], "red", cap0=False, cap1=False, wh=.03, soft=lambda i, j: i // n == j // n); k.loft([R(r - .29, -.1), R(r - .29, .045)], "hole", cap0=False, wh=.004)
    for i in range(7): z = -.93 + .31 * i; w = math.sqrt(max(0, 1.12 ** 2 - z * z)); k.rect(M, z - .085, z + .085, -w, w, .13, "steel", low=False, wh=.025, h0=.04)
    pipe(k, [M(-.2, r - .1, .15), M(-.2, r + .55, .30), M(-1.4, r + .75, .30), M(-2.3, .55, .30), M(-2.3, .55, -.1)], .13, "gun", n=4, bend=.75, seg=1, cap=(False, False), rings=((1, .5),))


def ende(k, name, h, d, z1, z2, unten, oben, felder_, mitte):
    """the instrument wall at an arm's end, facing +x: front at x = d from z1 to z2, its underside runs back to unten (x, z), above it a leaning plate up to oben; felder_: the bays (y0, y1); mitte: a closed plate in the middle of that half width"""
    k.group(name, mirror=True); k.g["boden"] = -99; P = lambda x, y, z: V((x, y, z)); t = .34; F = Frame((d, 0, 0), (0, 1, 0), UP, X); hh = h + .05
    leib(k, [P(d - t, -.1, z1), P(d - t, hh, z1), P(d - t, hh, z2), P(d - t, -.1, z2)], X, "gun", share=1.); face(k, [P(0, -.1, -.03), P(0, hh, -.03), P(0, hh, unten[1] + .1), P(0, -.1, unten[1] + .1)], X, "stripe")
    G = Frame((unten[0], 0, unten[1]), (0, 1, 0), V((d - unten[0], 0, z1 - unten[1])).normalized(), (1, 0, -2)); l = math.hypot(d - unten[0], z1 - unten[1]); leib(k, [G(-.1, 0), G(hh, 0), G(hh, l), G(-.1, l)], (1, 0, -2)); c = [-h * .34, h * .34, hh]
    for a, b in zip(c, c[1:]): armour(k, G, [(a, .03), (b, .03), (b, l - .05), (a, l - .05)], h=.06, bolts=.07, low=False)
    face(k, [G(-.1, -.0), G(hh, -.0), P(0, hh, unten[1]), P(0, -.1, unten[1])], DOWN, "black"); xs = sorted({0., hh, *[v for f in felder_ for v in f]}); zb, zt = z1 + .34, z2 - .62
    k.plate(F, [(-.1, z1 - .02), (hh, z1 - .02), (hh, zb), (-.1, zb)], .10, "gun", h0=-t, hide=(1, 3), wh=.035); k.plate(F, [(-.1, zt), (hh, zt), (hh, z2), (-.1, z2)], .08, "red", h0=-t, hide=(1, 3), wh=.035)      # sill and lintel run through
    k.rect(F, .1, hh - .1, z1 + .06, z1 + .24, .12, "stripe", low=False, h0=.08, wh=.015)
    for a, b in zip(xs, xs[1:]):
        if (a, b) in felder_:
            H_ = Frame((d - t, 0, 0), (0, 1, 0), UP, X); m = (a + b) / 2; w = (b - a) / 2 - .22; n = max(3, int(2 * w / .44)); zm = zb + (zt - zb) * .42
            for i in range(n):      # a row of instruments
                y = m - w + 2 * w * (i + .5) / n; u = .5 + .5 * math.sin(i * 2.4 + a * 3); k.rect(H_, y - .18, y + .18, zb + .08, zm - .05, .06, "black", low=False, wh=.012, h0=.0); k.rect(H_, y - .10, y + .10, zb + .18, zb + .30 + (zm - zb - .48) * u, .08, "screen", low=False, wh=.008, h0=.05)
            k.rect(H_, m - w, m - .06, zm + .06, zt - .34, .05, "hole", cut=.06, low=False, wh=.012, h0=.0); k.rect(H_, m + .06, m + w, zm + .06, zt - .34, .05, "hole", cut=.06, low=False, wh=.012, h0=.0); k.rect(H_, m - w, m + w, zt - .27, zt - .09, .09, "lamp", low=False, wh=.015, h0=.0)
            for s, j in ((-1, 0), (1, 1)):
                y0 = m + s * w / 2 + s * .03
                for i in range(4): v = zm + .18 + (zt - zm - .72) * i / 3; q = (w - .3) / 2 * (.35 + .65 * abs(math.sin(i * 1.7 + j * 2 + a))); k.rect(H_, y0 - (w - .3) / 2, y0 - (w - .3) / 2 + 2 * q, v, v + .13, .065, "screen", low=False, wh=.005, h0=.04)
        else:
            y0 = -b if a == 0 else a; k.rect(F, y0, b, zb, zt, .10, "red", h0=-t, hide=(0, 2), wh=.035)
            if b - y0 > 1: [bolt(k, F, y, z, .07, .10) for y in (y0 + .28, b - .28) for z in (zb + .3, zt - .3)]
    if oben: G = Frame((d + .02, 0, z2), (0, 1, 0), V((oben[0] - d - .02, 0, oben[1] - z2)).normalized(), X); l = math.hypot(oben[0] - d, oben[1] - z2); leib(k, [G(-.1, 0), G(hh, 0), G(hh, l), G(-.1, l)], X); c = [-h * .34, h * .34, hh]; [armour(k, G, [(a, .03), (b, .03), (b, l - .02), (a, l - .02)], h=.09, bolts=.075) for a, b in zip(c, c[1:])]


def tor(k):
    """the gate's wall, facing +x, mirrored at the gate's middle: leaning plates, a block in front, the gate's frame"""
    R = 7.3; k.group("tor", mirror=True); k.g["boden"] = -99; l = math.hypot(2.80, 7.5); v = V((2.80, 0, 7.5)).normalized(); F = Frame((0, 0, 0), (0, 1, 0), v, (1, 0, -.4)); leib(k, [F(-.1, -.03), F(R, -.03), F(R, l), F(-.1, l)], (1, 0, -.4)); T = 2.18; HB, ZB = 4.9, 5.89; z = 5.89 / v.z
    armour(k, F, [(HB, .1), (R, .1), (R, 3.1), (HB, 3.1)], h=.09, bolts=.07); armour(k, F, [(HB, 3.1), (R, 3.1), (R, z), (HB, z)], h=.09, bolts=.07); armour(k, F, [(-2.4, z + .05), (2.4, z + .05), (2.4, l), (-2.4, l)], h=.09, bolts=.07); armour(k, F, [(2.4, z + .05), (R, z + .05), (R, l), (2.4, l)], h=.09, bolts=.07)
    B = Frame((T, 0, 0), (0, 1, 0), UP, X); leib(k, [B(-.1, -.03), B(HB, -.03), B(HB, ZB), B(-.1, ZB)], X); k.loft([[V((x, HB + o, z)) for x, z in ((0, -.03), (T + .10, -.03), (T + .10, ZB), (T, ZB))] for o in (0, -.34)], "gun", hide=(0, 2, 3), cap1=False, wh=.035)
    k.rect(B, 3.72, HB - .36, .72, ZB - .12, .10, "red", cut=.0, wh=.03); k.rect(B, 3.72, HB - .36, .05, .68, .10, "stripe", wh=.03); [bolt(k, B, 4.13, z, .065, .10) for z in (1.0, 3.2, 5.45)]; k.rect(B, -3.66, 3.66, 5.12, ZB - .06, .10, "red", wh=.03); gitter(k, Frame((T + .10, 0, 0), (0, 1, 0), UP, X), -1.6, 1.6, 5.29, 5.66, n=3, h=.07)
    a, h, w = 2.80, 4.24, .80; Q = lambda y, zz, x: V((x, y, zz)); ring = lambda x, o: [Q(a + o, -.03, x), Q(a + o, h + o, x), Q(-.1, h + o, x)]      # the frame, standing out of the block as far as the black of the shut gate
    for i in range(2): k.loft([[Q(*p[1:], p[0]) for p in ()] or [ring(T - .02, w)[j], ring(3.05, w - .1)[j], ring(3.05, 0)[j], ring(2.6, 0)[j]] for j in (i, i + 1)], "gun", cap0=False, cap1=False, hide=(3,), wh=.035)
    N = Frame((3.05, 0, 0), (0, 1, 0), UP, X); k.rect(N, a + .16, a + .52, .2, h - .1, .03, "stripe", low=False, h0=-.02, wh=.015); k.rect(N, -.1, a - .1, h + .16, h + .52, .03, "stripe", low=False, h0=-.02, wh=.015)


def kern(k):
    """a quarter of the lantern: x to 6.2, y to 7.97, from 7.86 up to 10.92"""
    k.group("kern", mirror=True); k.g["boden"] = -99; XK, YK, ZK, Z0 = 6.2, 7.97, 10.92, 7.8; face(k, [(-.1, -.1, ZK), (XK, -.1, ZK), (XK, YK, ZK), (-.1, YK, ZK)], DOWN, "gun"); F = Frame((0, 0, ZK), X, (0, 1, 0), DOWN)
    for x0, x1 in ((-1.9, 1.9), (2.2, 5.75)):
        for y0, y1 in ((-1.55, 1.55), (1.85, 4.6), (4.9, 7.5)): k.rect(F, x0, x1, y0, y1, .05, "lamp", cut=.10, low=False, wh=.02, h0=.0)
    for x0, x1, y0, y1 in ((1.92, 2.18, -.1, YK), (5.78, XK, -.1, YK), (-.1, XK, 1.57, 1.83), (-.1, XK, 4.62, 4.88), (-.1, XK, 7.53, YK)): q = .30 if x1 - x0 < 1 else .296; k.rect(F, x0, x1, y0, y1, q, "gun", h0=-.02, hide=(0, 2) if x1 - x0 < 1 else (1, 3), wh=.03)
    G = Frame((XK, 0, 0), (0, 1, 0), UP, (-1, 0, 0)); face(k, [(XK, -.1, 9.84), (XK, YK, 9.84), (XK, YK, ZK), (XK, -.1, ZK)], (-1, 0, 0), "stripe"); face(k, [(XK, 6.89, Z0), (XK, YK, Z0), (XK, YK, 9.84), (XK, 6.89, 9.84)], (-1, 0, 0), "stripe")
    face(k, [(-.1, YK, 9.82), (XK, YK, 9.82), (XK, YK, ZK), (-.1, YK, ZK)], (0, -1, 0), "stripe"); face(k, [(5.38, YK, Z0), (XK, YK, Z0), (XK, YK, 9.82), (5.38, YK, 9.82)], (0, -1, 0), "stripe")


def zwickel(k):
    """the dark roof between two arms: corner at 6.2, 7.97, falling to the floor both ways"""
    k.group("zwickel"); k.g["boden"] = -99; k.fine = .7; A, B, C = V((6.2, 7.95, 7.90)), V((16.505, 7.95, -.03)), V((6.2, 21.133, -.03)); n = (B - A).cross(C - A).normalized(); n = n if n.z < 0 else -n; u = V((B.x - C.x, B.y - C.y, 0)).normalized(); o = (B + C) / 2; v = n.cross(u); v = v if v.z > 0 else -v; F = Frame(o, u, v, n); p = lambda q: ((q - o).dot(u), (q - o).dot(v)); T = [p(A), p(B), p(C)]
    face(k, [A, B, C], n, "black"); hs = [0, 2.2, 4.9, 20]
    for i, (z0, z1) in enumerate(zip(hs, hs[1:])):
        s = cut(T, 1, z0 + .04, z1)
        for a, b in ((-20, -3.4), (-3.4, 0), (0, 3.4), (3.4, 20)) if i < 2 else ((-20, 0), (0, 20)):
            q = cut(s, 0, a, b)
            if len(q) > 2 and max(x for x, y in q) - min(x for x, y in q) > .9: armour(k, F, q, h=.06, mat="gun", gap=.05, bolts=.07, low=False)
    for x in (-3.4, 0, 3.4): t = [y for y in (cut(T, 0, x - .01, x + .01))]; m = max(y for a, y in t); k.rect(F, x - .16, x + .16, .1, m - .35, .26, "gun", h0=-.02, wh=.03)
    k.fine = 1.; q = lambda P: A + (P - A) * .952; b_, c_ = q(B), q(C); face(k, [V((b_.x, b_.y, -.03)), V((c_.x, c_.y, -.03)), c_, b_], V((-u.y, u.x, 0)) if V((-u.y, u.x, 0)).dot(A - o) > 0 else V((u.y, -u.x, 0)), "gun")      # a skirting before the foot: the sun leaves a bright strip on the floor there


def build(k):
    k.stripe = ((1, 1, 1), .55)
    arm(k, "armx", 6.91, 1.06, (6.2, 7.90), (16.44, -.03), (6.2, 9.86), (18.33, 7.48), (21.15, -.03), ([5, 9.4, 13.4, 17.0, 22], ["red", "red", "extra", "red"]), 5)
    arm(k, "army", 5.40, .80, (7.97, 7.90), (21.05, -.03), (7.97, 9.84), (21.08, 3.55), (21.08, -.03), ([7, 11.6, 15.0, 18.3, 22], ["red", "extra", "red", "red"]), 5)
    ende(k, "west", 6.91, 2.03, 1.45, 5.41, (.08, .28), (2.80, 7.50), [(0., 2.15), (2.65, 6.6)], 0); ende(k, "nord", 5.40, 2.49, 1.47, 4.86, (.56, .30), None, [(2.15, 5.1)], 0)
    tor(k); kern(k); zwickel(k)


main("hardware-lab-3-interior-hand", "innen/lab-3-civilian/raum", build)
