"""Builder 3 by hand: the tall head (node head) with its one-sided things apart (group sign), the block between the tracks (node hip). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-bau")
from bau_kit import *
Q = dict(W=(-1.90, 2.70, 3.69), L=(-1.32, 1.12, .555), B=(-1.0, 1.145, -.03), E=(.495, .46, 1.725), F=(.94, 1.145, -.03), Z=(-2.26, 0, .57), R=(-3.30, 0, 2.33), T=(-1.37, 0, 4.26), G=(.16, 0, 2.88)); SH = (-.02, .853)
q = lambda n, s=1: V((Q[n][0], Q[n][1] * s, Q[n][2])); MID = V((-.9, 0, 1.6))


def broad(s, f=.42):
    """the frame between the two front planes of one side, on their common edge"""
    a, b, c, d = q("G"), q("W", s), q("E", s), q("T"); n1 = (b - a).cross(c - a).normalized(); n2 = (b - a).cross(d - a).normalized(); n1, n2 = [n if n.x > 0 else -n for n in (n1, n2)]; n = (n1 + n2).normalized(); u = V((-n.y, n.x, 0)).normalized(); return B.Frame(lerp(a, b, f), u, n.cross(u) if n.cross(u).z > 0 else -n.cross(u), n)


def build(k):
    k.stripe = ((0, 1, 1), .30)
    k.group("head", mirror=True); names = "WLBEF"; I = lambda n, s: names.index(n) + (5 if s < 0 else 0) if n in names else 10 + "ZRTG".index(n)
    F = [[I(n, s) for n in f] for s in (1, -1) for f in ("GEW", "GTW", "TRW", "FBE", "BLE", "ELW", "ZBL", "ZLW", "ZWR")] + [[I("E", 1), I("E", -1), I("G", 1)], [I("E", 1), I("E", -1), I("F", -1), I("F", 1)], [I("B", 1), I("B", -1), I("F", -1), I("F", 1)], [I("B", 1), I("B", -1), I("Z", 1)]]
    k.solid([q(n, s) for s in (1, -1) for n in names] + [q(n) for n in "ZRTG"], F, "black", wl=.018, wh=.028); k.mid = MID
    tip = lerp((q("E") + q("E", -1)) / 2, q("G"), .52); lo = {s: lerp(q("F", s), q("E", s), .175) for s in (1, -1)}
    # the face: one yellow shield with a pointed top, the warning bar below it
    k.skin([[q("E"), tip, q("E", -1)], [q("E"), q("E", -1), lo[-1], lo[1]]], .045, "yellow", inset=.030, wh=.018)
    W = plane(q("E"), q("E", -1), q("F"), (0, 1, 0), (0, 0, 1), (1, 0, .2), o=(.9, 0, .135)); k.plate(W, [(-.99, -.115), (.99, -.115), (.95, .115), (-.95, .115)], .045, "black", wh=.010); k.plate(W, [(-.95, -.08), (.95, -.08), (.915, .08), (-.915, .08)], .056, "stripe", low=False, wh=.004)
    k.bolts(W, [(s * a, b) for s in (1, -1) for a, b in ((.82, .235), (.47, 1.42), (.64, .83))], r=.024, h=.066)
    for s in (1, -1):
        r = lambda n: q(n, s); g = lambda a, b, f: lerp(r(a), r(b), f); k.mid = MID
        # the two great front planes of a side are one red plate, so are the rear one and the strip below its edge
        k.skin([[r("E"), tip, r("G")], [r("E"), r("G"), r("W")], [r("G"), r("T"), r("W")]], .050, "red", inset=.030, wh=.018); r2, w2 = g("R", "Z", .26), g("W", "L", .20)
        k.skin([[r("T"), r("R"), r("W")], [r("R"), r("W"), w2, r2]], .050, "red", inset=.030, wh=.018)
        # the flank: red, with the round vent; at its foot a yellow field
        k.skin([[r("E"), r("W"), r("L")], [r("E"), r("L"), g("L", "B", .55)]], .045, "red", inset=.030, wh=.016)
        W = plane(r("E"), r("W"), r("L"), (1, 0, 0), (0, 0, 1), (.2, s, 0), o=r("E") * .30 + r("L") * .40 + r("W") * .30); disc(k, W, 0, 0, .47, .070, "gun", n=16, wh=.014); W = B.Frame(W.o + W.n * .06, W.u, W.v, W.n); T.grille(k, W, 0, 0, .43, bars=5, h=.075, n=16)
        k.panel([g("L", "B", .55), r("B"), r("E")], "gun", inset=.030, h=.035, wh=.012); k.panel([r("F"), r("B"), r("E")], "yellow", inset=.030, h=.045, clip=[((0, 0, 1), -1, .52)], wh=.014, bolts=.022, bolt_in=.07); k.panel([r("F"), r("B"), r("E")], "red", inset=.030, h=.045, clip=[((0, 0, 1), .54, 9)], wh=.014)
        # the machinery behind: a dark field of slats framed in steel, a red foot
        W = plane(r2, w2, r("L"), r("W") - r("R"), (0, 0, 1), (-1, s, -.5)); X = [r2, w2, r("L"), r("Z")]; rows(k, W, shrink(flat(W, X), .115), .30, .12, mat="steel", frame="gun", w=.07, fh=.07, share=.60, low=True)
        k.panel([r("Z"), r("B"), r("L")], "red", inset=.035, h=.035, wh=.012)
        # the shoulder: a drum the arm's hub turns before, a red roof over it
        X = lambda y: (SH[0], s * y, SH[1]); k.tube(X(.45), X(.86), .50, "black", n=16, cap0=False, wh=.018); k.tube(X(.72), X(.90), .44, "steel", n=16, cap0=False, wh=.014)
        P = [V((x, s * y, z)) for x, y, z in ((-.26, 1.28, 1.80), (.31, 1.28, 1.80), (.36, .50, 1.60), (-.52, .50, 1.62), (-.28, 1.28, 1.36), (.33, 1.28, 1.36), (.38, .55, 1.22), (-.54, .55, 1.22))]; k.hull(P, "red", wl=.026, wh=.04)
        W = plane(P[0], P[1], P[2], (1, 0, 0), (0, s, 0), (0, 0, 1)); c = sum(P[:4], V((0, 0, 0))) / 4; a, b = flat(W, [c])[0]; k.rect(W, a - .16, a + .24, b + .04, b + .30, .030, "gun", cut=.04, wh=.010)
        for i in range(3): k.rect(W, a - .11, a + .19, b + .075 + i * .070, b + .115 + i * .070, .044, "hole", h0=.01, low=False, wh=.003)
        W = plane(P[0], P[1], P[4], (1, 0, 0), (0, 0, 1), (0, s, 0)); T.lamp(k, W, -.10, .10, -.05, .05, h=.055, w=.03)
    W = plane(q("B"), q("B", -1), q("Z"), (0, 1, 0), (0, 0, 1), (-1, 0, -1)); k.panel([q("B"), q("B", -1), q("Z")], "yellow", inset=.10, h=.035, out=(-1, 0, -1), wh=.012)

    # what only one side has: the round hatch (right, room for an emblem), the yellow bars (left), the lamp beside the eyes, handle and slits behind
    k.group("sign"); W = broad(1); k.mid = MID; disc(k, W, 0, 0, .70, .060, "gun", h0=-.16, n=20, wh=.014); hoop(k, W, 0, 0, .55, .65, .095, "yellow", h0=.03, n=20, wh=.014); disc(k, W, 0, 0, .515, .080, "yellow", h0=.03, n=20, wh=.012); k.bolts(W, [(math.cos(t) * .60, math.sin(t) * .60) for t in [math.pi / 4 * i + .39 for i in range(8)]], r=.024, h=.112)
    k.rect(W, .57, .80, -.11, .11, .125, "steel", h0=-.10, cut=.03, wh=.012)
    W = broad(-1, .355); k.rect(W, -.70, .70, -.40, .40, .060, "gun", h0=-.20, cut=.05, wh=.014); W2 = B.Frame(W.o + W.n * .055, W.u, W.v, W.n); rows(k, W2, [(-.60, -.30), (.60, -.30), (.60, .30), (-.60, .30)], .20, .085, mat="yellow", frame="gun", w=.045, fh=.060, share=.60); k.bolts(W, [(a, b) for a in (-.655, .655) for b in (-.31, .31)], r=.022, h=.080)
    W = plane(q("E"), q("E", -1), q("F"), (0, 1, 0), (0, 0, 1), (1, 0, .2), o=(.8, -.60, .56)); T.lamp(k, W, -.085, .085, -.06, .06, h=.085, w=.035)
    W = plane(q("T"), q("R"), q("W"), q("W") - q("T"), (0, 0, 1), (-1, 0, 1)); p = flat(W, [q("T") * .42 + q("R") * .20 + q("W") * .38, q("T") * .20 + q("R") * .42 + q("W") * .38]); c = [(p[0][i] + p[1][i]) / 2 for i in (0, 1)]
    for i in range(3): b = c[1] - .30 + i * .30; k.rect(W, c[0] - .42 + i * .08, c[0] + .42 + i * .08, b - .085, b + .085, .066, "gun", cut=.04, wh=.010); k.rect(W, c[0] - .36 + i * .08, c[0] + .36 + i * .08, b - .035, b + .035, .092, "steel", cut=.02, wh=.010)
    W = plane(q("T"), q("R"), q("W", -1), q("W", -1) - q("T"), (0, 0, 1), (-1, 0, 1)); p = flat(W, [q("T") * a + q("R") * b + q("W", -1) * (1 - a - b) for a, b in ((.56, .08), (.40, .26), (.12, .50))]); k.plate(W, [(p[0][0] + .17, p[0][1] + .12), (p[1][0] + .24, p[1][1]), (p[2][0] + .17, p[2][1] - .16), (p[2][0] - .19, p[2][1] - .16), (p[1][0] - .17, p[1][1]), (p[0][0] - .19, p[0][1] + .12)], .062, "gun", wh=.012)
    f = [W(*p[i], .15) for i in range(3)]; k.tube(f[0], f[1], .060, "steel", n=10, wh=.012); k.tube(f[1], f[2], .060, "steel", n=10, wh=.012)
    for i in range(3): k.tube(W(*p[i], .03), W(*p[i], .165), .080, "gun", n=10, wh=.012)

    k.group("hip", mirror=True); k.hull([V((x, y * s, z)) for x, y, z in ((-.74, .88, .75), (.74, .88, .75), (-.30, .30, -.40), (.29, .30, -.40), (-.45, .86, .10), (.45, .86, .10)) for s in (1, -1)], "black", wh=.025)
    for s in (1, -1): k.hull([V((x, y * s, z)) for x, y, z in ((-.62, .58, .42), (.62, .58, .42), (-.30, .28, -.36), (.29, .28, -.36), (-.30, 1.16, -.62), (.30, 1.16, -.62), (-.52, 1.16, .12), (.58, 1.16, .12))], "black", wh=.025)
    k.tube((.013, 0, .70), (.013, 0, .80), .80, "steel", n=24, cap0=False, wh=.018)
    for a, b, o in (((.29, -.40), (.74, .75), (1, 0, -.4)), ((-.30, -.40), (-.74, .75), (-1, 0, -.4))):
        W, h = slope(a, b, o); k.plate(W, [(-.24, -h + .10), (.24, -h + .10), (.46, h - .10), (-.46, h - .10)], .045, "yellow", taper=.012, wh=.014); rows(k, W, [(-.16, -.20), (.16, -.20), (.24, .22), (-.24, .22)], .105, .095, mat="steel", frame="gun", w=.045)
        for s in (1, -1): k.plate(W, [(s * .31, -h + .10), (s * .42, -h + .13), (s * .80, h - .10), (s * .53, h - .10)], .045, "red", taper=.012, wh=.014)
        k.bolts(W, [(s * a, b) for s in (1, -1) for a, b in ((.38, h - .17), (.62, h - .17), (.18, -h + .17))], r=.020, h=.062)


main("constructor-3-builder-hand", "hand-builder/hull", build, edge=.032, ao=.32)
