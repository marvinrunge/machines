"""Civilian Lab 3, the two long arms' flanks and ends (node lac3e): front with the gate between two buttresses, back with ventilators and pipes. Built round the arms' own middle, y = -.13, facing +x."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-lab-3/arme"; XF, XT, Y, Z = 21.20, 18.38, 6.91, 7.50; GX, HALF, TOP, C, PI, ZL = 19.0, 2.95, 4.28, .42, 3.75, 5.15      # foot and head of the leaning face, half width, height; gate; inner side of the buttresses, underside of the lintel


def build(k):
    fx = lambda z: XF + (XT - XF) * z / Z; F, h0, h1, H = wall_frame((XF, -Y, 0), (XF, Y, 0), (XT, Y, Z), (XT, -Y, Z), (1, 0, .3)); f = H / Z
    k.group("front", mirror=True); k.stripe = ((.001, 1, 1), .74)
    for s in (1, -1):
        a = lambda y0, y1: sorted((s * y0, s * y1)); leib(k, [(XF, s * PI, 0), (XF, s * Y, 0), (XT, s * Y, Z), (XT, s * PI, Z)], (1, 0, .3))
        k.fine = .8; face(k, [(GX - .02, s * PI, 0), (XF, s * PI, 0), (fx(ZL), s * PI, ZL), (GX - .02, s * PI, ZL)], (0, -s, 0), "red"); face(k, [(GX, s * (HALF + .3), 0), (GX, s * PI, 0), (GX, s * PI, ZL), (GX, s * (HALF + .3), ZL)], (1, 0, 0), "gun")
        # jamb, the dark pocket the door slides into, jamb
        for u, v in ((GX, 18.52), (17.66, 16.9)): face(k, [(u, s * HALF, 0), (v, s * HALF, 0), (v, s * HALF, TOP - C), (u, s * HALF, TOP - C)], (0, -s, 0), "gun")
        k.fine = .5; face(k, [(GX, s * HALF, TOP - C), (16.9, s * HALF, TOP - C), (16.9, s * (HALF - C), TOP), (GX, s * (HALF - C), TOP)], (0, -s, -1), "gun"); k.fine = .1; face(k, [(17.66, s * HALF, 0), (17.66, s * 6.8, 0), (17.66, s * 6.8, TOP), (17.66, s * HALF, TOP)], (1, 0, 0), "hole"); face(k, [(17.66, s * 6.8, 0), (18.52, s * 6.8, 0), (18.52, s * 6.8, TOP), (17.66, s * 6.8, TOP)], (0, -s, 0), "hole"); k.fine = 1.
        # a buttress: plates, slats, three round lights as on lab 1
        x0, x1 = a(PI, Y); q = lambda b0, b1, y0=PI, y1=Y: [(s * y0, b0 * f), (s * y1, b0 * f), (s * y1, b1 * f), (s * y0, b1 * f)]
        armour(k, F, q(.7, 3.6), h=.20, bolts=.08); armour(k, F, q(3.6, ZL), h=.20, bolts=.08); armour(k, F, q(ZL, Z - .1, 4.3), h=.20, bolts=.08); vents(k, Frame(F(0, 0, .17), F.u, F.v, F.n), *a(4.45, 6.2), 1.25, 3.05, n=5, h=.17); k.rect(F, x0 - (.06 if s < 0 else 0) * 0, x1, .02, .7 * f, .30, "gun", wh=.05)
        for y in (4.75, 5.33, 5.91): P = Frame(F(s * y, 4.7, .20), F.u, F.v, F.n); ring = lambda r, h: [P(math.cos(math.pi * i / 8) * r, math.sin(math.pi * i / 8) * r, h) for i in range(16)]; k.loft([ring(.23, -.05), ring(.23, .05), ring(.17, .08)], "gun", cap0=False, wh=.012, low=False); k.loft([ring(.145, 0), ring(.145, .09), ring(.11, .115)], "steel", cap0=False, wh=.012, low=False)
        k.rect(F, *a(4.4, 6.25), 6.15, 6.95, .28, "red", h0=.1, cut=.12, wh=.04, low=False)
        Q = Frame((20.0, s * PI, 0), (1, 0, 0), (0, 0, 1), (0, -s, 0)); k.rect(Q, -.55, .40, .8, 3.9, .08, "gun", cut=.14, wh=.03, low=False); k.rect(Q, -.15, .0, 1.5, 3.2, .11, "lamp", h0=.05, wh=.015, low=False)
    k.fine = .5; face(k, [(GX, -HALF + C, TOP), (GX, HALF - C, TOP), (16.9, HALF - C, TOP), (16.9, -HALF + C, TOP)], (0, 0, -1), "gun"); k.fine = .1; face(k, [(16.9, -HALF, 0), (16.9, HALF, 0), (16.9, HALF, TOP), (16.9, -HALF, TOP)], (1, 0, 0), "hole"); k.fine = 1.
    face(k, [(GX, -PI, ZL), (GX, PI, ZL), (fx(ZL), PI, ZL), (fx(ZL), -PI, ZL)], (0, 0, -1), "gun"); face(k, [(GX, -HALF - .4, TOP), (GX, HALF + .4, TOP), (GX, HALF + .4, ZL), (GX, -HALF - .4, ZL)], (1, 0, 0), "gun")
    leib(k, [(fx(ZL), -PI, ZL), (fx(ZL), PI, ZL), (XT, PI, Z), (XT, -PI, Z)], (1, 0, .3)); G = Frame((GX, 0, 0), (0, 1, 0), UP, (1, 0, 0)); door_frame(k, G, HALF, TOP, w=.58, h=.36, depth=.3, corner=C)
    armour(k, F, [(-4.3, ZL * f), (4.3, ZL * f), (4.3, (Z - .1) * f), (-4.3, (Z - .1) * f)], h=.20, bolts=.08, bolt_in=.3); k.plate(F, [(-1.2, 5.75), (1.2, 5.75), (1.75, 6.25), (1.75, 7.3), (1.4, 7.62), (-1.4, 7.62), (-1.75, 7.3), (-1.75, 6.25)], .36, "red", h0=.1, wh=.05); k.rect(F, -.85, .85, 6.45, 6.95, .41, "gun", h0=.33, cut=.08, wh=.025, low=False); k.rect(F, -.66, .66, 6.59, 6.81, .43, "lamp", h0=.36, wh=.012, low=False)
    edge_beam(k, (XT, -Y - .1, Z + .02), (XT, Y + .1, Z + .02), .22, "gun")
    # ---- the back
    k.group("rueck", mirror=True); leib(k, [(XF, -Y, 0), (XF, Y, 0), (XT, Y, Z), (XT, -Y, Z)], (1, 0, .3)); q = [(-Y, 0), (Y, 0), (Y, H), (-Y, H)]; courses(k, F, q, [[-4.6, 0, 4.6], [-2.4, 2.4], [-4.4, 4.4]], [.7, 2.7, 5.9, H - .1], h=.20, bolts=.085); k.rect(F, -Y - .1, Y + .1, .02, .7, .30, "gun", wh=.05); edge_beam(k, (XT, -Y - .1, Z + .02), (XT, Y + .1, Z + .02), .22, "gun")
    for y in (-4.45, 0, 4.45): porthole(k, F, y, 4.3, 1.0, bars=5, h=.32, mat="gun", n=14, on=.20)
    for s in (1, -1): pipe(k, [F(s * 2.25, .05, .52), F(s * 2.25, 6.9, .52), F(s * 2.25, 6.9, -.1)], .27, "gun", n=8, bend=.55, seg=2, rings=((0, .14), (0, .5), (0, .84)), cap=(False, False))
    vents(k, Frame(F(0, 0, .17), F.u, F.v, F.n), -1.6, 1.6, 1.1, 2.3, n=4, h=.17)
    # ---- flanks of the long arms; what lies behind the pyramids is left out
    k.group("arm", mirror=True); top = lambda x: 9.86 - (x - 6.2) * 2.36 / 12.18
    for s in (1, -1):
        F = Frame((0, s * Y, 0), (1, 0, 0), UP, (0, s, 0)); q = [(6.0, 8.6), (16.6, .3), (16.9, 0), (21.2, 0), (18.38, 7.5), (6.0, top(6.0))]; leib(k, [(a, s * Y, b) for a, b in q], (0, s, 0))
        o = [(6.0, 8.6), (16.6, .3), (16.6, .7), (20.95, .7), (18.38, 7.5), (6.0, top(6.0))]; courses(k, F, [(6.0, 8.55), (16.6, .7), (20.94, .7), (18.40, 7.45), (6.0, top(6) - .06)], [[17.3], [13.6], [10.6]], [.7, 3.6, 6.0, 9.9], h=.18, bolts=.08); k.rect(F, 16.4, 21.1, .02, .7, .30, "gun", wh=.05)
        G = Frame((0, s * (Y + .15), 0), (1, 0, 0), UP, (0, s, 0)); vents(k, G, 14.6, 16.6, 4.05, 5.45, n=5, h=.17); edge_beam(k, (6.1, s * Y, top(6.1) + .02), (18.4, s * Y, top(18.4) + .02), .20, "gun", out=(0, 0, 1), cap0=False)


main("civilian-lab-3-front-hand", D, build)
[stellen(D, "arm", n, d, (0, -.13, 0)) for n, d in (("v", 0), ("h", 180))]; stellen(D, "front", "v", 0, (0, -.13, 0)); stellen(D, "rueck", "h", 180, (0, -.13, 0))
