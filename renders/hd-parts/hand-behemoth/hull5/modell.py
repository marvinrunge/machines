"""Behemoth 5 by hand: the largest constructor, a wedge between two tracks, a stepped black back with yellow edges, great wheels in its flanks, toothed rails before it (node hip). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-behemoth")
from hull_kit import *
TITAN = globals().get("TITAN", False)      # hull6/modell.py builds the Titan with this file


def build(k):
    k.stripe = ((0, 1, 1), .50); k.group("hip", mirror=True)
    b = Body(k, A=(5.14, 3.30, 4.04), B=(5.64, 3.84, -1.55), C=(5.54, 3.42, -4.91), P=(.10, .55, 4.80), X=(-6.32, 2.85, 1.10), M=(-5.90, 3.84, -1.54), K=(-5.28, 3.42, -4.91), R=(-6.88, 1.95, -1.53), z0=-1.18, yi=1.30, yj=2.50, xb=4.35); W0 = .30
    roof = plane(b.q("A"), b.q("A", -1), b.q("P"), (0, 1, 0), (1, 0, 0), (0, 0, 1), o=(2.62, 0, 4.42)); front = plane(b.q("A"), b.q("A", -1), b.q("B"), (0, 1, 0), (0, 0, 1), (1, 0, 0), o=(5.4, 0, 1.6)); back = plane(b.q("P"), b.q("P", -1), b.q("X"), (0, 1, 0), (-1, 0, 0), (0, 0, 1), o=(b.Q["P"][0], 0, b.Q["P"][2])); L = (V((b.Q["X"][0], 0, b.Q["X"][2])) - back.o).length
    for s in (1, -1):
        q = lambda n: b.q(n, s); c = lambda n, w=W0: V((b.Q[n][0], s * w, b.Q[n][2])); g = lambda a_, b_, f: b.g(a_, b_, f, s)
        # the roof: the front plate folded over the long edge, the rear one beside the black back
        R_ = rooffaces(b, s, W0); m = lambda L: [(x, y * s) for x, y in L]; b.skin([R_[0], R_[1]], "gun", **DARK); b.skin([R_[2]], "gun", **DARK)
        E_ = m([(4.88, .40), (4.88, 2.78), (4.52, 3.12), (-.30, 2.92), (-.56, 2.62), (.78, 1.18), (.78, .40)]); drape(b, E_, R_, (0, 1), "red", h=.095, wh=.035); studs(b, m([(4.68, .60), (4.66, 2.66), (-.22, 2.64), (.98, .60)]), R_, (0, 1), .118, r=.052)
        E_ = m([(-.15, 1.60), (-1.0, 2.58), (-1.26, 2.86), (-5.72, 2.68), (-6.02, 2.40), (-6.02, .80), (-3.2, 1.14)]); drape(b, E_, R_, (0, 1), "red", h=.085, wh=.03); studs(b, m([(-1.22, 2.60), (-5.76, 2.38), (-5.76, 1.04)]), R_, (0, 1), .108, r=.052)
        # the flank: two great red plates, a yellow band, the wheel in the rear
        S1, S2 = seam(b, -1.62, -.12, .40, s), seam(b, -2.10, -.60, .40, s); nose(b, S1, "gun", s, **DARK); field(b, S1, S2, "yellow", inset=.034, **{**DARK, "h": .044}); tail(b, S2, "gun", s, **DARK); Q_ = flankfaces(b, s)
        drape(b, [(4.54, 3.65), (4.90, 3.28), (5.34, -1.45), (5.32, -1.92), (5.00, -2.20), (-1.04, -2.26), (-1.34, -1.98), (-1.34, -1.50), (.02, 2.26), (.36, 2.58)], Q_, (0, 2), "red", h=.150, wh=.04); studs(b, [(4.50, 3.34), (5.02, -1.92), (-1.04, -1.98), (.36, 2.26), (2.0, -1.98), (2.4, 2.82), (4.96, .60)], Q_, (0, 2), .180, r=.060)
        drape(b, [(5.36, -3.25), (5.38, -2.62), (5.16, -2.42), (-2.05, -2.48), (-2.05, -3.25)], Q_, (0, 2), "gun", h=.105, wh=.035); studs(b, [(5.0, -2.66), (3.2, -2.66), (0., -2.68), (-1.8, -2.70)], Q_, (0, 2), .130, r=.055)
        turbine(k, -4.06, -1.20, 2.6, 4.14, 1.72, s, "yellow", 10, d=.21)
        F = plane(q("A"), q("X"), q("M"), (1, 0, 0), (0, 0, 1), (0, s, 0), o=(-2.72, s * 4, 1.06)); rows(k, up(F, .02), [(-1.02, -.40), (.68, -.40), (.98, .40), (-.72, .40)], .25, .15, mat="steel", frame="gun", w=.11, fh=.13, low=True)
        F = plane(q("B"), q("C"), q("M"), (1, 0, 0), (0, 0, 1), (0, s, -.1), o=(0, s * 3.7, -2.75)); slot(k, up(F, .09), 1.6, 0, 1.05, .20)
        # the face with its cave: blades round the yellow plate that carries the eyes
        face(b, s, W0, .76, "gun", **DARK); T_ = [[q("A"), b.q("A", -s), b.q("B", -s), q("B")]]; E_ = [(s * y, z) for y, z in ((.40, 3.78), (2.80, 3.78), (3.10, 3.46), (3.54, -1.14), (3.26, -1.44), (1.90, -1.44), (1.62, -1.16), (1.62, -.62), (1.38, -.40), (.40, -.40))]
        h_ = .080; drape(b, E_, T_, (1, 2), "red", h=h_, wh=.035); studs(b, [(s * y, z) for y, z in ((.62, -.18), (2.80, 3.48), (3.24, -1.14), (1.94, -1.16))], T_, (1, 2), h_ + .023, r=.052); F = B.Frame((4.35, 0, -4.35), (0, 1, 0), (0, 0, 1), (1, 0, 0))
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
    n, y0, y1 = (4 if TITAN else 6), (1.05 if TITAN else -.25), L * .87; p = (y1 - y0) / n; g_ = (y0 + .25) / (y1 + .25); w = lambda f: 1.36 - .66 * (g_ + (1 - g_) * f); Z = lambda f: .66 - .20 * (g_ + (1 - g_) * f); sec_ = lambda y, W_, h, g_=0.: [back(-W_ - g_, y, -.12), back(-W_ * .62 - g_ * .7, y, h + g_), back(W_ * .62 + g_ * .7, y, h + g_), back(W_ + g_, y, -.12)]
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

    if TITAN:
        # the Titan's armour step: a dark barbette on the roof with red plates, on it the turret ring, closed and finished without a weapon
        O = [(4.10, 1.15), (3.05, 2.08), (-.10, 2.08), (-1.05, 1.15)]; O = O + [(x, -y) for x, y in O[::-1]]; cx = 1.5; ring = lambda f, z: [V((cx + (x - cx) * f, y * f, z)) for x, y in O]
        R0, R1, R2 = ring(1.13, 2.95), ring(1.0, 4.62), ring(.90, 4.90); k.loft([R0, R1, R2], "gun", cap0=False, wh=.03); k.mid = V((cx, 0, 3.0))
        for i in range(8):
            j = (i + 1) % 8; k.skin([[R0[i].lerp(R1[i], .36), R0[j].lerp(R1[j], .36), R1[j], R1[i]]], .036, "red", inset=.10, wh=.012, low=False)
        F = B.Frame((cx, 0, 4.90), (1, 0, 0), (0, 1, 0), (0, 0, 1)); hoop(k, F, 0, 0, 1.50, 1.86, .125, "steel", n=16, wh=.025); disc(k, F, 0, 0, 1.52, .045, "gun", n=16, wh=.01); hoop(k, F, 0, 0, 1.02, 1.16, .060, "yellow", n=24, low=False, wh=.008); disc(k, F, 0, 0, .62, .085, "steel", n=12, low=False, wh=.02)
        k.bolts(F, [(math.cos(math.pi / 8 * i) * 1.68, math.sin(math.pi / 8 * i) * 1.68) for i in range(16)], r=.055, h=.15); k.bolts(F, [(math.cos(math.pi / 3 * i) * .44, math.sin(math.pi / 3 * i) * .44) for i in range(6)], r=.045, h=.100)
        for i in range(8): t = math.pi / 4 * (i + .5); c_, s_ = math.cos(t), math.sin(t); k.rect(B.Frame(F(c_ * .80, s_ * .80, 0), V((c_, s_, 0)), V((-s_, c_, 0)), (0, 0, 1)), -.10, .14, -.05, .05, .060, "steel", low=False, wh=.008)
        k.mid = b.mid

    # what only one side has: two vents (left) and a steel hatch (right) on the roof, slits and a long hatch in the face
    k.group("sign"); F = up(front, .045)
    for i in range(3): k.rect(F, .44, 1.28, 1.30 - i * .46, 1.54 - i * .46, .095, "gun", cut=.07, wh=.015); k.rect(F, .49, 1.23, 1.335 - i * .46, 1.505 - i * .46, .100, "hole", h0=.04, cut=.05, low=False, wh=.004); k.rect(F, .53, 1.19, 1.365 - i * .46, 1.475 - i * .46, .112, "lamp", h0=.04, cut=.04, low=False, wh=.012)
    k.rect(F, -1.10, -.54, -.10, 1.70, .095, "gun", cut=.13, wh=.018); k.rect(F, -1.01, -.63, 0, 1.60, .105, "hole", h0=.05, cut=.10, low=False, wh=.005); k.rect(F, -.90, -.74, .12, 1.05, .155, "steel", h0=.05, cut=.04, wh=.015); disc(k, F, -.82, 1.32, .15, .155, "steel", h0=.05, n=12, wh=.015)
    F = plane(b.q("P", -1), b.q("A", -1), b.q("X", -1), (1, 0, 0), (0, -1, 0), (0, 0, 1), o=(-1.0, -2.05, 3.6))
    for a in (-1.92, -.68): rows(k, up(F, .080), [(a, -.42), (a + 1.02, -.42), (a + 1.02, .42), (a, .42)][::1], .21, .13, mat="steel", frame="gun", w=.10, fh=.11, low=True)
    F = plane(b.q("P"), b.q("A"), b.q("X"), (1, 0, 0), (0, 1, 0), (0, 0, 1), o=(-2.6, 2.05, 2.9)); F = up(F, .03); k.rect(F, -.85, .85, -.52, .52, .100, "gun", cut=.12, wh=.02); k.rect(F, -.72, .72, -.40, .40, .130, "steel", h0=.05, cut=.08, taper=.02, wh=.016)
    for i in range(3): a = -.42 + i * .40; k.plate(F, [(a - .16, -.28), (a + .02, -.28), (a + .16, .28), (a - .02, .28)], .140, "hole", h0=.08, low=False, wh=.004)


def saddle(k):
    """what carries the launcher on the ring and turns with it (left out when the ring stands empty)"""
    k.group("saddle", mirror=True); cx = 1.5; e = lambda x0, x1, y, c, z: [V(p + (z,)) for p in ((x1, y - c), (x1 - c, y), (x0 + c, y), (x0, y - c), (x0, -y + c), (x0 + c, -y), (x1 - c, -y), (x1, -y + c))]
    k.tube((cx, 0, 4.94), (cx, 0, 5.12), 1.40, "steel", n=16, cap0=False, r2=1.34, wh=.03); k.loft([e(cx - 1.12, cx + 1.45, 1.02, .42, 5.10), e(cx - 1.12, cx + 1.45, 1.02, .42, 5.26), e(cx - 1.30, cx + 2.05, 1.22, .34, 5.56)], "gun", cap0=False, wh=.03)


if TITAN: main("constructor-6-behemoth-hand", "hand-behemoth/hull6", lambda k: (build(k), saddle(k)), edge=.052, ao=.55)
else: main("constructor-5-behemoth-hand", "hand-behemoth/hull5", build, edge=.052, ao=.55)
