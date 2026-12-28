"""Behemoth 5 by hand: the largest constructor, a wedge between two tracks, a stepped black back with yellow edges, great wheels in its flanks, toothed rails before it (node hip). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-behemoth")
from hull_kit import *


def build(k):
    k.stripe = ((0, 1, 1), .50); k.group("hip", mirror=True)
    b = Body(k, A=(5.14, 3.30, 4.04), B=(5.64, 3.84, -1.55), C=(5.54, 3.42, -4.91), P=(.10, .55, 4.80), X=(-6.32, 2.85, 1.10), M=(-5.90, 3.84, -1.54), K=(-5.28, 3.42, -4.91), R=(-6.88, 1.95, -1.53), z0=-1.18, yi=1.30, yj=2.50, xb=4.35); W0 = .30
    roof = plane(b.q("A"), b.q("A", -1), b.q("P"), (0, 1, 0), (1, 0, 0), (0, 0, 1), o=(2.62, 0, 4.42)); front = plane(b.q("A"), b.q("A", -1), b.q("B"), (0, 1, 0), (0, 0, 1), (1, 0, 0), o=(5.4, 0, 1.6)); back = plane(b.q("P"), b.q("P", -1), b.q("X"), (0, 1, 0), (-1, 0, 0), (0, 0, 1), o=(b.Q["P"][0], 0, b.Q["P"][2])); L = (V((b.Q["X"][0], 0, b.Q["X"][2])) - back.o).length
    for s in (1, -1):
        q = lambda n: b.q(n, s); c = lambda n, w=W0: V((b.Q[n][0], s * w, b.Q[n][2])); g = lambda a_, b_, f: b.g(a_, b_, f, s)
        # the roof: the front plate folded over the long edge, the rear one beside the black back
        R_ = rooffaces(b, s, W0); m = lambda L: [(x, y * s) for x, y in L]; b.skin([R_[0], R_[1]], "gun", **DARK); b.skin([R_[2]], "gun", **DARK)
        E_ = m([(4.62, .44), (4.62, 2.50), (4.26, 2.86), (.30, 2.72), (-.02, 2.38), (1.05, 1.62), (1.05, .44)]); drape(b, E_, R_, (0, 1), "red", h=.095, wh=.035); studs(b, m([(4.42, .62), (4.40, 2.42), (.32, 2.44), (1.24, .62)]), R_, (0, 1), .118, r=.052)
        E_ = m([(-.50, 1.70), (-.50, 2.36), (-.82, 2.68), (-5.42, 2.52), (-5.72, 2.22), (-5.72, .95), (-3.2, 1.25)]); drape(b, E_, R_, (0, 1), "red", h=.085, wh=.03); studs(b, m([(-.72, 2.30), (-5.48, 2.14), (-5.48, 1.16)]), R_, (0, 1), .108, r=.052)
        # the flank: two great red plates, a yellow band, the wheel in the rear
        S1, S2 = seam(b, -1.62, -.12, .40, s), seam(b, -2.10, -.60, .40, s); nose(b, S1, "gun", s, **DARK); field(b, S1, S2, "yellow", inset=.034, **{**DARK, "h": .044}); tail(b, S2, "gun", s, **DARK); Q_ = flankfaces(b, s)
        drape(b, [(4.12, 3.24), (4.52, 2.86), (4.78, -.16), (4.44, -.50), (-.74, -1.02), (-1.02, -.70), (.02, 2.02), (.36, 2.28)], Q_, (0, 2), "red", h=.150, wh=.04); studs(b, [(4.08, 2.92), (4.44, -.20), (-.70, -.70), (.36, 1.94), (1.9, -.46), (2.3, 2.46)], Q_, (0, 2), .180, r=.060)
        drape(b, [(5.44, -3.05), (5.48, -1.02), (5.18, -.72), (-2.05, -1.40), (-2.05, -3.05)], Q_, (0, 2), "gun", h=.105, wh=.035); studs(b, [(5.0, -.98), (2.8, -1.20), (.5, -1.42), (-1.8, -1.66), (3.4, -2.7), (-1.8, -2.7)], Q_, (0, 2), .130, r=.055)
        turbine(k, -4.06, -1.20, 2.6, 4.14, 1.72, s, "yellow", 10, d=.21)
        F = plane(q("A"), q("X"), q("M"), (1, 0, 0), (0, 0, 1), (0, s, 0), o=(-2.72, s * 4, 1.06)); rows(k, up(F, .02), [(-1.02, -.40), (.68, -.40), (.98, .40), (-.72, .40)], .25, .15, mat="steel", frame="gun", w=.11, fh=.13, low=True)
        F = plane(q("B"), q("C"), q("M"), (1, 0, 0), (0, 0, 1), (0, s, -.1), o=(0, s * 3.7, -2.30)); slot(k, up(F, .09), 1.6, 0, 1.05, .25)
        # the face with its cave: blades round the yellow plate that carries the eyes
        face(b, s, W0, .76, "gun", **DARK); T_ = [[q("A"), b.q("A", -s), b.q("B", -s), q("B")]]; E_ = [(s * y, z) for y, z in ((.44, 3.60), (2.46, 3.60), (2.82, 3.24), (3.18, -.86), (2.86, -1.16), (2.44, -1.16), (1.62, -.30), (.44, -.30))]
        drape(b, E_, T_, (1, 2), "red", h=.095, wh=.035); studs(b, [(s * y, z) for y, z in ((.62, -.10), (2.56, 3.30), (2.90, -.90))], T_, (1, 2), .118, r=.052); F = B.Frame((4.35, 0, -4.35), (0, 1, 0), (0, 0, 1), (1, 0, 0))
        for i in range(5):
            t = math.pi / 2 - s * (i * math.pi / 9.6 + (0 if i else 0)); w = .13; o = [(1.0, -w), (1.0, w), (2.62 if i < 3 else 2.4, w * 1.9), (2.62 if i < 3 else 2.4, -w * 1.9)]; pt = lambda r, d, h: F(math.cos(t) * r - math.sin(t) * d, math.sin(t) * r + math.cos(t) * d, h)
            if i == 0 and s < 0: continue
            k.loft([[pt(r, d, -.02) for r, d in o], [pt(r, d, .42 + (r - 1) * .08 + (.10 if d < 0 else 0)) for r, d in o]], "steel", cap0=False, wl=.0, wh=.03)
        # the toothed rail
        bar(k, s * 2.088, 6.50, .325, -4.55, 4.42, 3.6, 4.20, 5.2, -4.58, "black", [(-3.85 + i * 1.30, -3.85 + i * 1.30 + .42) for i in range(6)], .38)
        F = B.Frame((6.50 + .325, s * 2.088, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
        for i in range(16):
            z = -3.72 + i * .4875; k.rect(F, -.15, .15, z - .11, z + .11, .075, "steel", h0=-.03, taper=.03, wh=.014, low=i % 1 == 0)
        # the rear
        b.skin([[q("X"), q("R"), q("M")], [q("R"), q("K"), q("M")]], "red", h=.06)
    k.mid = b.mid; channel(b, W0); spine(k, roof, -2.3, 2.3, W0, 9); spine(k, front, -2.9, 2.2, W0, 10)
    # the black back: six steps that narrow to the rear, each with a yellow edge
    n = 6; y0, y1 = -.25, L * .87; p = (y1 - y0) / n; w = lambda f: 1.36 - .66 * f; Z = lambda f: .66 - .20 * f; sec_ = lambda y, W_, h, g_=0.: [back(-W_ - g_, y, -.12), back(-W_ * .62 - g_ * .7, y, h + g_), back(W_ * .62 + g_ * .7, y, h + g_), back(W_ + g_, y, -.12)]
    for i in range(n):
        a, e = y0 + p * i, y0 + p * (i + 1); fa, fe = i / n, (i + 1) / n; r0, r1 = sec_(a - (.0 if i == 0 else .12), w(fa) * .95, Z(fa) - .13), sec_(e, w(fe), Z(fe)); k.loft([r0, r1], "black", cap0=i == 0, wl=.0, wh=.035); u = .16 / p
        k.loft([sec_(e - .17, w(fe) * 1.0, Z(fe), .012), sec_(e - .15, w(fe), Z(fe), .045), sec_(e + .012, w(fe), Z(fe), .045)], "yellow", cap0=False, wh=.016)
    # its front is an intake
    f0 = sec_(y0, w(0) * .95, Z(0) - .13); F = plane(f0[0], f0[1], f0[2], (0, 1, 0), (0, 0, 1), (1, 0, 0)); rows(k, F, shrink([q for q in flat(F, f0)], .12), .15, .048, mat="steel", low=False)
    # the roof of the cave, the yellow plate, the foot with its warning bar
    prism(k, [(5.35, -.72), (5.98, -1.06), (5.98, -1.27), (5.35, -1.23)], -1.28, 1.28, "gun", wl=.025, wh=.04)
    k.loft([[(x, y, z) for y, z in ((-1.02, -2.52), (1.02, -2.52), (1.28, -2.80), (1.28, -4.50), (-1.28, -4.50), (-1.28, -2.80))] for x in (4.3, 5.50)], "gun", cap0=False, wh=.03); F = B.Frame((5.50, 0, -3.5), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.plate(F, [(-.98, .90), (.98, .90), (1.20, .66), (1.20, -.95), (-1.20, -.95), (-1.20, .66)], .095, "yellow", h0=0, taper=.03, wl=.0, wh=.03)
    k.bolts(F, [(s * a, z) for s in (1, -1) for a, z in ((1.02, .54), (1.02, -.10), (1.02, -.72), (.55, .72))], r=.060, h=.125); k.rect(F, -.52, .52, -.12, .82, .115, "gun", h0=.04, cut=.08, wh=.02, low=False)
    k.hull([V((x, y * s, z)) for x, y, z in ((4.4, 2.95, -4.97), (5.72, 2.95, -4.97), (5.86, 2.95, -4.80), (5.86, 2.95, -4.42), (5.70, 2.95, -4.26), (4.4, 2.95, -4.26)) for s in (1, -1)], "gun", wh=.045); F = B.Frame((5.86, 0, -4.61), (0, 1, 0), (0, 0, 1), (1, 0, 0)); warnbar(k, F, 1.62, .15, .035, 4); k.bolts(F, [(s * y, 0) for s in (1, -1) for y in (2.58, 2.80)], r=.06, h=.035)
    # behind: red above, the wide louvres below, a bolted yellow plate at their foot
    k.mid = b.mid; k.panel([b.q("X"), b.q("X", -1), b.q("R", -1), b.q("R")], "red", inset=.05, h=.065, out=(-1, 0, .3), wh=.025); F = plane(b.q("X"), b.q("X", -1), b.q("R"), (0, 1, 0), (0, 0, 1), (-1, 0, .2)); slot(k, F, 0, 0, 1.0, .34)
    for s in (1, -1): T.lamp(k, F, *sorted((s * 1.50, s * 1.92)), .22, .50, h=.14, w=.09)
    F = plane(b.q("R"), b.q("R", -1), b.q("K"), (0, 1, 0), (0, 0, 1), (-1, 0, -.3)); rows(k, F, shrink(flat(F, [b.q("R"), b.q("R", -1), b.q("K", -1), b.q("K")]), .36), .48, .24, mat="steel", frame="gun", w=.18, fh=.17, low=True)
    h = min(p_[1] for p_ in flat(F, [b.q("K")])); k.rect(F, -1.35, 1.35, h + .08, h + .98, .40, "yellow", h0=0, cut=.10, taper=.03, wh=.03); k.bolts(F, [(s * a, h + z) for s in (1, -1) for a in (.45, 1.15) for z in (.26, .80)], r=.060, h=.43)

    # what only one side has: two vents (left) and a steel hatch (right) on the roof, slits and a long hatch in the face
    k.group("sign"); F = up(front, .05)
    for i in range(3): k.rect(F, .44, 1.28, 1.30 - i * .46, 1.54 - i * .46, .095, "gun", cut=.07, wh=.015); k.rect(F, .53, 1.19, 1.365 - i * .46, 1.475 - i * .46, .130, "steel", h0=.04, cut=.04, low=False, wh=.012)
    k.rect(F, -1.10, -.54, -.10, 1.70, .095, "gun", cut=.13, wh=.018); k.rect(F, -1.01, -.63, 0, 1.60, .105, "hole", h0=.05, cut=.10, low=False, wh=.005); k.rect(F, -.90, -.74, .12, 1.05, .155, "steel", h0=.05, cut=.04, wh=.015); disc(k, F, -.82, 1.32, .15, .155, "steel", h0=.05, n=12, wh=.015)
    F = plane(b.q("P", -1), b.q("A", -1), b.q("X", -1), (1, 0, 0), (0, -1, 0), (0, 0, 1), o=(-1.0, -2.05, 3.6))
    for a in (-1.92, -.68): rows(k, up(F, .080), [(a, -.42), (a + 1.02, -.42), (a + 1.02, .42), (a, .42)][::1], .21, .13, mat="steel", frame="gun", w=.10, fh=.11, low=True)
    F = plane(b.q("P"), b.q("A"), b.q("X"), (1, 0, 0), (0, 1, 0), (0, 0, 1), o=(-2.6, 2.05, 2.9)); F = up(F, .03); k.rect(F, -.85, .85, -.52, .52, .100, "gun", cut=.12, wh=.02); k.rect(F, -.72, .72, -.40, .40, .130, "steel", h0=.05, cut=.08, taper=.02, wh=.016)
    for i in range(3): a = -.42 + i * .40; k.plate(F, [(a - .16, -.28), (a + .02, -.28), (a + .16, .28), (a - .02, .28)], .140, "hole", h0=.08, low=False, wh=.004)


main("constructor-5-behemoth-hand", "hand-behemoth/hull5", build, edge=.052, ao=.55)
