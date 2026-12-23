"""Knight 3 by hand: the diamond hip with its two ribbed arms to the tracks, the six-sided bullet of the upper body on its turning drum. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knight3")
from kit3 import *


def build(k):
    k.group("hip", mirror=True); hip(k, dia(1.15, .10, .40, 1.26), dia(.07, .025, -1.0), .16, .82)
    for s in (1, -1):      # the arms: from the hip into the inner skirts, ribbed before and behind
        O = lambda y, zt, zb, a0, a1, b0, b1: [V((x, s * y, z)) for x, z in ((a0, zt), (a1, zt), (b1, zb + .10), (b1 - .08, zb), (b0 + .08, zb), (b0, zb + .10))]
        r0, r1 = O(.30, .26, -.40, -.26, .26, -.36, .36), O(1.36, .04, -.80, -.36, .02, -.62, .30); k.loft([r0, r1], "black", cap0=False, cap1=False, wh=.022); k.mid = sum(r0 + r1, V()) / 12
        wrap(k, at(r0, r1, .74), at(r0, r1, .84), range(6), .055, "steel", inset=0, wh=.014)
        for t in (.40, .51, .62): wrap(k, at(r0, r1, t), at(r0, r1, t + .070), (5, 0, 1), .050, "red", inset=0, wh=.012)
    # ---------------------------------------------------------------- the upper body
    k.group("head", mirror=True); m = lambda p, s: V((p[0], s * p[1], p[2])); mid = V((0, 0, .8)); A = V((.02, 0, 2.10)); half = lambda z: 1.46 - .49 * (z - .39)
    F0, B0, FL, BL, FU, BU = map(V, ((1.24, 0, -.49), (-1.20, 0, -.49), (1.50, 0, .39), (-1.46, 0, .39), (.90, 0, 1.90), (-.86, 0, 1.90)))
    side = [c0, d0, c1, d1, c2, d2] = [V(p) for p in ((.83, 1.33, -.11), (-.79, 1.33, -.11), (.76, 1.46, .39), (-.72, 1.46, .39), (.46, .72, 1.90), (-.42, .72, 1.90))]
    pts = [F0, B0, FL, BL, FU, BU, A] + side + [m(p, -1) for p in side]; f0, b0, fl, bl, fu, bu, a, C0, D0, C1, D1, C2, D2 = range(13)
    one = [(f0, C1, fl), (C1, f0, C0), (fl, C1, C2, fu), (b0, bl, D1), (b0, D1, D0), (bl, bu, D2, D1), (C0, D0, D1, C1), (C1, D1, D2, C2), (a, fu, C2), (a, C2, D2), (a, D2, bu)]
    k.solid(pts, one + [tuple(i + 6 if i > 6 else i for i in reversed(f)) for f in one] + [(f0, C0, C0 + 6), (b0, D0 + 6, D0), (C0, D0, D0 + 6, C0 + 6)], "black", wl=.022, wh=.034); k.mid = mid
    shield = []
    for s in (1, -1):
        S = lambda l: [(s * p, q) for p, q in l]; ff = plane(FL, m(c1, s), FU, (1, 0, .4)); fb = plane(BL, m(d1, s), BU, (-1, 0, .4)); C, D = m(c2, s), m(d2, s); on = lambda f, u, z: f(s * u * half(z), z)
        ef, eb, eC, eD = lambda u: FU.lerp(C, u), lambda u: BU.lerp(D, u), lambda u: A.lerp(C, u), lambda u: A.lerp(D, u)
        # the band from the brow over the roof to the nape: one red plate
        w = .425; shield += [[on(ff, 0, .45), on(ff, w, .45), ef(w), FU], [FU, ef(w), eC(w), A], [A, eC(w), eD(w)], [A, eD(w), eb(w), BU], [BU, eb(w), on(fb, w, .45), on(fb, 0, .45)]]
        # beside it the original's yellow stripe, front to back over the roof, in blocks
        u, w = .46, .65; k.skin([[on(ff, u, .45), on(ff, w, .45), ef(w), ef(u)], [ef(u), ef(w), eC(w), eC(u)], [eC(u), eC(w), eD(w), eD(u)], [eD(u), eD(w), eb(w), eb(u)], [eb(u), eb(w), on(fb, w, .45), on(fb, u, .45)]], .045, "yellow", inset=.010, wh=.018)
        for f in (ff, fb):
            for z in (.80, 1.17, 1.54): k.plate(f, S([(u * half(z) - .02, z), (w * half(z) + .02, z), (w * half(z + .05) + .02, z + .05), (u * half(z + .05) - .02, z + .05)]), .058, "gun", low=False, wh=.008)
        # red quarters folded round the corners, the roof's sides
        sd = lambda x, z: V((x, s * half(z), z)); xc = lambda z: .76 - .1987 * (z - .39); xd = lambda z: -.72 + .1987 * (z - .39)
        for f, X, t in ((ff, xc, 1), (fb, xd, -1)):
            k.skin([[on(f, .685, .45), sd(X(.45), .45), sd(X(1.87), 1.87), on(f, .685, 1.87)], [sd(X(.45), .45), sd(t * .55, .45), sd(t * .30, 1.87), sd(X(1.87), 1.87)]], .055, "red", inset=.012, wh=.022)
            k.bolts(f, S([(.78 * half(.56), .56), (.80 * half(1.68), 1.68), (.95 * half(.56), .56)]), r=.026, h=.075)
            T.lamp(k, f, *sorted((s * .81 * half(1.45), s * .93 * half(1.45))), 1.38, 1.52, h=.085, w=.03)
        k.skin([[ef(.685), C, eC(.685)], [eC(.685), C, D, eD(.685)], [eD(.685), D, eb(.685)]], .050, "red", inset=.012, wh=.018)
        # the flank between them: louvres below, the axle the gun turns on
        G = B.Frame((0, s * half(.39), .39), (1, 0, 0), V((0, -s * .49, 1)).normalized(), (0, s, .4)); T.slats(k, G, -.40, .42, .10, .52, 4, h=.075, mat="steel", frame="gun", w=.045)
        ax = lambda r, y: cross(r, r, s * y, 0, 1.32, 16); k.loft([ax(.48, .78), ax(.48, 1.06), ax(.42, 1.09)], "gun", cap0=False, wh=.016); k.loft([ax(.34, 1.05), ax(.34, 1.34)], "steel", cap0=False, cap1=False, wh=.012)
        k.mid = mid
        # the jaw: dark plates with a grille beside and below the eye box, front and back
        for q0, q1, cL, cB, o in ((F0, FL, c1, c0, 1), (B0, BL, d1, d0, -1)):
            j = plane(q0, m(cL, s), q1, (o, 0, -.2)); k.skin([[q0, m(cL, s), q1], [q0, m(cB, s), m(cL, s)]], .040, "gun", inset=.030, wh=.018)
            P = S([(.13, -.27), (1.02, .19), (1.16, .32), (.13, .32)]); k.plate(j, P, .075, "gun", h0=.02, taper=.012, wh=.012); Q = shrink(P, .88, .86); k.plate(j, Q, .080, "hole", h0=.03, low=False, wh=.004); bars(k, j, Q, 5, .105, .03)
        # a red foot on the flank
        G = B.Frame((0, s * 1.33, -.11), (1, 0, 0), V((0, s * .13, .50)).normalized(), (0, s, -.2)); k.plate(G, [(-.72, .07), (.76, .07), (.70, .46), (-.66, .46)], .045, "red", taper=.012, wh=.016); k.bolts(G, [(t, b) for t in (-.60, .64) for b in (.15, .38)], r=.024, h=.062); T.lamp(k, G, -.09, .13, .20, .31, h=.085, w=.035)
        # the brow's dark eyes, bolts
        P = S([(.09, 1.02), (.37, 1.16), (.35, 1.36), (.09, 1.27)]); k.plate(ff, P, .085, "gun", h0=.03, taper=.012, wh=.012); Q = shrink(P, .78, .76); k.plate(ff, Q, .090, "lamp", h0=.04, low=False, wh=.004); bars(k, ff, Q, 3, .102, .04, low=False)
        for f in (ff, fb): k.bolts(f, S([(.47, .56), (.28, 1.72)]), r=.026, h=.080)
    k.mid = mid; k.skin(shield, .060, "red", inset=.012, wh=.024)
    # a dark spine with ribs at the top of the nape: the rest of the back stays free for the emblem
    N = BU - BL; L = N.length; G = B.Frame(BL, (0, 1, 0), N / L, (-1, 0, .3)); k.rect(G, -.10, .10, L * .62, L, .095, "gun", h0=-.02, taper=.02, wh=.016)
    for i in range(5): b = L * (.655 + i * .068); k.rect(G, -.065, .065, b, b + .055, .115, "steel", h0=.05, low=False, wh=.010)
    # the drum the body turns on, closed below
    k.tube((0, 0, -.52), (0, 0, -.05), .80, "black", n=20, cap1=False, wh=.026); k.tube((0, 0, -.36), (0, 0, -.22), .86, "steel", n=20, wh=.018, cap0=False, cap1=False)


main("aggressor-3-knight-hand", FAMILY + "rumpf", build, edge=.034, ao=.34, ext=.06, dist=.13)
