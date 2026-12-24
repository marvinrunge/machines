"""Civilian lab 1, the room (node interior): dark blue walls, the research place in its bulging frame, the red side walls with their vents, the ceiling with its round red field and the rows of light slots, the five beams. Sheet hardware-lab-1-civilian-interior-hand; floor, terminal and gate frame come from the kit."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from zimmer import *
XB, YA, YT, XT, ZD = -9.0, 7.79, 7.0, 9.1, 6.23      # back wall, outer side walls, the front part's walls, gate wall, the front part's ceiling


def hinten(k):
    k.group("hinten", mirror=True); k.g["boden"] = -99; F = Frame((XB, 0, 0), Y, UP, X); H = 9.36; flach(k, F, [(-.1, -.03), (YA, -.03), (YA, H), (-.1, H)], "extra")
    platten(k, F, [(-3.0, .3), (YA, .3), (YA, H), (-3.0, H)], [-3.0, 3.0, 5.9, YA], [.3, 2.5, 6.7, H], [["extra"]]); leiste(k, F, -.1, YA, -.03, .26, .10, "gun")
    # the bulging frame round the research place
    P = lambda x, y, z: V((x, y, z)); O, I = 3.36, 2.47; z0, z1, z2, z3 = .30, 1.31, 5.49, 6.54; xo, xi = XB - .08, -7.76
    right = [P(xo, O, z0), P(xo, O, z3), P(xi, I, z2), P(xi, I, z1)]; top = [P(xo, -.1, z3), P(xo, O, z3), P(xi, I, z2), P(xi, -.1, z2)]; foot = [P(xo, -.1, z0), P(xo, O, z0), P(xi, I, z1), P(xi, -.1, z1)]
    leib(k, right, (1, 1, 0), "gun", share=1.); leib(k, top, (1, 0, 1), "gun", share=1.); leib(k, foot, (1, 0, -1), "gun", share=1.); G = Frame((xi, 0, 0), Y, UP, X); flach(k, G, [(-.1, z1), (I, z1), (I, z2), (-.1, z2)])

    def ecken(q, s, t0, t1):
        u0, u1 = q[0].lerp(q[1], s[0]), q[0].lerp(q[1], s[1]); v0, v1 = q[3].lerp(q[2], s[0]), q[3].lerp(q[2], s[1]); return [u0.lerp(v0, t0), u1.lerp(v1, t0), u1.lerp(v1, t1), u0.lerp(v0, t1)]
    for s in ((0, .30), (.30, .74), (.74, 1)): k.panel(ecken(right, s, .06, .94), "red", inset=.04, h=.05, out=(1, 1, 0), low=False)
    for s in ((.0, .34), (.34, .68), (.68, 1)): k.panel(ecken(foot, s, .06, .94), "red", inset=.04, h=.05, out=(1, 0, -1), low=False)
    k.panel(ecken(top, (.60, .95), .08, .92), "gun", inset=.04, h=.05, out=(1, 0, 1), low=False)
    for t in (.12, .60): k.panel(ecken(top, (.46, .76), t, t + .14), "yellow", inset=.0, h=.09, out=(1, 0, 1), low=False)
    haube = lambda s: [P(xo - .1, 1.32 * s, z3 + .10), P(xi, 1.05 * s, z2 + .05), P(xi + .10, 1.05 * s, 4.62), P(xi - .3, 1.05 * s, 4.62), P(xo - .1, 1.32 * s, z2)]; k.loft([haube(-1), haube(1)], "red", hide=(2, 3, 4), wh=.04)      # the red hood over it
    o = P(xo - .1, 0, z3 + .10); T = Frame(o, Y, (P(xi, 0, z2 + .05) - o).normalized(), (1, 0, 1)); k.plate(T, [(-.98, .22), (.98, .22), (.62, .98), (-.62, .98)], .06, "black", low=False, wh=.03)
    # instruments left and right of the desk: rows of pale and dark slots under the screens
    k.rect(G, .92, I - .10, z1 + .12, 3.02, .04, "gun", low=False, wh=.02); r = random.Random(4)
    for i in range(7): y = 1.04 + i * .19; h = .30 + .55 * r.random(); k.rect(G, y, y + .11, 2.86 - h, 2.86, .07, "lamp" if i in (1, 2, 5) else "black", low=False, wh=.012); k.rect(G, y, y + .11, 1.62, 1.72 + .22 * r.random(), .07, "steel" if i % 2 else "black", low=False, wh=.012)
    k.rect(G, 2.20, I - .04, 3.10, z2 - .05, .06, "red", low=False, wh=.02); k.rect(G, 1.12, 2.14, 4.72, 5.36, .05, "gun", low=False, wh=.02)
    for z in (4.82, 4.98, 5.14): k.rect(G, 1.2, 2.06, z, z + .10, .08, "steel", low=False, wh=.015)
    # the round vents beside it
    M = Frame(F(4.72, 4.12, 0), Y, UP, X); n = 10; R = lambda r, z: [M(r * 1.08 * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n)]
    k.loft([R(1.24, -.02), R(1.18, .24), R(.96, .26), R(.92, .05)], "red", cap0=False, cap1=False, wh=.03, soft=lambda i, j: i // n == j // n); k.loft([R(.93, -.05), R(.93, .06)], "hole", cap0=False, hide=range(n), wh=.004)
    for i in range(4): z = -.57 + .38 * i; w = math.sqrt(.90 ** 2 - z * z) * 1.06; k.rect(M, -w, w, z - .08, z + .07, .15, "steel", low=False, wh=.03, h0=.05)
    pipe(k, [F(.9, 6.75, -.1), F(.9, 6.75, .34), F(2.2, 7.9, .34), F(4.6, 7.9, .34), F(4.6, 7.9, -.1)], .24, "gun", n=6, bend=.55, seg=1, cap=(False, False), rings=[(1, .2), (1, .5), (1, .8), (2, .1), (2, .3), (2, .5), (2, .7), (2, .9)], ring="black")      # the ribbed hose


def seite(k):
    k.group("seite", mirror=True); k.g["boden"] = -99; S = Frame((0, YA, 0), X, UP, -Y); poly = [(XB, -.03), (.32, -.03), (-.37, 3.6), (-2.41, 6.66), (-5.44, 8.68), (XB, 9.38)]; flach(k, S, poly)
    platten(k, S, poly, [XB, -7.2, -5.1, -2.9, .4], [.26, 1.1, 3.5, 5.9, 9.4], [["red"]]); leiste(k, S, XB, .3, -.03, .26, .10, "gun")
    armour(k, S, [(-4.9, .55), (-.55, .55), (-.75, 3.35), (-3.1, 3.35), (-3.1, 2.7), (-4.9, 2.7)], h=.13, mat="red", gap=.03, bolts=.07, bolt_in=.3); armour(k, S, [(-8.5, 1.2), (-7.35, 1.2), (-7.35, 3.3), (-8.5, 3.3)], h=.13, mat="red", gap=.03, bolts=.05); armour(k, S, [(-8.7, 3.8), (-5.3, 3.8), (-5.3, 5.9), (-8.7, 5.9)], h=.13, mat="red", gap=.03, bolts=.07, bolt_in=.3)
    for a in (-4.35, -3.55): k.rect(S, a - .24, a + .24, 4.4, 7.0, .11, "gun", cut=.12, low=False, wh=.03); k.rect(S, a - .11, a + .11, 4.75, 6.85, .13, "hole", cut=.05, low=False, wh=.015)
    T = Frame(S(0, 0, .13), X, UP, -Y)
    for a in (-2.05, -1.30, -4.2): k.tube(T(a, .95, -.02), T(a, .95, .08), .26, "gun", n=20, low=False, wh=.02); bolt(k, T, a, .95, .07, .08)
    # the dark ribbed box in the upper corner, a tray under it
    wulst(k, S, [(-8.75, 6.35), (-5.35, 6.35), (-5.35, 7.6), (-6.1, 8.45), (-8.75, 9.0)], .30, 5, -8.6, -5.5, 6.45, 8.35)
    k.loft([[S(a, 6.0, -.02), S(a, 6.0, .30), S(a, 6.45, .52), S(a, 6.45, -.02)] for a in (-8.9, -5.2)], "extra", wh=.03); N = Frame(S(-6.0, 6.0, .30), X, V((0, -.22, .45)).normalized(), (0, -1, -.3))
    for a in (-.3, 0, .3): k.rect(N, a, a + .16, .12, .34, .03, "lamp", low=False, wh=.01)


def vorn(k):
    """the front part's wall, the step before it, half its ceiling and half the gate's wall"""
    k.group("vorn", mirror=True); k.g["boden"] = -99; S = Frame((0, YT, 0), X, UP, -Y); poly = [(.32, -.03), (XT, -.03), (XT, ZD), (-2.13, ZD), (-.37, 3.6)]; flach(k, S, poly); leiste(k, S, .34, XT, -.03, .26, .10, "gun"); P = lambda x, y, z: V((x, y, z))
    for p, q in (((.32, -.03), (-.37, 3.6)), ((-.37, 3.6), (-2.41, 6.66))): f = [P(p[0], YT, p[1]), P(p[0], YA + .02, p[1]), P(q[0], YA + .02, q[1]), P(q[0], YT, q[1])]; leib(k, f, (-1, 0, -.3), "gun", share=1.); k.panel(f, "extra", inset=.06, h=.03, out=(-1, 0, -.3), low=False)
    k.loft([[S(a, b, -.03), S(a, b, .10), S(a + .34, b, .10), S(a + .34, b, -.03)] for a, b in ((.32, .26), (-.37, 3.6), (-2.1, ZD - .02))], "gun", cap0=False, cap1=False, hide=(3, 7), wh=.03)      # the edge's rim
    armour(k, S, [(.80, .30), (2.0, .30), (2.0, 3.0), (1.5, 4.5), (1.5, 6.1), (-1.55, 6.1), (.15, 3.6)], h=.09, mat="red", gap=.03, bolts=.06, bolt_in=.28)
    schlitze(k, S, 2.4, 5.9, .55, 5.95, 5, 9, saat=7, voll=.42); k.rect(S, 2.04, 2.34, .3, 6.1, .13, "gun", h0=-.02, hide=(0, 2), wh=.03)
    armour(k, S, [(6.2, .30), (XT, .30), (XT, 3.1), (6.6, 3.1), (6.2, 2.6)], h=.09, mat="red", gap=.03, bolts=.06); armour(k, S, [(6.2, 2.7), (6.6, 3.2), (XT, 3.2), (XT, 6.15), (6.2, 6.15)], h=.09, mat="red", gap=.03, bolts=.06)
    # ceiling
    D = Frame((0, 0, ZD), X, Y, DOWN); flach(k, D, [(-2.13, -.1), (XT, -.1), (XT, YT), (-2.13, YT)], "gun"); leib(k, [P(-2.13, -.1, ZD), P(-2.13, YA, ZD), P(-2.43, YA, 6.68), P(-2.43, -.1, 6.68)], (-1, 0, -.4), "steel", share=1.)
    platten(k, D, [(-2.1, -3.), (XT, -3.), (XT, YT), (-2.1, YT)], [-2.1, 2.7, 5.4, 7.0, XT], [-3., 3., YT], [["gun", None, "gun", None]])
    rund = [(-2.05, -4.4), (-1.2, -4.4), (.7, -3.9), (1.9, -2.6), (2.35, -.9), (2.35, .9), (1.9, 2.6), (.7, 3.9), (-1.2, 4.4), (-2.05, 4.4)]; k.plate(D, rund, .10, "red", wh=.05); k.rect(D, -1.75, -1.45, -3.3, 3.3, .125, "black", low=False, wh=.02)
    for a, b in ((-.6, 3.5), (1.4, 1.6), (.2, 0)): bolt(k, D, a, b, .07, .10)
    schlitze(k, D, 2.8, 5.3, -6.7, 6.7, 3, 21, saat=3, voll=.62)
    for a, b in ((-2.5, 2.5), (2.5, YT)): armour(k, D, [(7.05, a), (XT, a), (XT, b), (7.05, b)], h=.07, mat="red", gap=.03, bolts=.06, low=False)
    # gate wall over and beside the gate
    G = Frame((XT, 0, 0), Y, UP, -X); flach(k, G, [(-.1, -.03), (YT, -.03), (YT, ZD), (-.1, ZD)]); platten(k, G, [(-2, .26), (YT, .26), (YT, ZD), (-2, ZD)], [-2, 2, 4.7, YT], [.26, 2.2, 4.55, ZD], [["red", "red", "red"]]); leiste(k, G, 3.4, YT, -.03, .26, .10, "gun")
    B = Frame((0, 3.45, 0), X, UP, Y); flach(k, B, [(6.86, -.03), (XT, -.03), (XT, 4.59), (6.86, 4.59)], "gun"); T = Frame((0, 0, 4.59), X, Y, UP); flach(k, T, [(6.86, -.1), (XT, -.1), (XT, 3.45), (6.86, 3.45)], "gun"); platten(k, B, [(7.4, .1), (XT, .1), (XT, 4.5), (7.4, 4.5)], [7.4, XT], [.1, 2.2, 4.5], [["extra"]])


def schraege(k):
    """the back part's rising ceiling"""
    k.group("schraege", mirror=True); k.g["boden"] = -99
    for i, (p, q) in enumerate((((-2.41, 6.66), (-5.44, 8.68)), ((-5.44, 8.68), (XB, 9.38)))):
        d = V((q[0] - p[0], 0, q[1] - p[1])); L = d.length; F = Frame((p[0], 0, p[1]), d.normalized(), Y, (-.2, 0, -1)); flach(k, F, [(0, -.1), (L, -.1), (L, YA + .02), (0, YA + .02)], "gun"); platten(k, F, [(0, -2.2), (L, -2.2), (L, YA), (0, YA)], [0, L], [-2.2, 2.2, 5.0, YA], [["gun"], ["steel"], ["gun"]])
        if not i:
            for y in (.7, 1.5, 3.2, 4.1): k.rect(F, .5, L - .4, y - .13, y + .13, .10, "gun", cut=.06, low=False, wh=.03); k.rect(F, .7, L - .6, y - .05, y + .05, .115, "steel", low=False, wh=.012)


def rohr(k):
    """one of the five beams under the ceiling, along y"""
    k.group("rohr"); k.g["boden"] = -99; k.tube((0, -7.84, 0), (0, 7.84, 0), .27, "rubber", n=6, cap0=False, cap1=False, wh=.03)
    for y in (-5.6, -1.9, 1.9, 5.6): k.tube((0, y - .16, 0), (0, y + .16, 0), .30, "gun", n=6, low=False, wh=.02)


def build(k): k.stripe = ((1, 1, 1), .34); hinten(k); seite(k); vorn(k); schraege(k); rohr(k)


main("hardware-lab-1-civilian-interior-hand", "innen/lab-1-civilian/raum", build)
