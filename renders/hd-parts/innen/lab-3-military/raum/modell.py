"""Military lab 3, the hall (node interior): the high nave with its red and grey panels, the end walls with the research places, the low aisles, the barred chambers under the hipped roofs, the two deep niches opposite the gate, the gate's wall. Sheet hardware-lab-3-military-interior-hand; floor, terminals, gate frame, disc plates and gauges come from the kit."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from zimmer import *
P = lambda x, y, z: V((x, y, z)); N, ZD, ZA, A, E_ = 5.12, 8.87, 6.68, 5.98, 16.02      # nave: half width, ceiling; aisle: ceiling, where its slope begins; the nave's end
AX, AY, KX = 8.235, 18.15, 14.62      # aisle's outer edge, foot of the end slope, foot of the chambers' slope
SL = ZA / (AY - A)


def schiff(k):
    """half the nave along +x, mirrored at y = 0: ceiling, end slope, end wall, upper side wall"""
    k.group("schiff", mirror=True); k.g["boden"] = -99; D = Frame((0, 0, ZD), X, Y, DOWN); K = 10.6; flach(k, D, [(-.05, -.1), (K, -.1), (K, N), (-.05, N)], "gun")
    platten(k, D, [(-.05, -2.6), (K, -2.6), (K, N), (-.05, N)], [-.05, 4.3, 7.3, K], [-2.6, 2.6, N], [["red"]], h=.06, bolts=.07); k.rect(D, .6, 3.7, -.9, .9, .08, "red", cut=.15, low=False, wh=.03)
    d = V((E_ - K, 0, 4.76 - ZD)); L = d.length; F = Frame((K, 0, ZD), Y, d.normalized(), (-1, 0, -1)); flach(k, F, [(-.1, 0), (N, 0), (N, L), (-.1, L)], "extra")
    for a, b in ((-1.65, 1.65), (3.4, N)): armour(k, F, [(a, .12), (b, .12), (b, 2.55), (a, 2.55)], h=.09, mat="red", gap=.03, bolts=.07)
    k.rect(F, -5.0, 5.0, 2.62, 2.86, .12, "gun", low=False, wh=.03); platten(k, F, [(-1.7, 2.9), (N, 2.9), (N, L), (-1.7, L)], [-1.7, 1.7, N], [2.9, L], [["extra"]]); G = Frame((E_, 0, 0), Y, UP, -X); z0 = 1.06; flach(k, G, [(-.1, z0), (N, z0), (N, 4.78), (-.1, 4.78)], "extra")
    k.rect(G, -4.95, 4.95, 1.25, 4.7, .05, "extra", cut=.15, low=False, wh=.04)
    for i in range(6): z = 1.62 + i * .50; T = Frame((E_ - .05, 0, 0), Y, UP, -X); k.tube(T(-4.5, z, .02), T(4.5, z, .02), .06, "steel", n=12, low=False, wh=.02)
    # side wall over the aisle's roof
    S = Frame((0, N, 0), X, UP, -Y); g = lambda a: ZA - (a - A) * SL - .06; poly = [(-.05, ZA - .06), (A, ZA - .06), (E_, g(E_)), (E_, 4.78), (K, ZD), (-.05, ZD)]; flach(k, S, poly, "extra"); k.loft([[S(a, b, -.05), S(a, b, .10), S(a, b + .26, .10), S(a, b + .26, -.05)] for a, b in ((-.05, ZA - .06), (A, ZA - .06), (E_, g(E_)))], "gun", cap0=False, cap1=False, hide=(3, 7), wh=.03)
    k.rect(S, -.05, 10.7, 8.62, ZD, .10, "gun", low=False, wh=.03); c = [-.05, 1.35, 3.25, 6.95, 8.65, 11.6]
    for i, (a, b) in enumerate(zip(c, c[1:])): q = cut(poly, 1, 6.98, 8.60); q = cut(q, 0, a, b); i % 2 == 0 and armour(k, S, q, h=.09, mat="red", gap=.03, bolts=.06, bolt_in=.28)
    q = cut(cut(poly, 0, 6.3, E_ - .1), 1, None, 6.9); q = [(a, max(b, g(a) + .30)) for a, b in q]; armour(k, S, q, h=.05, mat="extra", gap=.05, bolts=.06, low=False)
    for i in range(4): z = 3.1 + i * .62; a = A + (ZA - z) / SL + .75; k.tube(S(max(a, 9.5), z, .07), S(E_ - .6, z, .07), .06, "steel", n=12, low=False, wh=.02)


def fluegel(k):
    """one long side towards +x, mirrored at y = 0: the aisle's roof and slope, the bars, the chamber behind them"""
    k.group("fluegel", mirror=True); k.g["boden"] = -99; I = N - .04; D = Frame((0, 0, ZA), X, Y, DOWN); flach(k, D, [(I, -.1), (AX + .25, -.1), (AX + .25, A), (I, A)]); platten(k, D, [(I, -2.9), (AX + .25, -2.9), (AX + .25, A), (I, A)], [I, AX + .25], [-2.9, 0, 2.9, A], [["extra"]], bolts=.06)
    s = V((0, AY - A, -ZA)); L = s.length; F = Frame((0, A, ZA), X, s.normalized(), (0, -1, -1)); flach(k, F, [(I, 0), (AX, 0), (AX, L + .1), (I, L + .1)]); platten(k, F, [(I, 0), (AX, 0), (AX, L), (I, L)], [I, AX], [0, 2.6, 5.6, 8.4, 11.2, L], [["extra"]], bolts=.06); k.rect(F, 6.0, 7.3, 3.2, 4.7, .08, "gun", cut=.2, low=False, wh=.03); k.rect(F, 5.7, 6.2, 9.0, 9.6, .09, "red", cut=.12, low=False, wh=.03)
    t = (16.05 - A) / (AY - A) * L; flach(k, F, [(-.05, t), (I, t), (I, L + .1), (-.05, L + .1)]); platten(k, F, [(-.05, t), (I, t), (I, L), (-.05, L)], [-.05, 1.8, I], [t, L], [["extra"]], bolts=0)
    # chamber: slope to the side, hip, slope to the end; the wall towards the middle
    T = P(AX, A, ZA); a, b, c = P(KX, A, -.02), P(KX, 12.75, -.02), P(AX, AY, -.02); k.fine = .75; grat(k, [T + V((0, .1, 0)), c], (.3, -1, -1), w=.11, h=.07)
    for q in ((T, a, b), (T, b, c)):
        n = (q[1] - q[0]).cross(q[2] - q[0]).normalized(); n = n if n.z < 0 else -n; leib(k, q, n, "black", share=.8); u = (q[2] - q[1]).normalized(); v = n.cross(u); v = v if v.z > 0 else -v; G = Frame(q[1], u, v, n); poly = [((p - q[1]).dot(u), (p - q[1]).dot(v)) for p in (q[1], q[2], q[0])]; h = max(p[1] for p in poly); platten(k, G, poly, [min(p[0] for p in poly), 4.0, max(p[0] for p in poly)], [0, h * .34, h * .68, h], [["extra"]], bolts=.06)
    W = Frame((0, A, 0), X, UP, Y); w = [(AX, -.03), (KX, -.03), (AX, ZA)]; leib(k, [W(*p) for p in w], Y, "black", share=.8); platten(k, W, w, [AX, 11.0, KX], [0, 2.4, ZA], [["extra"]], bolts=0); k.fine = 1.
    # a post at the corner, the red cap over it, the rail and the bars
    H = 3.36; e = lambda y: min(H, ZA - (y - A) * SL - .04); y1 = 12.02; k.box((AX - .17, A - .10, -.03), (AX + .17, A + .32, ZA + .02), "gun", cap0=False, cap1=False, wh=.03); X_ = Frame((AX - .17, 0, 0), Y, UP, -X); k.rect(X_, A - .02, A + .24, .5, 1.6, .02, "stripe", low=False, wh=.01); K = Frame(F(7.85, .62, 0), X, F.v, F.n); k.tube(K(0, 0, -.02), K(0, 0, .12), .34, "red", n=10, cap0=False, r2=.30, wh=.03)
    k.loft([[P(x, y, e(y) - d) for x, d in ((AX - .15, 0), (AX - .15, .42), (AX + .12, .42), (AX + .12, 0))] for y in (A + .3, y1, 17.35)], "gun", cap0=False, cap1=False, wh=.03); k.loft([[P(x, y, z) for x, z in ((AX - .15, 0), (AX - .15, .34), (AX + .12, .34), (AX + .12, 0))] for y in (A + .3, 17.5)], "gun", cap0=False, cap1=False, hide=(3,), wh=.03)
    n = 18
    for i in range(n):
        y = A + .3 + (17.1 - A) * (i + .5) / n; top = e(y) - .3
        if top < .5: continue
        q = lambda z: [P(AX + .06, y - .10, z), P(AX - .08, y - .055, z), P(AX - .08, y + .055, z), P(AX + .06, y + .10, z)]; k.fine = .8; k.loft([q(.2), q(top)], "gun", cap0=False, cap1=False, hide=(3,), wh=.02); k.fine = 1.


