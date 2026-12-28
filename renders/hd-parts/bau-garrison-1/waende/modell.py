"""Garrison 1, the middle of a side with its great framed panel (node ga1e), built round the axis of the body (1.19, -.26), set on three sides."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-garrison-1/waende"; Z = 10.54; X0, X1, Y0, Y1 = 15.58, 15.03, 14.30, 13.70; TOP = 9.75      # half lengths of the body at foot and roof, height of the panels


def build(k):
    # ---- the middle of a side, facing +x, its wall X = 14.30 at the foot
    k.group("mitte", mirror=True); F, h0, h1, H = wall_frame((Y0, -11, 0), (Y0, 11, 0), (Y1, 11, Z), (Y1, -11, Z), (1, 0, .1)); face(k, [(Y0, -11, 0), (Y0, 11, 0), (Y1, 11, Z), (Y1, -11, Z)], (1, 0, .1))
    h = .85; w = 1.0; a = 8.17; lage(k, F, lambda b: -a + w, lambda b: a - w, 0, 1.25, "extra", h=(h, .42), mitre=(0, 0), gap=.02); lage(k, F, lambda b: -a + w, lambda b: a - w, 8.55, TOP, "extra", h=(h, h), mitre=(0, 0), gap=.02)
    for b0, b1 in ((1.25, 6.30), (6.30, 8.55)): armour(k, F, [(-2.75, b0), (2.75, b0), (2.75, b1), (-2.75, b1)], h=.30, gap=.045)
    k.rect(F, -2.3, 2.3, 2.15, 7.75, .52, "extra", h0=.2, cut=.35, wh=.06); k.rect(F, -1.85, 1.85, 2.6, 7.3, .62, "red", h0=.4, cut=.25, wh=.05); [bolt(k, F, x, b, .085, .52) for x in (-2.07, 2.07) for b in (3.1, 4.95, 6.8)]
    for s in (1, -1):
        x0, x1 = sorted((s * (a - w), s * a)); k.rect(F, x0, x1, .01, TOP - .01, h, "extra", wh=.06); [bolt(k, F, s * (a - w / 2), .7 + i * 1.17, .10, h) for i in range(8)]
        for i in range(6): [bolt(k, F, s * (.6 + i * 1.2), b, .10, q) for b, q in ((9.15, h), (.34, h * .87))]
        for b0, b1 in ((1.25, 6.30), (6.30, 8.55)): x0, x1 = sorted((s * 2.75, s * (a - w))); armour(k, F, [(x0, b0), (x1, b0), (x1, b1), (x0, b1)], h=.30, gap=.045, bolts=.085, bolt_in=.42)
        G = Frame(F(0, 0, .30), F.u, F.v, F.n); x0, x1 = sorted((s * 3.95, s * 6.05)); vents(k, G, x0, x1, 2.3, 4.9, n=6, h=.18)
        # what stands in the gap towards the corner: dark plate, a pipe that runs up into the roof's rim
        for b0, b1 in ((.1, 5.2), (5.2, 10.3)): x0, x1 = sorted((s * (a + .02), s * 10.6)); armour(k, F, [(x0, b0), (x1, b0), (x1, b1), (x0, b1)], h=.10, mat="gun", gap=.04)
        pipe(k, [F(s * 8.75, .02, .45), F(s * 8.75, 9.4, .45), F(s * 8.75, 9.4, -.1)], .26, "gun", n=10, bend=.5, seg=2, cap=(False, False), rings=((0, .15), (0, .5), (0, .82)))


main("garrison-1-wall-hand", D, build); C = (1.19, -.26, 0)
stellen(D, "mitte", "r", 90, C); stellen(D, "mitte", "l", -90, C); stellen(D, "mitte", "h", 180, (C[0] - 1.28, C[1], 0))
