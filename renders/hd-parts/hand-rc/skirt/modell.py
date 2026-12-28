"""The skirts of the Resource Carriers 2 and 5 by hand, both faces alike, in the Grunt 2's and Behemoth 5's manner, drawn in, so that the belt shows all round.
skirt2 in the carrier's own size, skirt5 in half of it (put on with s2), so that both share one density and one size of wear. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-bau")
from bau_kit import *
G2 = [(-3.077, .59), (3.077, .59), (3.25, .42), (3.01, -.54), (2.90, -.59), (-2.90, -.59), (-3.01, -.54), (-3.25, .42)]
G5 = [(-3.345, .4445), (3.345, .4445), (3.475, .22), (2.78, -.366), (2.69, -.3955), (-2.69, -.3955), (-2.78, -.366), (-3.475, .22)]


def tray(k, G, s, c, belt, out, ring):
    """the dark floor behind the belt's edge and the tray on it; c: where the belt's middle lies"""
    R = lambda d, y: [V((x, c + s * y, z)) for x, z in shrink(G, d)]
    k.loft([R(ring * .55, belt - .16), R(ring * .55, belt - .02), R(ring * 1.05, belt - .02)], "hole", cap0=False, cap1=False, wh=.006)
    k.loft([R(ring * 1.0, belt - .05), R(ring * 1.0, out - .055), R(ring * 1.55, out)], "gun", cap0=False, wh=.014); return B.Frame((0, c + s * out, 0), (1, 0, 0), (0, 0, 1), (0, s, 0))


def middle(k, F, x0, x1, z0, z1, xh):
    """red strip, yellow sill, the original's four bars and beside them its hook; xh: where the bars end"""
    h = z1 - z0; k.rect(F, x0, x1, z1 - h * .16, z1, .050, "red", taper=.012, wh=.012); k.rect(F, x0, x1, z0, z0 + h * .15, .050, "yellow", taper=.012, wh=.012); a, b = z0 + h * .19, z1 - h * .20; k.rect(F, x0, x1, a, b, .012, "hole", low=False, wh=.003); g = b - a
    for i in range(4): k.tube(F(x0 + .06, a + g * (.125 + i * .25), .040), F(xh, a + g * (.125 + i * .25), .040), g * .080, "steel", n=8, wh=.007)
    for q in (x0 + .02, xh): k.rect(F, q, q + .06, a, b, .085, "gun", wh=.010)
    u = g / .60; X = xh + .20; Z = (a + b) / 2; k.loft([[F(X + p * u, Z + q * u, h_) for p, q in ((0, -.24), (.16, -.24), (.16, .02), (.50, .02), (.62, -.14), (.73, -.08), (.65, .16), (.54, .22), (0, .22))] for h_ in (0., .085)], "steel", cap0=False, wh=.014)


def build(k):
    k.group("skirt2"); z0, z1 = -.385, .385
    for s in (1, -1):
        F = tray(k, G2, s, 0, .93, 1.14, .10); e = lambda z: (2.80, 2.98)[z > 0]
        for d in (1, -1):
            k.plate(F, [(d * 1.62, z0), (d * 2.79, z0), (d * 2.985, z1), (d * 1.62, z1)], .052, "red", taper=.016, wh=.013)      # the red ends, one large plate each
            k.plate(F, [(d * 1.70, z0 + .06), (d * 2.16, z0 + .06), (d * 1.98, z0 + .26), (d * 1.70, z0 + .26)], .062, "yellow", h0=.03, low=False, wh=.008)
            k.bolts(F, [(d * 1.70, z1 - .08), (d * 2.86, z1 - .08), (d * 2.68, z0 + .08), (d * 2.28, z0 + .08), (d * 2.28, z1 - .08)], r=.034, h=.072)
        K = B.Frame(F(-1.12, 0), F.u, F.v, F.n); k.rect(K, -.44, .40, z0, z1, .052, "red", taper=.016, wh=.013); T.slats(k, B.Frame(K(0, 0, .052), K.u, K.v, K.n), -.25, .21, -.22, .22, 4, h=.060, mat="steel", frame="gun", w=.05)      # the vent
        k.bolts(K, [(-.37, .31), (-.37, -.31), (.33, .31), (.33, -.31)], r=.030, h=.072); middle(k, F, -.66, 1.56, z0, z1, .46)
    k.group("skirt5"); z0, z1 = -.245, .30
    for s in (1, -1):
        F = tray(k, G5, s, .0275, .892, 1.195, .085); w = lambda z: 2.60 + (z - z0) * (3.18 - 2.60) / .46
        for d in (1, -1):
            k.plate(F, [(d * 1.72, z0), (d * w(z0), z0), (d * w(z0 + .46), z0 + .46), (d * 3.13, z1), (d * 1.72, z1)], .052, "red", taper=.016, wh=.013)
            c = d * 2.42; disc(k, F, c, .035, .205, .080, "gun", n=16, r1=.190, h0=.02, wh=.010); hoop(k, F, c, .035, .105, .160, .108, "yellow", n=16, h0=.06, wh=.008); disc(k, F, c, .035, .075, .125, "steel", n=12, r1=.062, h0=.06, wh=.010)      # the original's round cover
            k.bolts(F, [(d * 1.79, z1 - .06), (d * 1.79, z0 + .06), (d * 3.04, .215), (d * 2.56, z0 + .055), (d * 2.98, z1 - .05)], r=.030, h=.072)
        for x, y in ((-1.66, -.82), (1.02, 1.66)): k.rect(F, x, y, z0, z1, .052, "red", taper=.016, wh=.013)
        K = B.Frame(F(-1.24, .0275), F.u, F.v, F.n); T.slats(k, B.Frame(K(0, 0, .052), K.u, K.v, K.n), -.24, .24, -.145, .145, 3, h=.060, mat="steel", frame="gun", w=.045)
        k.plate(F, [(1.10, z0 + .06), (1.58, z0 + .06), (1.42, z1 - .08), (1.10, z1 - .08)], .064, "yellow", h0=.03, wh=.009); k.bolts(F, [(1.59, z1 - .06), (1.10 + .06, z0 + .11), (1.10 + .06, z1 - .13), (-1.60, z1 - .06), (-1.60, z0 + .06), (-.88, z1 - .06), (-.88, z0 + .06)], r=.027, h=.080)
        middle(k, F, -.76, .96, z0, z1, .16)


main("resource-carrier-skirt-hand", "hand-rc/skirt", build, edge=.024, ao=.28)
