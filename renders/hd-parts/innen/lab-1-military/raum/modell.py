"""Military lab 1, the room (node interior): seven thick ribs a side before dark walls, light wells over them, the ribbed ceiling, the research wall with its ledges and red foot. Sheet hardware-lab-1-military-interior-hand; floor, terminal, gate frame, gauges and disc plates come from the kit."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from zimmer import *
XB, XG, YW, YR, ZD = -7.30, 7.81, 7.02, 5.08, 6.85      # research wall, gate wall, outer walls, the ribs' front, ceiling
RIPPEN = (-5.61, -3.76, -1.71, .155, 2.295, 4.38, 6.285)
P = lambda x, y, z: V((x, y, z))


def seite(k):
    """the wall behind the ribs, up into the well, with the well's own ceiling"""
    k.group("seite", mirror=True); k.g["boden"] = -99; S = Frame((0, YW, 0), X, UP, -Y); O = [(-7.4, 6.8), (-6.2, 7.62), (-2.22, 9.52), (2.22, 9.52), (6.2, 7.62), (7.9, 6.6)]; flach(k, S, [(-7.4, -.03), (7.9, -.03), *reversed(O)])
    bays = [XB, *RIPPEN, XG]; leiste(k, S, -7.4, 7.9, -.03, .30, .16, "gun")
    for i, (a, b) in enumerate(zip(bays, bays[1:])):      # between the ribs: red below, dark hoses and plates above
        a += .22; b -= .22; c = (a + b) / 2; k.rect(S, a, b, .36, 3.98, .05, "red" if i % 3 != 2 else "gun", low=False, wh=.03)
        for z in (.75, 3.6): bolt(k, S, a + .3, z, .05, .05); bolt(k, S, b - .3, z, .05, .05)
        k.rect(S, a, b, 4.05, 4.35, .10, "gun", low=False, wh=.03)
        if i in (0, 3, 6): [k.rect(S, a + .1 + .06 * abs(j - 4), b - .1 - .06 * abs(j - 4), 4.65 + j * .30, 4.86 + j * .30, .10, "gun", cut=.05, low=False, wh=.04) for j in range(9 if 0 < i < 6 else 7)]
        elif i in (1, 5): [k.tube(S(a + (b - a) * (j + .5) / 4, 4.4, .06), S(a + (b - a) * (j + .5) / 4, 8.4, .06), .13, "gun" if j % 2 else "black", n=16, low=False, wh=.01) for j in range(4)]; k.rect(S, a, b, 5.8, 6.1, .22, "gun", low=False, wh=.03)
        else: k.rect(S, a, b, 4.45, 6.3, .05, "extra", low=False, wh=.03); k.rect(S, a, b, 6.36, 8.2, .05, "extra", low=False, wh=.03); k.rect(S, c - .35, c + .35, 4.9, 5.7, .08, "black", cut=.1, low=False, wh=.03)
    # the well over the ribs: its ceiling and the face down to the room's own
    for p, q in zip(O[0:], O[1:]): d = .42; leib(k, [P(p[0], YW + .02, p[1]), P(q[0], YW + .02, q[1]), P(q[0], YR, q[1] + d), P(p[0], YR, p[1] + d)], (0, -.2, -1), "gun", share=.6)
    N = Frame((0, YR, 0), X, UP, Y); flach(k, N, [(-7.4, ZD), (7.4, ZD), (7.4, 7.25), (6.2, 8.04), (2.22, 9.94), (-2.22, 9.94), (-6.2, 8.04), (-7.4, 7.25)], "gun", share=.6)


def decke(k):
    k.group("decke", mirror=True); k.g["boden"] = -99; D = Frame((0, 0, ZD), X, Y, DOWN); flach(k, D, [(-7.4, -.1), (7.4, -.1), (7.4, YR), (-7.4, YR)], "gun"); c = [-7.35, -6.0, -3.6, -1.2, 1.2, 3.6, 6.0, 7.35]
    for a, b in zip(c, c[1:]): armour(k, D, [(a + .12, -2.6), (b - .12, -2.6), (b - .12, 2.6), (a + .12, 2.6)], h=.04, mat="gun", gap=.03, bolts=0, low=False); armour(k, D, [(a + .12, 2.6), (b - .12, 2.6), (b - .12, YR - .30), (a + .12, YR - .30)], h=.04, mat="gun", gap=.03, bolts=.05, low=False)
    for a in c[1:-1]:      # the ridges across
        q = lambda y, w, h: [D(a - w, y, -.02), D(a - w * .55, y, h), D(a + w * .55, y, h), D(a + w, y, -.02)]; k.loft([q(-.1, .20, .15), q(YR - .32, .20, .15), q(YR - .12, .16, .0)], "gun", cap0=False, cap1=False, hide=(3, 7), wh=.035); k.rect(D, a - .035, a + .035, -4.3, 4.3, .162, "steel", low=False, wh=.01)
    k.rect(D, -7.35, 7.35, YR - .13, YR - .01, .07, "gun", low=False, wh=.03)


