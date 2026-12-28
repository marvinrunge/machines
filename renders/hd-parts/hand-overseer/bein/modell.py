"""The Overseer 3's leg by hand, one for all six: thigh, shin, toe, x along the piece, z outwards. Joints are round pins, so no turn opens them. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-overseer")
from gemein import *


def both(P): return [V((p[0], s * p[1], p[2])) for p in P for s in (1, -1)]


def build(k):
    m = lambda p: V((p[0], -p[1], p[2])); g = lambda p, q, f: V(p).lerp(V(q), f)
    # thigh: a dark beam under a folded steel plate; the original's round on its top; two cheeks hold the knee pin
    k.group("thigh", mirror=True); a, b, c, d = V((-.10, .40, .33)), V((1.20, .35, .27)), V((-.26, .15, -.22)), V((1.16, .24, .0)); k.hull(both([a, b, c, d, (.30, .18, -.24)]), "black", wh=.022)
    k.skin([[a, b, m(b), m(a)], [a, b, g(b, d, .62), g(a, c, .42)], [m(a), m(b), m(g(b, d, .62)), m(g(a, c, .42))]], .040, "steel", inset=.012, wh=.016)
    F = B.Frame((.40, 0, .307), V((1.30, 0, -.06)).normalized(), (0, 1, 0), (0, 0, 1)); hoop(k, F, 0, 0, .19, .27, .062, "gun", n=16, low=False, wh=.010); disc(k, F, 0, 0, .18, .046, "hole", h0=.03, n=16, low=False, wh=.003)
    for i in range(3): e = .035 * (i % 2 == 0); k.rect(F, -.15 + e, .15 - e, -.115 + i * .085, -.055 + i * .085, .060, "steel", h0=.03, low=False, wh=.008)
    k.rect(F, .36, .80, -.13, .13, .058, "gun", cut=.04, low=False, wh=.010); k.rect(F, .39, .77, -.10, .10, .062, "hole", h0=.04, low=False, wh=.003)
    for i in range(4): k.rect(F, .41 + i * .092, .46 + i * .092, -.10, .10, .072, "steel", h0=.04, low=False, wh=.008)
    k.bolts(F, [(x, s * y) for s in (1, -1) for x, y in ((-.35, .30), (.75, .26), (.32, .28))], r=.020, h=.054)
    for s in (1, -1): C = B.Frame((1.36, s * .34, .168), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.plate(C, [(-.50, -.14), (.06, -.21), (.20, -.10), (.20, .10), (.08, .19), (-.50, .13)], .075, "gun", h0=-.03, taper=.012, wh=.014); disc(k, C, 0, 0, .09, .11, "steel", n=10, low=False, wh=.010)

    # shin: the knee pin, a yellow collar, two dark shells with a deep ribbed gap between them
    k.group("shin", mirror=True); k.tube((0, -.33, 0), (0, .33, 0), .185, "steel", n=10, cap0=False, cap1=False, wh=.012)
    a, b, c, d = V((.10, .43, .07)), V((1.24, .25, -.07)), V((.02, .17, -.36)), V((1.20, .13, -.27)); k.hull(both([a, b, c, d, (-.06, .24, -.02), (.30, .14, -.44)]), "black", wh=.022)
    p, q = g(a, b, .085), g(a, b, .20); p1, q1 = g(p, g(c, d, .085), .55), g(q, g(c, d, .20), .55); k.skin([[p, q, m(q), m(p)], [p, q, q1, p1], [m(p), m(q), m(q1), m(p1)]], .045, "yellow", inset=.008, wh=.014)
    F = B.Frame((.67, 0, 0), V((1.14, 0, -.14)).normalized(), (0, 1, 0), (0, 0, 1))
    for i in range(4): y = -.285 + i * .19; k.plate(F, [(-.455, y - .055), (-.375, y - .065), (-.375, y + .065), (-.455, y + .055)], .053, "hole", low=False, wh=.003)
    for s in (1, -1):
        n = (lambda p: p) if s > 0 else m; w = lambda f, y: V((g(a, b, f).x, y, g(a, b, f).z))
        k.skin([[n(p) for p in (g(a, b, .22), g(a, b, .985), w(.985, .115), w(.22, .17))], [n(p) for p in (g(a, b, .22), g(a, b, .985), g(b, d, .60), g(g(a, b, .22), g(c, d, .22), .60))]], .045, "gun", inset=.010, wh=.015); k.bolts(F, [(-.28, s * .32), (.48, s * .20), (.08, s * .26)], r=.018, h=.058)
    k.plate(F, [(-.31, -.15), (.49, -.10), (.49, .10), (-.31, .15)], .010, "hole", low=False, wh=.002)
    for i in range(7): x = -.27 + i * .105; w_ = .145 - i * .006; k.rect(F, x, x + .06, -w_, w_, .036, "steel", h0=-.01, low=False, wh=.010)

    # toe: its pin and a steel claw with a dark keel
    k.group("toe", mirror=True); k.tube((0, -.245, -.01), (0, .245, -.01), .135, "gun", n=10, wh=.012)
    a, c, t, u = V((.06, .28, .055)), V((.0, .10, -.30)), V((1.585, .012, -.205)), V((1.56, .010, -.24)); k.hull(both([a, c, t, u, (.30, .10, -.33)]), "black", wh=.016)
    for s in (1, -1):
        n = (lambda p: p) if s > 0 else m; i0, i1 = V((.06, .055, .055)), V((1.15, .035, a.lerp(t, .714).z))
        k.skin([[n(p) for p in (a, t, i1, i0)], [n(p) for p in (a, t, g(a, c, .60))]], .036, "steel", inset=.004, wh=.012)
    F = B.Frame((.06, 0, .055), V((1.525, 0, -.26)).normalized(), (0, 1, 0), (0, 0, 1)); k.plate(F, [(.16, -.032), (.66, -.026), (.66, .026), (.16, .032)], .030, "yellow", low=False, wh=.006); k.rect(F, .0, .10, -.20, .20, .052, "gun", low=False, wh=.010)


main("administrator-3-overseer-leg-hand", "hand-overseer/bein", build, edge=.024, ao=.28)
