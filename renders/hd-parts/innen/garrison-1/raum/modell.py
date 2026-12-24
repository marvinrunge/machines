"""Garrison 1, the hall (node interior): the walls with their belt that stands out at half height and runs out towards the corners, the two gantries, the gate wall, the boxed corners. Sheet interior-garrison-1-hand; floor, ceiling, lamps and pipes come from the kit."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from masse import *
Z1, Z2, Z3, Z4, ZT = 1.70, 4.62, 7.42, 9.64, 9.80


def fuss(k, F, x0, x1):
    """the guard rail, painted black and yellow only for a short piece in its middle, as the original's dull patches"""
    k.rect(F, x0 + .03, x1 - .03, .06, .66, .13, "extra", h0=-.02, wh=.03); c, l = (x0 + x1) / 2, min(.95, (x1 - x0) * .28); k.rect(F, c - l, c + l, .18, .54, .15, "stripe", low=False, h0=.08, wh=.015)


def wand(k, name, d, B, W, R, cuts, unten, mitte, oben, rohre=3, wappen=False):
    """facing +x: outer plane x = 0, the belt d deep over the half length B, run out at W, the room's corner at R; mirrored at y = 0"""
    k.group(name, mirror=True); P = lambda x, y, z: V((x, y, z)); s1, s2 = math.hypot(d, Z2 - Z1), math.hypot(d, Z4 - Z3); X = (1, 0, 0)
    leib(k, [P(0, -.1, -.03), P(0, R, -.03), P(0, R, Z1), P(0, -.1, Z1)], X); leib(k, [P(0, W, Z1), P(0, R, Z1), P(0, R, ZT), P(0, W, ZT)], X); leib(k, [P(0, -.1, Z4), P(0, W, Z4), P(0, W, ZT), P(0, -.1, ZT)], X)
    leib(k, [P(0, -.1, Z1), P(0, W, Z1), P(d, B, Z2), P(d, -.1, Z2)], (1, 0, -1)); leib(k, [P(d, -.1, Z2), P(d, B, Z2), P(d, B, Z3), P(d, -.1, Z3)], X); leib(k, [P(d, -.1, Z3), P(d, B, Z3), P(0, W, Z4), P(0, -.1, Z4)], (1, 0, 1)); leib(k, [P(0, W, Z1), P(d, B, Z2), P(d, B, Z3), P(0, W, Z4)], (W - B, d, 0))
    F0 = WAND; F1 = Frame((0, 0, Z1), (0, 1, 0), V((d, 0, Z2 - Z1)).normalized(), (1, 0, -1)); F2 = Frame((d, 0, 0), (0, 1, 0), UP, X); F3 = Frame((d, 0, Z3), (0, 1, 0), V((-d, 0, Z4 - Z3)).normalized(), (1, 0, 1)); m = [-cuts[0], *cuts]
    for x0, x1 in zip([-cuts[0], *cuts], [*cuts, R]): feld(k, F0, x0, x1, .68, Z1)
    feld(k, F0, W, R, Z1, 7.6)
    for x0, x1 in zip([-cuts[0], *cuts], [*cuts, R]):      # foot: a guard rail in black and yellow, plates above it
        fuss(k, F0, x0, x1); k.rect(F0, x0 + .03, x1 - .03, .72, Z1 - .04, .06, "extra", **{**FERN, "wh": .025})
        for x in (x0 + .3, x1 - .3): bolt(k, F0, x, 1.50, .055, .06)
    trapez = [(-W, 0), (W, 0), (B, s1), (-B, s1)]; o1 = felder(k, F1, cut(trapez, 1, .02, s1 - .03), m, unten); o2 = felder(k, F2, [(-B, Z2 + .03), (B, Z2 + .03), (B, Z3 - .03), (-B, Z3 - .03)], m, mitte, h=.10); felder(k, F3, cut([(-B, 0), (B, 0), (W, s2), (-W, s2)], 1, .03, s2 - .02), m, oben)
    E_ = V((-d, W - B, 0)); l = E_.length; Q = Frame((d, B, 0), E_.normalized(), UP, (W - B, d, 0)); armour(k, Q, [(0, Z2), (l, Z1), (l, Z4), (0, Z3)], h=.08, mat="extra", gap=.06, bolts=.07); k.plate(Q, [(l * .20, Z2 + .35), (l * .50, Z2 - .05), (l * .50, Z3 + .1), (l * .20, Z3 - .35)], .12, "gun", low=False, wh=.03, h0=.05)
    for z0, z1, mat in ((Z1 + .05, 4.55, "extra"), (4.65, 7.55, "extra")): armour(k, F0, [(W + .05, z0), (R - .12, z0), (R - .12, z1), (W + .05, z1)], h=.08, mat=mat, bolts=.07, low=False)
    for q in o1: x0, x1 = min(p[0] for p in q) + .3, max(p[0] for p in q) - .3; feld(k, F1, x0 - .28, x1 + .28, .06, s1 - .06), gitter(k, F1, x0, x1, .42, s1 - .42, n=8, h=.12, frame="extra")      # slats
    for q in o2:      # cables and small screens on the belt
        x0, x1 = min(p[0] for p in q) + .1, max(p[0] for p in q) - .1; feld(k, F2, x0 - .08, x1 + .08, Z2 + .04, Z3 - .04); k.rect(F2, x0, x1, Z2 + .1, Z3 - .1, .035, "gun", **FERN); n = max(1, int((x1 - x0) / 1.5)); w = (x1 - x0) / n
        for i in range(rohre): z = Z2 + .42 + i * .30; k.tube(F2(x0 - .1, z, .10), F2(x1 + .1, z, .10), .10, ("steel", "black", "gun")[i % 3], n=6, turn=.5, cap0=False, cap1=False, wh=.012)
        for i in range(n):
            c = x0 + w * (i + .5); rahmen(k, F2, c - .48, c + .48, 6.05, 6.95, .10, .12, "extra", low=False); k.rect(F2, c - .48, c + .48, 6.05, 6.95, .05, "hole" if i % 2 else "screen", **FERN)
            for j in range(4): k.rect(F2, c - .40, c + .40 - .13 * j, 6.17 + .17 * j, 6.24 + .17 * j, .07, "steel" if i % 2 else "hole", low=False, wh=.005, h0=.03)
    if wappen: rahmen(k, F2, -1.95, 1.95, 4.82, 7.34, .17, .32, "steel", h0=.02, tief=.08); k.rect(F2, -1.96, 1.96, 4.8, 7.36, .05, "gun", **FERN)      # the emblem's frame