def west(k):
    """the wall opposite the gate, facing +x, mirrored at its middle: two niches with slats below and a leaning red roof"""
    k.group("west", mirror=True); k.g["boden"] = -99; F = Frame((0, 0, 0), Y, UP, X); R = 6.4; a, b, h, zt = .65, 5.07, 2.62, 5.08; r = lambda y0, y1, z0, z1: [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]; flach(k, F, r(-.1, a, -.03, ZA + .02), "extra"); flach(k, F, r(b, R, -.03, ZA + .02), "extra"); flach(k, F, r(a, b, zt, ZA + .02), "extra")
    k.rect(F, -.5, .5, .35, 6.4, .05, "extra", cut=.1, low=False, wh=.03); k.rect(F, a, b, zt + .22, 6.4, .05, "extra", cut=.1, low=False, wh=.03); leiste(k, F, -5.9, 5.9, -.03, .24, .10, "gun")
    M = [(a, h), (b, h), (b, zt), (a, zt)]; k.loft([[F(x - s * .16 * (1 if x < 2 else -1), z + (t if z > 4 else -t), d) for d in (-.05, .12) for s, t in ((0, 0),)] + [F(x + .2 * (1 if x > 2 else -1), z + (.2 if z > 4 else -.2), d) for d in (.12, -.05)] for x, z in [*M, M[0]]], "gun", cap0=False, cap1=False, wh=.03)      # the rim round each opening
    # inside: tapering sides, roof, back; the slats' block below
    t = -2.36; A1, B1 = 1.95, 3.85; q = lambda x, y, z: P(x, y, z); leib(k, [q(0, a, 0), q(t, A1, 0), q(t, A1, 2.56), q(0, a, zt)], (0, 1, 0), "gun", share=1.); leib(k, [q(0, b, 0), q(t, B1, 0), q(t, B1, 2.56), q(0, b, zt)], (0, -1, 0), "gun", share=1.); leib(k, [q(t, A1, 0), q(t, B1, 0), q(t, B1, 2.6), q(t, A1, 2.6)], X, "black", share=.7)
    k.panel([q(0, a, .3), q(t, A1, .3), q(t, A1, 2.5), q(0, a, zt - .1)], "gun", inset=.12, h=.05, out=(0, 1, 0), low=False); k.panel([q(0, b, .3), q(t, B1, .3), q(t, B1, 2.5), q(0, b, zt - .1)], "gun", inset=.12, h=.05, out=(0, -1, 0), low=False)
    roof = [q(0, a, zt), q(0, b, zt), q(t, B1, 2.56), q(t, A1, 2.56)]; leib(k, roof, (1, 0, -1), "black", share=1.); G = Frame(q(0, (a + b) / 2, zt), Y, V((t, 0, 2.56 - zt)).normalized(), (1, 0, -1)); poly = [((p - G.o).dot(G.u), (p - G.o).dot(G.v)) for p in roof]; platten(k, G, poly, [-2.3, -.75, .75, 2.3], [0, 1.5, 3.5], [["gun", "red", "gun"], ["gun", "red", "gun"]], bolts=.06)
    leib(k, [q(-.03, a, h - .1), q(-.03, b, h - .1), q(-.60, b, h - .1), q(-.60, a, h - .1)], UP, "gun", share=1.); feld(k, F, a, b, .2, h, "hole", h=-.05); n = 7; p = (h - .55) / n
    for i in range(n): z = .32 + p * i; k.loft([[F(y, z + p * .10, .06), F(y, z + p * .80, .02), F(y, z + p * .62, -.06), F(y, z, -.05)] for y in (a, b)], "gun", cap0=False, cap1=False, hide=(2, 3, 6, 7), wh=.025)
    for y in (a + .12, b - .12): k.rect(F, y - .14, y + .14, .24, h - .15, .10, "gun", h0=-.05, hide=(0, 2), wh=.025)


