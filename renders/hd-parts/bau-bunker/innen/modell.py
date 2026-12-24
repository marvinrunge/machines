"""Bunker, the room (node interior, mirrored half), seen from inside: dark plates, three ribs, a slab floor with two bays marked out, lamps under the ceiling."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/bau-teile", "C:/Projekte/machines/renders/hd-parts/bau-bunker"]; from masse import *
D = "bau-bunker/innen"; A, B_, W2, H, FL, XE = -9., 6., 8., 6.9, .02, 6.42


def build(k):
    k.group("raum", mirror=True); k.g["boden"] = -99; m = dict(low=False, wh=.02, h0=-.02); k.stripe = ((.001, 1, 1), .55)
    face(k, [(A, -W2, FL), (XE, -W2, FL), (XE, W2, FL), (A, W2, FL)], UP); face(k, [(A, -W2, H), (B_, -W2, H), (B_, W2, H), (A, W2, H)], (0, 0, -1)); face(k, [(A, -W2, FL), (A, W2, FL), (A, W2, H), (A, -W2, H)], (1, 0, 0))
    G = Frame((0, 0, FL), (1, 0, 0), (0, 1, 0), UP); xs = (-9, -5.25, -1.5, 2.25, 6)
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in ((-8, -4), (-4, 0), (0, 4), (4, 8)): k.rect(G, x0 + .03, x1 - .03, y0 + .03, y1 - .03, .03, "gun", **m)
    k.rect(G, 6.03, 6.4, -4.2, 4.2, .03, "stripe", **m)
    for s in (1, -1):      # the bays: yellow lines round x -4.5, y +-4, open to the gate
        for y in (1.2, 6.8): k.rect(G, -7.6, -1.2, *sorted((s * (y - .09), s * (y + .09))), .045, "yellow", **m)
        k.rect(G, -7.78, -7.6, *sorted((s * 1.11, s * 6.89)), .045, "yellow", **m)
        face(k, [(A, s * W2, FL), (B_, s * W2, FL), (B_, s * W2, H), (A, s * W2, H)], (0, -s, 0)); Q = Frame((0, s * W2, 0), (1, 0, 0), (0, 0, 1), (0, -s, 0)); pf = (-6., -1.5, 3.)
        for x0, x1 in zip((-9, *pf), (*pf, 6)):
            for z0, z1 in ((.12, 2.4), (2.4, 6.4)): armour(k, Q, [(x0 + .04, z0), (x1 - .04, z0), (x1 - .04, z1), (x0 + .04, z1)], h=.05, mat="gun", gap=.04, bolts=.07, bolt_in=.42, low=False)
        for x in pf: k.box((x - .3, min(s * 7.62, s * 8.05), FL), (x + .3, max(s * 7.62, s * 8.05), H), "extra", cap0=False, cap1=False, wh=.04)
        face(k, [(B_, s * HF, FL), (B_, s * W2, FL), (B_, s * W2, ZD), (B_, s * HT, ZD)], (-1, 0, 0)); face(k, [(B_, s * HF, FL), (XE, s * HF, FL), (XE, s * HT, ZD), (B_, s * HT, ZD)], (0, -s, 0), "extra")
        P = Frame((B_, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.plate(P, [(s * 4.4, .05), (s * 5.1, .05), (s * 4.42, 6.62), (s * 3.76, 6.62)], .10, "extra", **m); k.plate(P, [(s * 5.3, .12), (s * 7.9, .12), (s * 7.9, 6.3), (s * 4.72, 6.3)], .07, "gun", **m)
    face(k, [(B_, -W2, ZD), (B_, W2, ZD), (B_, W2, H), (B_, -W2, H)], (-1, 0, 0)); face(k, [(B_, -HT, ZD), (B_, HT, ZD), (XE, HT, ZD), (XE, -HT, ZD)], (0, 0, -1), "extra")
    Q = Frame((A, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    for y0, y1 in ((-7.96, -2.7), (-2.7, 2.7), (2.7, 7.96)):
        for z0, z1 in ((.12, 2.4), (2.4, 6.4)): armour(k, Q, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], h=.05, mat="gun", gap=.04, bolts=.07, bolt_in=.42, low=False)
    vents(k, Q, -1.5, 1.5, 3.6, 5.4, n=7, h=.11, frame="extra", low=False)
    for x in (-6., -1.5, 3.): k.box((x - .3, -7.62, H - .42), (x + .3, 7.62, H + .02), "extra", cap1=False, hide=(1, 3), wh=.04)
    C = Frame((0, 0, H), (1, 0, 0), (0, 1, 0), (0, 0, -1))
    for x in (-7.5, -3.75, .75, 4.5):
        for s in (1, -1): k.rect(C, x - .32, x + .32, *sorted((s * 2.5, s * 5.5)), .07, "gun", cut=.1, **m); k.rect(C, x - .18, x + .18, *sorted((s * 2.65, s * 5.35)), .10, "lamp", cut=.05, low=False, wh=.01)


main("bunker-interior-hand", D, build)
