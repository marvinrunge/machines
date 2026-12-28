"""Military Factory 3: the side wall with the big fan and a niche with a riser (node fam3e, both sides), the fan's wheel (nodes fan01, fan02), the foot of the chimney (node Chim)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory3"); from masse import *


def side(k):
    F, q, H = S.F, S.q, S.H; S.body(k); f0, f1, g0, g1 = .72, 4.74, 1.02, 5.08      # the fan's housing: its place on the wall
    plinth(k, (S.x0, -S.hp, 0), (S.x0, S.hp, 0), (1, 0, 0), h=.72, t=.26); up = cut(q, 1, g1 + .06, H - .05)
    for a, b in ((None, -1.2), (-1.2, 2.6), (2.6, None)): armour(k, F, cut(up, 0, a, b), h=.17, bolts=.08)
    mid = cut(q, 1, .70, g1 + .06); armour(k, F, cut(mid, 0, f1 + .02, None), h=.17, bolts=.08); armour(k, F, cut(mid, 0, -.9, f0 - .02), h=.17, bolts=.08, bolt_in=.28); armour(k, F, cut(mid, 0, None, -4.15), h=.17, bolts=.08, bolt_in=.28)
    # the niche: a dark field in a frame, a thick riser and a thin one
    N = [(-4.15, .02), (-.9, .02), (-.9, 4.25), (-1.65, 5.08), (-3.4, 5.08), (-4.15, 4.25)]; k.plate(F, shrink(N, .03), .06, "black", h0=-.03, wh=.02); i = shrink(N, .30)
    for a in range(1, 6): k.loft([[F(*c, h) for c in (N[a], N[(a + 1) % 6], i[(a + 1) % 6], i[a])] for h in (-.03, .30)], "gun", cap0=False, wh=.04)
    pipe(k, [F(-2.35, .05, .72), F(-2.35, 3.75, .60), F(-2.35, 3.75, -.1)], .36, "gun", n=12, bend=.85, seg=4, rings=((0, .30), (0, .68)), cap=(False, False)); pipe(k, [F(-3.35, .05, .55), F(-3.35, 2.65, .42), F(-3.35, 2.65, -.1)], .17, "steel", n=8, bend=.35, rings=((0, .5),), cap=(False, False)); k.rect(F, -1.62, -1.38, 1.3, 3.6, .14, "lamp", h0=.02, wh=.02, low=False)
    # the fan's housing: a thick frame, dark inside, seven slats before the wheel
    O = lambda d, h: [F(a, b, h) for a, b in ((f0 + d, g0 + d), (f1 - d, g0 + d), (f1 - d, g1 - d), (f0 + d, g1 - d))]
    k.loft([O(0, -.03), O(0, .72), O(.10, .84), O(.30, .84), O(.38, .76), O(.38, .06)], "gun", cap0=False, cap1=False, wh=.04); k.plate(F, [(f0 + .3, g0 + .3), (f1 - .3, g0 + .3), (f1 - .3, g1 - .3), (f0 + .3, g1 - .3)], .10, "hole", h0=-.03, wh=.004)
    for j in range(7): b = g0 + .38 + (g1 - g0 - .76) * (j + .5) / 7; k.loft([[F(a, b + y, h) for y, h in ((-.10, .66), (.02, .66), (.10, .80), (-.02, .80))] for a in (f0 + .34, f1 - .34)], "steel", cap0=False, cap1=False, wh=.02)
    for a in (f0 + .19, f1 - .19):
        for b in (g0 + .19, g1 - .19): bolt(k, F, a, b, .07, .84)
    corner_beam(k, S, side=1)


def wheel(k):
    """the fan's own space: its axis is y; both faces look the same"""
    k.tube((0, -.13, 0), (0, .13, 0), .30, "steel", n=12, wh=.04); R = 1.34
    for i in range(6): a = math.tau * i / 6; u, v = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a))); q = [(.24, -.13, -.10), (R, -.40, -.13), (R, .30, .12), (.24, .13, .10)]; k.loft([[u * r + v * w + V((0, y + d, 0)) for r, w, y in q] for d in (-.025, .025)], "gun", wh=.012)


def build(k): k.stripe = ((.001, 1, 1), .62); k.group("seite"); side(k); k.group("rad"); wheel(k); k.group("fuss", mirror=True); T.faces(k, 0, 9.2, lo=0, hi=3 * KH); [kurs(k, i) for i in range(3)]; T.side(k, 0, (-8.1, -7.9), lo=2 * KH, hi=3 * KH)


main("military-factory-3-side-hand", FO + "seite", build)
turned(FO + "seite", "seite", "seite1", 72, MITTE); turned(FO + "seite", "seite", "seite2", -72, MITTE, True)