def tor(k):
    """the gate's wall, facing +x, mirrored at the gate's middle"""
    A, H_, R = 5.96, 7.61, 16.75; k.group("tor", mirror=True); k.g["boden"] = -99; F = WAND; q = lambda y0, y1, z0, z1: [(0, y0, z0), (0, y1, z0), (0, y1, z1), (0, y0, z1)]; X = (1, 0, 0)
    leib(k, q(A, R, -.03, ZT), X); leib(k, q(-.1, A, H_, ZT), X); face(k, [(-.90, A, -.03), (.0, A, -.03), (.0, A, H_), (-.90, A, H_)], (0, -1, 0), "rubber"); face(k, [(-.90, -.1, H_), (-.90, A, H_), (0, A, H_), (0, -.1, H_)], DOWN, "rubber")
    k.plate(F, [(A + .02, .0), (A + .62, .0), (A + .62, H_ + .55), (A + .10, H_ + .62), (-.1, H_ + .62), (-.1, H_ + .02), (A + .02, H_ + .02)], .22, "gun", wh=.04)      # the gate's frame, one piece round the corner
    k.rect(F, A + .15, A + .49, .25, H_ + .1, .245, "stripe", low=False, h0=.18, wh=.02); k.rect(F, -.1, A - .1, H_ + .15, H_ + .47, .245, "stripe", low=False, h0=.18, wh=.02); c = [A + .66, 9.65, 12.70, R]
    for x0, x1 in zip(c, c[1:]):
        feld(k, F, x0, x1, .68, 2.1); feld(k, F, x0, x1, 7.42, ZT)
        fuss(k, F, x0, x1); armour(k, F, [(x0, .72), (x1, .72), (x1, 2.05), (x0, 2.05)], h=.07, mat="rubber", bolts=.06, low=False)
        armour(k, F, [(x0, 4.55), (x1, 4.55), (x1, 7.40), (x0, 7.40)], h=.10, mat="rubber", bolts=.07); armour(k, F, [(x0, 7.48), (x1, 7.48), (x1, ZT - .06), (x0, ZT - .06)], h=.08, mat="rubber", bolts=.07, low=False)
    armour(k, F, [(c[2], 2.12), (R, 2.12), (R, 4.48), (c[2], 4.48)], h=.09, mat="rubber", bolts=.07); gitter(k, Frame((.10, 0, 0), (0, 1, 0), UP, X), 7.2, 9.0, 5.2, 6.7, n=7)
    armour(k, F, [(-2.0, 8.30), (2.0, 8.30), (2.0, ZT - .06), (-2.0, ZT - .06)], h=.09, mat="rubber", bolts=.07); armour(k, F, [(2.0, 8.30), (6.6, 8.30), (6.6, ZT - .06), (2.0, ZT - .06)], h=.09, mat="rubber", bolts=.07)