def rippe(k):
    """one rib: its wall end at the origin, standing out to y = -1.87"""
    k.group("rippe"); k.g["boden"] = -99; w, t, c = .26, 1.87, .07; R = lambda z, d=0.: [P(-w - d, .05, z), P(-w - d, -t + c - d, z), P(-w + c, -t - d, z), P(w - c, -t - d, z), P(w + d, -t + c - d, z), P(w + d, .05, z)]
    k.loft([R(-.03), R(9.95)], "rubber", cap0=False, cap1=False, hide=(5,), wh=.025)
    for z0, z1, d in ((4.22, 4.52, .05), (-.03, .34, .05)): k.loft([R(z0, 0), R(z0 + .04, d), R(z1 - .06, d), R(z1, 0)] if z0 > 0 else [R(z0, d), R(z1 - .06, d), R(z1, 0)], "rubber", cap0=False, cap1=False, hide=[5, 11, 17], wh=.02)
    for s in (1, -1):
        F = Frame((s * w, 0, 0), Y, UP, (s, 0, 0)); k.rect(F, -1.62, -.12, .55, 4.05, .03, "rubber", cut=.10, low=False, wh=.02); k.rect(F, -1.62, -.12, 4.70, 9.6, .03, "rubber", cut=.10, low=False, wh=.02)
        k.rect(F, -1.35, -.65, 2.55, 2.95, .055, "gun", cut=.05, low=False, wh=.02); [bolt(k, F, y, z, .04, .03) for y in (-1.45, -.30) for z in (.75, 3.85, 4.9)]
    G = Frame((0, -t, 0), X, UP, -Y); k.rect(G, -.12, .12, .6, 4.0, .02, "gun", cut=.04, low=False, wh=.01); k.rect(G, -.12, .12, 4.75, 9.4, .02, "gun", cut=.04, low=False, wh=.01); k.rect(G, -.12, .12, .62, 1.0, .03, "stripe", low=False, wh=.01)


def hinten(k):
    """the research wall"""
    k.group("hinten", mirror=True); k.g["boden"] = -99; F = Frame((XB, 0, 0), Y, UP, X); flach(k, F, [(-.1, -.03), (YW, -.03), (YW, 7.2), (-.1, 7.2)], "extra"); leiste(k, F, -.1, YW, -.03, .24, .12, "gun")
    k.rect(F, -4.4, 4.4, 1.86, 6.72, .06, "extra", cut=.25, low=False, wh=.05); k.rect(F, 4.55, 4.95, 1.9, 6.75, .10, "gun", low=False, wh=.03); k.rect(F, 5.0, YW, 1.9, 6.75, .04, "extra", low=False, wh=.03)
    for i in range(6): z = 3.35 + i * .54; G = Frame(F(0, z, .06), Y, UP, X); k.tube(G(-2.65, 0, .02), G(2.65, 0, .02), .06, "steel", n=12, low=False, wh=.02)
    for a, b in ((-1.75, 1.75), (3.6, YW)): armour(k, F, [(a, .28), (b, .28), (b, 1.80), (a, 1.80)], h=.09, mat="red", gap=.03, bolts=.06, bolt_in=.26)


def tor(k):
    """the gate's wall with the slope over the gate"""
    k.group("tor", mirror=True); k.g["boden"] = -99; F = Frame((XG, 0, 0), Y, UP, -X); flach(k, F, [(3.40, -.03), (YW, -.03), (YW, 7.2), (3.40, 7.2)], "extra"); leiste(k, F, 3.78, YW, -.03, .24, .12, "gun"); k.rect(F, 3.95, 5.0, 1.9, 6.5, .06, "extra", cut=.12, low=False, wh=.04); k.rect(F, 5.1, YW, 1.9, 6.5, .04, "extra", low=False, wh=.03)
    armour(k, F, [(3.80, .28), (YW, .28), (YW, 1.80), (3.80, 1.80)], h=.09, mat="red", gap=.03, bolts=.06, bolt_in=.26); d = V((9.1 - 7.28, 0, 4.60 - 6.86)); L = d.length; G = Frame((7.28, 0, 6.86), Y, d.normalized(), (-1, 0, -.8)); flach(k, G, [(-.1, 0), (3.45, 0), (3.45, L), (-.1, L)])
    platten(k, G, [(-1.7, 0), (3.42, 0), (3.42, L), (-1.7, L)], [-1.7, 1.7, 3.42], [.05, L - .5, L], [["gun"], ["black"]]); B = Frame((0, 3.42, 0), X, UP, -Y); flach(k, B, [(7.28, 6.88), (XG, 6.88), (9.1, 4.60), (9.1, 4.5), (XG, 4.5)], "gun"); T = Frame((0, 0, 4.60), X, Y, UP); flach(k, T, [(7.76, -.1), (9.1, -.1), (9.1, 3.44), (7.76, 3.44)], "gun", share=.5)


def build(k): k.stripe = ((1, 1, 1), .34); seite(k); decke(k); rippe(k); hinten(k); tor(k)


main("hardware-lab-1-military-interior-hand", "innen/lab-1-military/raum", build)
