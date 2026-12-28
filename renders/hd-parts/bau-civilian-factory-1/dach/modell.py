"""Civilian Factory 1, the roof (node fac1e): red slabs, two pipes that run round a calm framed field, two long intakes. The middle of the hall is y = .345."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-1/dach"; X0, X1, Y, Z = -9.90, 12.95, 11.015, 7.96


def build(k):
    k.group("dach", mirror=True); leib(k, [(X0, -Y, Z), (X1, -Y, Z), (X1, Y, Z), (X0, Y, Z)], UP); R = Frame((0, 0, Z), (1, 0, 0), (0, 1, 0), UP)
    for s in (1, -1):
        r = lambda x0, x1, y0, y1, **kw: armour(k, R, [(x0, s * y0), (x1, s * y0), (x1, s * y1), (x0, s * y1)], **{"h": .15, "bolts": .085, **kw}); e = .16
        r(X0 + e, -4.6, 0, 5.6); r(X0 + e, -3.3, 5.6, Y - e); r(-4.6, 3.6, 0, 3.75); r(-3.3, 4.2, 5.6, Y - e); r(4.2, X1 - e, 5.6, Y - e); r(12.0, X1 - e, 0, 5.6); k.fine = .3; r(-4.6, 12.0, 3.75, 5.6, h=.09, mat="black", bolts=0); k.fine = .7
        [edge_beam(k, (a, s * Y, Z + .02), (b, s * Y, Z + .02), .20, "gun") for a, b in ((X0, 1.5), (1.5, X1))]; k.fine = .8
        z = Z + .46; pipe(k, [(11.75, s * 4.35, Z), (11.75, s * 4.35, z), (-.6, s * 4.35, z), (-3.4, s * 2.35, z), (-7.6, s * 2.35, z), (-7.6, s * 2.35, Z)], .30, "gun", n=8, bend=.7, seg=2, cap=(False, False), rings=((1, .12), (1, .42), (1, .72), (3, .3), (3, .75)))
        pipe(k, [(11.3, s * 5.05, Z), (11.3, s * 5.05, Z + .32), (-1.1, s * 5.05, Z + .32), (-3.9, s * 3.15, Z + .32), (-6.6, s * 3.15, Z + .32), (-6.6, s * 3.15, Z)], .16, "steel", n=6, bend=.5, seg=2, cap=(False, False))
        k.fine = .7
        for x in (9.2, 4.9, .6): k.rect(R, x - .22, x + .22, *sorted((s * 3.86, s * 5.42)), .20, "gun", h0=0, wh=.03)
        k.fine = .85; einlass(k, Frame((0, 0, Z + .15), (1, 0, 0), (0, 1, 0), UP), -1.3, 1.9, s * 1.45, .72); k.fine = 1.
    k.fine = .7
    for x in (X0, X1): edge_beam(k, (x, -Y, Z + .02), (x, Y, Z + .02), .20, "gun")
    k.fine = 1.
    # ---- the calm field, room for the emblem
    q = lambda d, z: [V((x, y, z)) for x, y in ((3.75 + d, -3.62 + d), (11.85 - d, -3.62 + d), (11.85 - d, 3.62 - d), (3.75 + d, 3.62 - d))]; k.loft([q(0, Z), q(0, Z + .30), q(.10, Z + .40), q(.55, Z + .40), q(.62, Z + .22)], "gun", cap0=False, cap1=False, wh=.04); k.loft([q(.60, Z), q(.60, Z + .29)], "red", cap0=False, wh=.03)
    for s in (1, -1): [bolt(k, R, x, s * 3.29, .08, .40) for x in (4.1, 7.8, 11.5)]


main("civilian-factory-1-roof-hand", D, build)
halb(D, "dach", "d", 0, (0, .345, 0))
