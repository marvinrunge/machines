"""The Geo Locator 1's leg by hand, one for all six: thigh, shin, toe, x along the piece, z outwards. The pins are round, so no turn opens a joint. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def both(P): return [V((p[0], s * p[1], p[2])) for p in P for s in (1, -1)]


def cheeks(k, x, z, y0, y1, r, back, zb, mat="gun"):
    """two plates round a pin at (x, z), running back into the body at x = back between zb"""
    for s in (1, -1):
        F = B.Frame((x, s * y0, z), (1, 0, 0), (0, 0, 1), (0, s, 0)); a = [math.radians(v) for v in (-90, -52, -18, 18, 52, 90)]; k.plate(F, [(back - x, zb[0] - z), *[(math.cos(v) * r, math.sin(v) * r) for v in a], (back - x, zb[1] - z)], y1 - y0, mat, h0=0, wh=.007); disc(k, F, 0, 0, r * .50, y1 - y0 + .014, "steel", n=10, low=False, wh=.005)


def build(k):
    m = lambda p: V((p[0], -p[1], p[2])); g = lambda p, q, f: V(p).lerp(V(q), f)
    # thigh: a dark keel under one red folded plate, a slot down its middle, the fork of the knee
    k.group("thigh", mirror=True); a, b, c, d, e = V((-.08, .075, .02)), V((.80, .165, .062)), V((-.06, .045, -.20)), V((.80, .070, -.17)), V((.16, .045, -.30)); k.hull(both([a, b, c, d, e]), "black", wh=.012)
    p = g(a, b, .17); q = g(a, b, .985); p1, q1 = g(p, g(c, d, .17), .52), g(q, d, .66); k.skin([[p, q, m(q), m(p)], [p, q, q1, p1], [m(p), m(q), m(q1), m(p1)]], .028, "red", inset=.006, wh=.010)
    F = B.Frame((.46, 0, .046), V((.88, 0, .042)).normalized(), (0, 1, 0), (0, 0, 1)); k.plate(F, [(-.19, -.028), (.13, -.046), (.13, .046), (-.19, .028)], .032, "hole", low=False, wh=.003)
    for i in range(5): x = -.175 + i * .062; w = .030 + i * .0035; k.rect(F, x, x + .034, -w, w, .040, "steel", low=False, wh=.005)
    k.plate(F, [(.19, -.118), (.275, -.128), (.275, .128), (.19, .118)], .040, "yellow", low=False, wh=.006); k.bolts(F, [(x, s * y) for s in (1, -1) for x, y in ((.05, .092), (-.17, .066))], r=.011, h=.038)
    for s in (1, -1):
        for i in range(3): x = .30 + i * .13; k.hull([V((x + u, s * v, z)) for u in (0, .05) for v, z in ((.05, -.09), (.05, -.215), (.115, -.09), (.066, -.215))], "gun", low=False, wh=.006)      # ribs of the keel
    k.box((.76, -.121, -.135), (.838, .121, .015), "black", wh=.006)
    cheeks(k, .915, -.040, .122, .178, .108, .70, (-.150, .030))

    # shin: the knee pin, a red shell with the original's dark band, a ribbed keel, the fork of the ankle
    k.group("shin", mirror=True); k.tube((0, -.120, 0), (0, .120, 0), .088, "steel", n=12, cap0=False, cap1=False, wh=.006)
    a, b, c, d = V((.10, .165, .072)), V((.475, .120, .070)), V((.02, .085, -.12)), V((.47, .055, -.045)); k.hull(both([a, b, c, d, V((-.03, .10, .0)), V((.16, .06, -.165)), V((.078, .10, .072))]), "black", wh=.010, fold=0)
    face = lambda u, v, w: [[g(a, b, u), g(a, b, v), m(g(a, b, v)), m(g(a, b, u))], *[[f(g(a, b, u)), f(g(a, b, v)), f(g(g(a, b, v), g(c, d, v), w)), f(g(g(a, b, u), g(c, d, u), w))] for f in (lambda p: V(p), m)]]
    k.skin(face(.02, .22, .60), .026, "red", inset=.004, wh=.009); k.skin(face(.36, .99, .66), .026, "red", inset=.004, wh=.009); k.skin(face(.235, .345, .62), .018, "yellow", inset=.002, low=False, wh=.005)
    F = B.Frame((.335, 0, .071), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(F, -.035, .085, -.066, .066, .032, "gun", cut=.018, low=False, wh=.006)
    for i in range(3): k.rect(F, -.018 + i * .032, -.002 + i * .032, -.048, .048, .036, "hole", h0=.01, low=False, wh=.002)
    k.bolts(F, [(.115, s * .082) for s in (1, -1)] + [(-.195, s * .115) for s in (1, -1)], r=.010, h=.034)
    k.box((.45, -.077, -.005), (.500, .077, .078), "black", wh=.005)
    cheeks(k, .553, .064, .078, .120, .074, .42, (-.010, .080))

    # toe: its pin, a steel claw with a red shield on its back
    k.group("toe", mirror=True); k.tube((0, -.076, 0), (0, .076, 0), .064, "steel", n=10, cap0=False, cap1=False, wh=.005)
    a, t, c, u = V((.09, .130, .050)), V((.625, .010, .045)), V((.09, .035, -.135)), V((.61, .008, .015)); k.hull(both([a, t, c, u, V((-.02, .070, .045)), V((-.01, .060, -.07))]), "gun", wh=.008, fold=0)
    k.skin([[a, g(a, t, .52), m(g(a, t, .52)), m(a)], [a, g(a, t, .52), g(g(a, t, .52), g(c, u, .52), .45), g(a, c, .45)], [m(a), m(g(a, t, .52)), m(g(g(a, t, .52), g(c, u, .52), .45)), m(g(a, c, .45))]], .022, "red", inset=.004, wh=.008)
    k.skin([[g(a, t, .56), t, m(t), m(g(a, t, .56))], [g(a, t, .56), t, u, g(g(a, t, .56), g(c, u, .56), .8)], [m(g(a, t, .56)), m(t), m(u), m(g(g(a, t, .56), g(c, u, .56), .8))]], .012, "steel", inset=.002, wh=.006)
    F = B.Frame((.09, 0, .050), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.plate(F, [(.05, -.060), (.19, -.034), (.19, .034), (.05, .060)], .030, "yellow", low=False, wh=.005)


main("geo-locator-1-leg-hand", "hand-geo1/bein", build, edge=.016, ao=.16)
