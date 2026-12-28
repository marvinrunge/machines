"""Behemoth 4 by hand: the great wedge on four wheels, a yellow ball in its open face and a caged one on its back, two banded rails before it (node hip). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-behemoth")
from hull_kit import *


def build(k):
    k.stripe = ((0, 1, 1), .36); k.group("hip", mirror=True)
    b = Body(k, A=(4.70, 2.60, 2.88), B=(5.14, 3.05, -1.06), C=(5.06, 2.74, -3.42), P=(.54, .40, 3.42), X=(-4.70, 2.40, .80), M=(-4.36, 3.05, -1.05), K=(-3.85, 2.74, -3.42), R=(-5.12, 1.55, -1.05), z0=.04, yi=.98, yj=1.95, xb=4.15); W0 = .26
    roof = plane(b.q("A"), b.q("A", -1), b.q("P"), (0, 1, 0), (1, 0, 0), (0, 0, 1), o=(2.62, 0, 3.15)); back = plane(b.q("P"), b.q("P", -1), b.q("X"), (0, 1, 0), (1, 0, 0), (0, 0, 1), o=(-2.02, 0, 2.14)); front = plane(b.q("A"), b.q("A", -1), b.q("B"), (0, 1, 0), (0, 0, 1), (1, 0, 0), o=(4.85, 0, 1.5))
    for s in (1, -1):
        q = lambda n: b.q(n, s); c = lambda n, w=W0: V((b.Q[n][0], s * w, b.Q[n][2])); g = lambda a_, b_, f: b.g(a_, b_, f, s)
        # the roof: two great plates a side, the front one folded over the long edge
        t = g("P", "X", .02); b.skin([[c("A"), q("A"), q("P"), c("P")], [q("A"), q("X"), q("P")]], "red"); x0 = c("P").lerp(c("X"), .86); x1 = g("P", "X", .86); b.skin([[c("P"), q("P"), x1, x0]], "red")
        # the flank: a great red plate for an emblem, a yellow band, the round machine in the rear one
        S1, S2 = seam(b, -1.12, -.72, .24, s), seam(b, -1.60, -1.20, .24, s); nose(b, S1, "red", s); field(b, S1, S2, "yellow", h=.048, inset=.030); tail(b, S2, "gun", s)
        turbine(k, -3.12, .06, 2.1, 3.27, 1.12, s, "steel", 9)
        F = plane(q("A"), q("B"), q("M"), (1, 0, 0), (0, 0, 1), (0, s, 0), o=(.70, s * 3, -.14)); rows(k, up(F, .055), [(-1.05, -.42), (.80, -.42), (.98, .42), (-.87, .42)], .23, .13, mat="steel", frame="gun", w=.10, fh=.11, low=True)
        k.rect(F, -.62, .98, .62, .78, .105, "gun", cut=.05, wh=.012); k.rect(F, -.54, .90, .655, .745, .125, "yellow", h0=.04, cut=.03, low=False, wh=.010)
        k.bolts(F, [(1.45, .55), (1.45, -.62), (3.95, -.62), (4.05, .55), (3.75, 1.9)], r=.040, h=.088)
        # below it: the axles, between the wheels a dark field
        for x in (4.41, -1.85): X = lambda y: (x, s * y, -2.62); k.tube(X(2.3), X(3.12), .80, "gun", n=12, cap0=False, r2=.72, wh=.03); k.tube(X(3.0), X(3.75), .42, "steel", n=8, cap0=False, wh=.02)
        F = plane(q("B"), q("C"), q("M"), (1, 0, 0), (0, 0, 1), (0, s, -.1), o=(1.28, s * 2.9, -2.52)); rows(k, F, [(-.92, -.58), (.92, -.58), (.92, .52), (-.92, .52)], .27, .048, mat="steel", frame="gun", w=.09, fh=.09)
        # the face
        face(b, s, W0, .74); F = B.Frame((4.15, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); rows(k, F, [(s * .30, -.20), (s * .86, -.20), (s * 1.66, -2.90), (s * .30, -2.90)], .30, .048, mat="steel")
        o = V((4.45, s * 1.12, -.25)); u = V((4.78, s * 1.52, -2.7)); k.tube(o, o.lerp(u, .62), .23, "gun", n=10, cap0=False, wh=.03); k.tube(o.lerp(u, .58), o.lerp(u, .70), .27, "steel", n=10, low=False, wh=.02); k.tube(o.lerp(u, .70), u, .15, "steel", n=8, cap0=False, cap1=False, wh=.02)
        # the rail the arm rides on
        bar(k, s * 1.592, 5.79, .25, -3.16, 3.12, 3.2, 2.93, 4.9, -3.18, "black", [(-2.62 + i * .92, -2.62 + i * .92 + .46) for i in range(6)], .30)
        # the rear
        b.skin([[q("X"), q("R"), q("M")], [q("R"), q("K"), q("M")]], "red", h=.05)
    k.mid = b.mid
    channel(b, W0); spine(k, roof, -1.95, 1.95, W0, 9); spine(k, front, -1.15, 1.2, W0, 6); spine(k, back, 1.6, 2.7, W0, 2)
    # the roof of the cave, the ball below, the block that carries the eyes, the foot with its warning bar
    prism(k, [(4.9, .46), (5.44, .13), (5.44, -.03), (4.9, .00)], -1.0, 1.0, "red", wl=.02, wh=.03)
    F = B.Frame((4.12, 0, -2.18), (0, 1, 0), (0, 0, 1), (1, 0, 0)); hoop(k, F, 0, 0, 1.02, 1.20, .42, "steel", n=12, wh=.03); dome(k, F, 1.06, 1.12, "yellow", n=12, rings=((1., 0.), (.90, .45), (.62, .80), (.18, 1.)), wh=.0)
    k.box((4.1, -.42, -1.50), (5.115, .42, -.84), "gun", wl=.03, wh=.04); k.hull([V((x, y * s, z)) for x, y, z in ((4.2, 2.35, -3.46), (5.22, 2.35, -3.46), (5.30, 2.35, -3.30), (5.30, 2.35, -3.02), (5.16, 2.35, -2.90), (4.2, 2.35, -2.90)) for s in (1, -1)], "gun", wh=.035)
    F = B.Frame((5.30, 0, -3.16), (0, 1, 0), (0, 0, 1), (1, 0, 0)); warnbar(k, F, 1.25, .12, .030, 4); k.bolts(F, [(s * y, 0) for s in (1, -1) for y in (1.98, 2.22)], r=.05, h=.03)
    # the caged ball on its back
    F = B.Frame(back(0, -.32), back.u, back.v, back.n); disc(k, F, 0, 0, 1.44, .14, "gun", n=18, wh=.03); disc(k, F, 0, 0, 1.31, .27, "black", h0=.1, n=16, wh=.03); hoop(k, F, 0, 0, 1.02, 1.17, .36, "steel", h0=.2, n=16, wh=.02); dome(k, B.Frame(F(0, 0, .24), F.u, F.v, F.n), 1.10, .80, "yellow", n=16, wh=.0)
    k.bolts(F, [(math.cos(math.pi / 6 * i + .26) * 1.375, math.sin(math.pi / 6 * i + .26) * 1.375) for i in range(12)], r=.038, h=.175)
    pipe(k, [F(0, -1.38, .05), F(0, -1.02, 1.02), F(0, -.40, 1.24), F(0, .40, 1.24), F(0, 1.02, 1.02), F(0, 1.38, .05)], .080, "steel", n=6); pipe(k, [F(-1.38, 0, .05), F(-1.02, 0, 1.00), F(-.40, 0, 1.215), F(.40, 0, 1.215), F(1.02, 0, 1.00), F(1.38, 0, .05)], .078, "steel", n=6)
    # behind: the warning bar on the roof's edge, a red plate with a hatch, the big louvres
    e = lambda f, y: V((b.g("P", "X", f).x, y, b.g("P", "X", f).z)); w = b.Q["X"][1] - .12; F = plane(b.q("P"), b.q("P", -1), b.q("X"), (0, 1, 0), (1, 0, 0), (0, 0, 1), o=e(.93, 0)); k.rect(F, -w, w, -.31, .31, .045, "gun", cut=.06, wh=.016); warnbar(k, up(F, .045), w - .14, .20, .014, 5, cut=.03)
    k.mid = b.mid; k.panel([b.q("X"), b.q("X", -1), b.q("R", -1), b.q("R")], "red", inset=.045, h=.055, out=(-1, 0, .3), wh=.022); F = plane(b.q("X"), b.q("X", -1), b.q("R"), (0, 1, 0), (0, 0, 1), (-1, 0, .2)); slot(k, F, 0, -.05, .72, .27)
    for s in (1, -1): T.lamp(k, F, *sorted((s * 1.12, s * 1.46)), .16, .38, h=.12, w=.07)
    F = plane(b.q("R"), b.q("R", -1), b.q("K"), (0, 1, 0), (0, 0, 1), (-1, 0, -.3)); rows(k, F, shrink(flat(F, [b.q("R"), b.q("R", -1), b.q("K", -1), b.q("K")]), .30), .40, .20, mat="steel", frame="gun", w=.15, fh=.14, low=True)

    # what only one side has: slits and a vent on the right, a long hatch on the left
    k.group("sign"); F = front
    for i in range(3): k.rect(F, .36, 1.12, .95 - i * .34, 1.13 - i * .34, .080, "gun", cut=.05, wh=.012); k.rect(F, .43, 1.05, 1.00 - i * .34, 1.08 - i * .34, .110, "steel", h0=.04, cut=.03, low=False, wh=.010)
    k.rect(F, -.94, -.50, -.10, 1.30, .080, "gun", cut=.10, wh=.014); k.rect(F, -.87, -.57, -.03, 1.23, .090, "hole", h0=.04, cut=.08, low=False, wh=.004); k.rect(F, -.78, -.66, .05, .80, .130, "steel", h0=.04, cut=.03, wh=.012); disc(k, F, -.72, 1.02, .115, .130, "steel", h0=.04, n=12, wh=.012)
    F = roof; rows(k, up(F, .055), [(.46, -.95), (1.12, -.95), (1.12, .55), (.46, .55)], .25, .048, mat="steel", frame="gun", w=.09, fh=.10)


main("constructor-4-behemoth-hand", "hand-behemoth/hull4", build, edge=.040, ao=.42)
