"""Garrison 1, the roof (node ga1e): one half, mirrored, set twice. Heavy bolted rim, broad plates of grey metal, a calm red field in a sunken frame."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-garrison-1/dach"; X, Y = 15.03, 13.70


def build(k):
    k.group("dach", mirror=True); R = Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), UP); e = -.35; leib(k, [(e, -Y, -.12), (X, -Y, -.12), (X, Y, -.12), (e, Y, -.12)], UP); A = lambda x0, x1, y0, y1, mat="extra", **kw: armour(k, R, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], mat=mat, **{"h": .06, **kw})
    edge_beam(k, (X - .02, -Y - .28, .0), (X - .02, Y + .28, .0), .30, "gun"); w = 1.55
    for s in (1, -1):      # the rim and its bolts, the plates round the field, a grate in every corner
        edge_beam(k, (e, s * (Y - .02), .0), (X, s * (Y - .02), .0), .30, "gun", cap0=False); a = lambda y0, y1: sorted((s * y0, s * y1)); A(e, X - .18, *a(Y - w, Y - .18), h=.16); [bolt(k, R, .8 + 1.55 * i, s * (Y - .82), .12, .16) for i in range(9)]
        A(e, 6.95, *a(6.95, Y - w)); A(6.95, X - w, *a(6.95, Y - w)); [bolt(k, R, x, s * y, .10, .06) for x, y in ((7.5, 7.5), (12.9, 7.5), (7.5, 11.6), (12.9, 11.6), (6.4, 7.5), (6.4, 11.6))]
        vents(k, R, 8.6, 11.6, *a(8.5, 10.7), n=6, h=.17); [bolt(k, R, X - .82, s * (1.0 + 1.6 * i), .12, .16) for i in range(7)]
    A(X - w, X - .18, -Y + w, Y - w, h=.16); A(6.95, X - w, -6.95, 0); A(6.95, X - w, 0, 6.95)
    # ---- the field: a dark groove, a heavy frame, a calm red plate
    for s in (1, -1): k.rect(R, e, 6.75, *sorted((s * 5.75, s * 6.75)), .20, "gun", h0=-.13, wh=.06); [bolt(k, R, 1.2 + 1.65 * i, s * 6.25, .10, .20) for i in range(4)]
    k.rect(R, 5.75, 6.75, -5.75, 5.75, .20, "gun", h0=-.13, wh=.06); [bolt(k, R, 6.25, y, .10, .20) for y in (-4.6, -2.3, 0, 2.3, 4.6)]
    q = 5.45; k.plate(R, [(e, -q), (q - .7, -q), (q, -q + .7), (q, q - .7), (q - .7, q), (e, q)], .12, "red", h0=-.13, wh=.06); [bolt(k, R, x, s * 4.85, .12, .12) for x in (1.6, 4.4) for s in (1, -1)]; [bolt(k, R, 4.85, y, .12, .12) for y in (-1.6, 1.6)]


main("garrison-1-roof-hand", D, build)
for n, d in (("v", 0), ("h", 180)): stellen(D, "dach", n, d, (1.19, -.26, 10.54), schnitt=((1, 0, 0), 0))