def gantry(k):
    """half a gantry seen from +x: its side and half its underside; two of them, one turned round, make it whole"""
    k.group("bogen", mirror=True); k.g["boden"] = -99; X = 1.25; b = 1.15; W = 16.9; path = [(15.45, -.03), (15.45, 2.75), (14.60, 4.50), (14.60, 6.00), (13.30, 7.35), (-.1, 7.35)]; inner = [(15.80, -.03), (15.80, 2.85), (14.98, 4.60), (14.98, 6.18), (13.48, 7.72), (-.1, 7.72)]; S = Frame((b, 0, 0), (0, 1, 0), UP, (1, 0, 0))
    k.fine = .3; k.plate(S, [*path, (-.1, 9.82), (W, 9.82), (W, -.03)], .0, "black", h0=-.2, hide=range(9), wh=.01); k.fine = 1.
    for i in range(5): k.loft([[V((b - .02, *inner[j])), V((X, *inner[j])), V((X, *path[j])), V((-.02, *path[j]))] for j in (i, i + 1)], "gun", cap0=False, cap1=False, hide=(3,), wh=.025)      # the rim along the inner edge, with the underside
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(path, path[1:])):      # treads along the underside, some of them lamps
        G = Frame((0, y0, z0), (1, 0, 0), V((0, y1 - y0, z1 - z0)).normalized(), (0, -1, -.3)); L = math.hypot(y1 - y0, z1 - z0) - (.1 if i == 4 else 0); m = max(1, round(L / .74))
        for j in range(m): c = L * (j + .5) / m; k.rect(G, .08, 1.08, c - .27, c + .27, .06, "gun", cut=.10, **{**FERN, "wh": .025}); i == 4 and j % 6 == 3 and k.rect(G, .28, .88, c - .13, c + .13, .085, "lamp", low=False, wh=.02, h0=.04)
    beam = [(-3.05, 7.80), (13.55, 7.80), (15.2, 9.0), (15.9, 9.70), (-3.05, 9.70)]
    for y0, y1, mat in ((-3.05, 3.05, "red"), (3.12, 3.62, "steel"), (4.70, 9.55, "red"), (9.62, 10.12, "steel"), (11.20, 15.9, "red")): armour(k, S, cut(beam, 0, y0, y1), h=.12, mat=mat, gap=.03, bolts=.07 if mat == "red" else 0, bolt_in=.30)
    for y in (4.16, 10.66):
        k.rect(S, y - .50, y + .50, 7.82, 9.68, .03, "gun", **FERN); feld(k, S, y - .53, y + .53, 7.76, 9.75)
        for j in range(4): k.rect(S, y - .36, y + .36, 7.98 + j * .42, 8.24 + j * .42, .09, "gun", cut=.05, low=False, wh=.02, h0=.0)
    feld(k, S, 15.86, 16.5, 0, 2.8); feld(k, S, 15.06, 16.5, 4.66, 7.5)
    for q in ([(15.88, .3), (16.45, .3), (16.45, 2.75), (15.88, 2.75)], [(15.08, 4.68), (16.45, 4.68), (16.45, 7.5), (15.08, 6.3)]): armour(k, S, q, h=.10, mat="red", gap=.03, bolts=.06, bolt_in=.25, low=False)


def ecke(k):
    """the box in a corner under the roof: the corner at the origin, walls along +x and +y"""
    k.group("ecke"); k.g["boden"] = -99; L = 3.35; z = 7.63; face(k, [(0, 0, z), (L, 0, z), (0, L, z)], DOWN, "gun"); G = Frame((0, 0, z), (1, 0, 0), (0, 1, 0), DOWN); armour(k, G, [(.1, .1), (L - .3, .1), (.1, L - .3)], h=.06, mat="extra", bolts=0, low=False)
    e = L / math.sqrt(2); D = Frame((L / 2, L / 2, z), V((-1, 1, 0)).normalized(), UP, (1, 1, 0)); leib(k, [D(-e, 0), D(e, 0), D(e, ZT - z), D(-e, ZT - z)], (1, 1, 0)); armour(k, D, [(-e + .1, .30), (e - .1, .30), (e - .1, ZT - z - .05), (-e + .1, ZT - z - .05)], h=.09, mat="extra", bolts=.07); k.rect(D, -e, e, .0, .26, .11, "gun", h0=-.02, wh=.02)


WAND = Frame((0, 0, 0), (0, 1, 0), UP, (1, 0, 0))


def build(k):
    k.stripe = ((1, 1, 1), .34)
    wand(k, "hinten", 1.83, 8.6, 12.6, 16.5, [2.25, 5.4, 8.6, 12.6], ["extra", None, "extra", "extra"], ["gun", None, "extra"], ["extra", "extra", "extra", "extra"], wappen=True)
    wand(k, "seite", 1.46, 6.58, 11.57, 15.02, [2.95, 5.65, 11.57], [None, "gun", "extra"], ["extra", "gun", "extra"], ["extra", "gun", "extra"])
    tor(k); gantry(k); ecke(k)


main("interior-garrison-1-hand", "innen/garrison-1/raum", build)