def tor(k):
    """the gate's wall, facing +x, mirrored at the gate's middle"""
    k.group("tor", mirror=True); k.g["boden"] = -99; F = Frame((0, 0, 0), Y, UP, X); flach(k, F, [(-.1, -.03), (6.0, -.03), (6.0, ZA + .02), (-.1, ZA + .02)], "extra"); k.rect(F, 3.85, 5.8, .4, 6.4, .06, "extra", cut=.12, low=False, wh=.04); leiste(k, F, 3.75, 5.95, -.03, .24, .10, "gun")
    armour(k, F, [(-1.7, 5.02), (1.7, 5.02), (1.7, 6.5), (-1.7, 6.5)], h=.08, mat="red", gap=.03, bolts=.06); armour(k, F, [(1.7, 5.02), (3.8, 5.02), (3.8, 6.5), (1.7, 6.5)], h=.05, mat="gun", gap=.03, bolts=.06, low=False)
    B = Frame((0, 3.62, 0), X, UP, Y); flach(k, B, [(0, -.03), (.96, -.03), (.96, 4.9), (0, 4.9)], "gun", share=.6); T = Frame((0, 0, 4.9), X, Y, UP); flach(k, T, [(0, -.1), (.96, -.1), (.96, 3.62), (0, 3.62)], "gun", share=.6); gitter(k, F, 4.2, 5.5, 2.2, 4.2, n=8, h=.10)


def balken(k):
    """one of the four beams across the nave, along x"""
    k.group("balken"); k.g["boden"] = -99; r = .53; k.tube((-5.17, 0, 0), (5.17, 0, 0), r, "rubber", n=6, turn=.5, cap0=False, cap1=False, wh=.04)
    for x in (-3.6, -2.0, 2.0, 3.6): k.tube((x - .11, 0, 0), (x + .11, 0, 0), r + .035, "gun", n=6, turn=.5, low=False, wh=.025)
    for x in (-5.17, 5.17): s = 1 if x > 0 else -1; k.tube((x, 0, 0), (x - s * .16, 0, 0), .72, "gun", n=8, turn=.5, cap0=False, cap1=True, r2=.66, wh=.03)


def build(k): k.stripe = ((1, 1, 1), .34); schiff(k); fluegel(k); west(k); tor(k); balken(k)


main("hardware-lab-3-military-interior-hand", "innen/lab-3-military/raum", build)
