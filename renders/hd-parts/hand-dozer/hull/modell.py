"""Dozer 1 by hand: the head with its raised rear (node head) and the block between the tracks (node hip). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-bau")
from bau_kit import *
Q = dict(A=(-2.30, .365, 2.81), C=(-3.42, .37, 1.76), S=(-2.27, 1.46, 1.55), N=(-.76, .37, 1.90), M=(.65, .36, 1.64), P=(1.045, .76, .81), Q=(1.22, 1.105, .27), U=(.86, .865, -.02), D=(-.94, .875, -.03))
q = lambda n, s=1: V((Q[n][0], Q[n][1] * s, Q[n][2])); REAR, FRONT = V((-2.0, 0, 1.4)), V((.1, 0, .6)); SH = (.115, .945)


def build(k):
    k.group("head", mirror=True); names = list(Q); I = lambda n, s: names.index(n) + (len(names) if s < 0 else 0)
    F = [[I(n, s) for n in f] for s in (1, -1) for f in ("NAS", "ACS", "CDS", "DNS", "DMN", "DPM", "DQP", "DUQ")] + [[I(a, 1), I(a, -1), I(b, -1), I(b, 1)] for a, b in ("AN", "NM", "MP", "PQ", "QU", "UD", "DC", "CA")]
    k.solid([q(n, s) for s in (1, -1) for n in names], F, "black", wl=.016, wh=.026)
    for s in (1, -1):
        g = lambda a, b, f: lerp(q(a, s), q(b, s), f); r = lambda n: q(n, s); side = (0, s, .2)
        # the rear: one red plate folded over cheek, back and the edge above the stripes
        k.mid = REAR; k.skin([[r("N"), r("A"), r("S")], [r("A"), r("C"), r("S")], [r("N"), r("S"), g("S", "D", .07), g("N", "D", .22)]], .045, "red", inset=.026, wh=.016)
        k.panel([g("S", "D", .07), g("N", "D", .22), g("N", "D", .47), g("S", "D", .27)], "black", inset=.02, h=.030, wh=.008); k.panel([g("S", "D", .07), g("N", "D", .22), g("N", "D", .47), g("S", "D", .27)], "stripe", inset=.055, h=.042, low=False, wh=.004)
        k.panel([g("S", "D", .27), g("N", "D", .47), r("D")], "red", inset=.026, h=.045, wh=.016, bolts=.024, bolt_in=.07)
        k.panel([r("C"), r("D"), r("S")], "red", inset=.045, h=.040, wh=.014)
        # the cheek's window: a dark plate with a tall slab and two lenses
        W = plane(r("N"), r("A"), r("S"), g("A", "S", .5) - r("N"), (0, 0, 1), (.4, s, .6)); T0 = shrink(flat(W, [r("N"), r("A"), r("S")]), .13); c = lambda i, f: tuple(T0[i][j] * (1 - f) + T0[(i + 1) % 3][j] * f for j in (0, 1)); X = [c(i, f) for i in range(3) for f in (.17, .83)]; k.plate(W, X, .080, "gun", h0=.0, taper=.02, wh=.012); k.plate(W, shrink(X, .055), .088, "black", h0=.03, wh=.006, low=False)
        p = flat(W, [r("N") * .20 + r("A") * .46 + r("S") * .34, r("N") * .46 + r("A") * .33 + r("S") * .21, r("N") * .42 + r("A") * .17 + r("S") * .41, r("N") * .24 + r("A") * .22 + r("S") * .54])
        a, b = p[0]; k.plate(W, [(a - .10, b - .20), (a + .10, b - .20), (a + .135, b - .15), (a + .135, b + .10), (a + .06, b + .20), (a - .06, b + .20), (a - .135, b + .10), (a - .135, b - .15)], .125, "steel", h0=.05, taper=.025, wh=.014); k.rect(W, a - .075, a + .075, b - .13, b + .08, .134, "glass", h0=.05, cut=.03, low=False, wh=.006)
        for (a, b), z in ((p[1], .125), (p[2], .125)): disc(k, W, a, b, z, .125, "steel", h0=.05, n=16, r1=z * .86, wh=.012); disc(k, W, a, b, z * .62, .140, "lamp", h0=.05, n=16, low=False, wh=.008)
        k.bolts(W, shrink(X, .045), r=.020, h=.092)
        # the back's side vent
        W = plane(r("A"), r("C"), r("S"), r("S") - r("C"), (0, 0, 1), (-1, s, .5)); rows(k, W, shrink(flat(W, [r("A"), r("C"), r("S")]), .17), .125, .070, mat="steel", frame="gun", w=.05, fh=.075)
        # the front part's flank: dark instrument strip under the roof's edge, one red plate folded round to the front, stripes at its foot
        k.mid = FRONT; m1, n1 = g("M", "D", .23), g("N", "D", .25); k.skin([[n1, m1, r("D")], [r("D"), m1, r("P")], [m1, r("M"), r("P")], [r("D"), r("P"), r("Q")]], .045, "red", inset=.026, wh=.016)
        k.panel([r("N"), r("M"), m1, n1], "gun", inset=.024, h=.040, out=side, wh=.012); W = plane(r("N"), r("M"), m1, r("M") - r("N"), (0, 0, 1), side); u = flat(W, [lerp(g("N", "M", t), lerp(n1, m1, t), .5) for t in (.20, .40, .58, .74, .88)])
        k.rect(W, u[0][0] - .10, u[0][0] + .10, u[0][1] - .055, u[0][1] + .055, .070, "steel", cut=.02, wh=.008); [k.rect(W, u[1][0] - .10 - w, u[2][0] + .10 + w, (u[1][1] + u[2][1]) / 2 - .050 - w, (u[1][1] + u[2][1]) / 2 + .050 + w, h, m, h0=.02, cut=.02, low=False, wh=.006) for w, h, m in ((.018, .058, "black"), (0, .068, "lamp"))]; T.lamp(k, W, u[3][0] - .07, u[3][0] + .07, u[3][1] - .035, u[3][1] + .035, h=.075, w=.025)
        lo = [g("D", "Q", .40), g("D", "Q", .955), lerp(g("D", "Q", .955), r("P"), .27), lerp(g("D", "Q", .40), r("P"), .13)]; k.panel(lo, "black", inset=.004, h=.052, h0=.02, out=(0, s, -.3), wh=.006); k.panel(lo, "stripe", inset=.03, h=.060, h0=.03, out=(0, s, -.3), low=False, wh=.004)
        # the shoulder: a dark drum with two red collars, the arm's hub turns before it
        X = lambda y: (SH[0], s * y, SH[1]); k.tube(X(.40), X(1.0), .46, "black", n=20, cap0=False, wh=.016)
        for y in (.64, .82): k.tube(X(y), X(y + .125), .515, "red", n=20, cap0=y < .7, wh=.018)
        k.tube(X(.955), X(1.02), .38, "steel", n=16, cap0=False, wh=.012)
    # the roof: red from the front window up to the grille
    k.mid = FRONT; n2 = {s: lerp(q("N", s), q("A", s), .33) for s in (1, -1)}; k.skin([[q("N"), q("N", -1), n2[-1], n2[1]], [q("M"), q("M", -1), q("N", -1), q("N")]], .045, "red", inset=.024, out=(.3, 0, 1), wh=.016)
    k.skin([[q("M"), q("M", -1), q("P", -1), q("P")], [q("P"), q("P", -1), q("Q", -1), q("Q")]], .045, "red", inset=.026, wh=.016)
    W = plane(n2[1], n2[-1], q("A"), (0, 1, 0), (-1, 0, 1), (.5, 0, 1)); rows(k, W, shrink(flat(W, [n2[1], n2[-1], q("A", -1), q("A")]), .075), .175, .110, mat="steel", frame="gun", w=.05, fh=.085, lean=(.35, 1.), share=.54, low=True)
    W = plane(q("P"), q("P", -1), q("Q"), (0, 1, 0), (0, 0, 1), (1, 0, .3), o=(1.13, 0, .54))
    for s in (1, -1): k.plate(W, [(s * .62, -.17), (s * .88, -.17), (s * .66, .13)], .058, "yellow", h0=.02, wh=.006); k.bolts(W, [(s * .97, -.215), (s * .50, -.215)], r=.022, h=.066)
    W = plane(q("Q"), q("Q", -1), q("U"), (0, 1, 0), (0, 0, 1), (1, 0, -1), o=(1.04, 0, .125)); rows(k, W, [(-.45, -.13), (.45, -.13), (.45, .13), (-.45, .13)], .09, .06, mat="steel", frame="gun", w=.04)
    for s in (1, -1): T.lamp(k, W, *sorted((s * .62, s * .80)), -.06, .06, h=.08, w=.035)
    # the back: the round hatch with its yellow signs, the steel lid below
    W = plane(q("A"), q("A", -1), q("C"), (0, 1, 0), (0, 0, 1), (-1, 0, 1), o=(-2.86, 0, 2.285)); hoop(k, W, 0, .385, .255, .305, .070, "gun", h0=-.01, n=24, wh=.010); disc(k, W, 0, .385, .25, .040, "black", h0=-.01, n=24, wh=.006); disc(k, W, 0, .385, .075, .070, "yellow", n=12, wh=.010)
    for i in range(5):
        t = math.pi / 2 + i * 2 * math.pi / 5; e = lambda r, d: (math.cos(t + d) * r, .385 + math.sin(t + d) * r); k.plate(W, [e(.115, -.36), e(.155, -.44), e(.215, -.46), e(.228, 0), e(.215, .46), e(.155, .44), e(.115, .36)], .060, "yellow", h0=.02, low=False, wh=.006)
    k.rect(W, -.315, .315, -.695, .025, .055, "gun", cut=.05, wh=.012); k.rect(W, -.255, .255, -.635, -.035, .085, "steel", cut=.04, taper=.02, wh=.014)
    for b in (-.50, -.335, -.17): k.rect(W, -.17, .17, b - .022, b + .022, .091, "hole", h0=.05, cut=.015, low=False, wh=.003)
    k.bolts(W, [(s * .285, b) for s in (1, -1) for b in (-.60, -.07)], r=.020, h=.068)
    # below: the big yellow slats
    c0, c1 = [{s: lerp(q("C", s), q("D", s), f) for s in (1, -1)} for f in (.06, .80)]; W = plane(c0[1], c0[-1], c1[1], (0, 1, 0), (0, 0, 1), (-1, 0, -1)); rows(k, W, shrink(flat(W, [c0[1], c0[-1], c1[-1], c1[1]]), .10), .285, .085, mat="yellow", frame="red", w=.06, fh=.06, share=.70, lean=(1., .75), low=True)

    k.group("hip", mirror=True); PR = [(0, .53), (.36, -.53), (1.34, -.53), (1.78, .53)]; prism(k, PR, -.88, .88, "black", wl=.02, wh=.03); k.tube((.933, 0, .50), (.933, 0, .565), .82, "steel", n=24, cap0=False, cap1=False, wh=.012)
    W, h = slope(PR[2], PR[3], (1, 0, -.4)); rows(k, W, [(-.42, -h + .16), (.42, -h + .16), (.50, h - .26), (-.50, h - .26)], .125, .075, mat="steel", frame="gun", w=.06)
    for s in (1, -1): k.plate(W, [(s * .53, -h + .07), (s * .82, -h + .07), (s * .82, h - .08), (s * .61, h - .08)], .045, "red", taper=.012, wh=.014); T.lamp(k, W, *sorted((s * .655, s * .775)), .10, .24, h=.075, w=.028); k.bolts(W, [(s * .59, -h + .13), (s * .76, -h + .13), (s * .76, h - .14)], r=.020, h=.062)
    W, h = slope(PR[1], PR[0], (-1, 0, -.3)); k.plate(W, [(-.50, -h + .08), (.50, -h + .08), (.60, h - .08), (-.60, h - .08)], .045, "red", taper=.014, wh=.014); rows(k, W, [(-.28, -.22), (.28, -.22), (.28, .20), (-.28, .20)], .10, .10, mat="steel", frame="gun", w=.05)
    for s in (1, -1): k.rect(W, *sorted((s * .66, s * .82)), -h + .10, h - .10, .035, "gun", cut=.03, wh=.010); T.lamp(k, W, *sorted((s * .69, s * .79)), .18, .30, h=.06, w=.02); k.bolts(W, [(s * .44, -h + .15), (s * .52, h - .15)], r=.020, h=.062)


main("constructor-1-dozer-hand", "hand-dozer/hull", build, edge=.030, ao=.32)
