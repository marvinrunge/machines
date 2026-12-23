"""Smelter 1, the hall (node sm1e): the grey front with its gate, the sloped cheeks beside it, the roof with a calm red field. The doors are the civilian lab's leaf, whose size they have."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
XF, YM, HALF, TOP, C, Z = 18.74, .28, 3.36, 4.62, .42, 6.08


def build(k):
    k.group("halle"); k.g["proben"] = 15; k.stripe = ((1, 1, 1), .9); G = Frame((XF, YM, 0), (0, 1, 0), UP, (1, 0, 0)); A = -5.01 - YM, 5.16 - YM
    for s, y in ((-1, A[0]), (1, A[1])):
        y0, y1 = sorted((s * (HALF + .3), y)); k.fine = .3; face(k, [G(y0, 0), G(y1, 0), G(y1, Z), G(y0, Z)], G.n)
        k.fine = .15; Y_ = YM + s * HALF; face(k, [(17.0, Y_, 0), (17.0, Y_ + s * 3.5, 0), (17.0, Y_ + s * 3.5, TOP + .2), (17.0, Y_, TOP + .2)], (1, 0, 0), "hole"); k.fine = 1.      # the pocket of the leaf
        for x0, x1 in ((XF, 17.98), (17.2, 16.5)): k.fine = .7; face(k, [(x0, Y_, 0), (x1, Y_, 0), (x1, Y_, TOP - C), (x0, Y_, TOP - C)], (0, -s, 0), "gun")
        k.fine = .5; face(k, [(XF, Y_, TOP - C), (16.5, Y_, TOP - C), (16.5, Y_ - s * C, TOP), (XF, Y_ - s * C, TOP)], (0, -s, -1), "gun"); k.fine = 1.
        a0, a1 = sorted((s * (HALF + .62), y)); armour(k, G, [(a0, .72), (a1, .72), (a1, 3.4), (a0, 3.4)], h=.18, mat="extra", bolts=.07, bolt_in=.24); armour(k, G, [(a0, 3.4), (a1, 3.4), (a1, Z - .1), (a0, Z - .1)], h=.18, mat="extra", bolts=.07, bolt_in=.24); plinth(k, G(a0, 0), G(a1, 0), (1, 0, 0), h=.72, t=.26, ends=(False, False))
        lamp_strip(k, G, *sorted((s * (HALF + .95), s * (HALF + 1.25))), 4.2, 5.2, h=.24, w=.09)
    face(k, [G(-HALF - .3, TOP + .3), G(HALF + .3, TOP + .3), G(HALF + .3, Z), G(-HALF - .3, Z)], G.n); k.fine = .4; face(k, [(XF, YM - HALF + C, TOP), (XF, YM + HALF - C, TOP), (16.5, YM + HALF - C, TOP), (16.5, YM - HALF + C, TOP)], (0, 0, -1), "gun"); k.fine = .2; face(k, [(16.5, YM - HALF, 0), (16.5, YM + HALF, 0), (16.5, YM + HALF, TOP), (16.5, YM - HALF, TOP)], (1, 0, 0), "hole"); k.fine = 1.
    door_frame(k, G, HALF, TOP, w=.60, h=.42, depth=.3, corner=C); armour(k, G, [(-3.9, TOP + .62), (3.9, TOP + .62), (3.9, Z - .08), (-3.9, Z - .08)], h=.20, mat="extra", bolts=.07, bolt_in=.22)
    # ---- the sloped cheeks on both sides
    for s, a, b, c, d in ((-1, (21.33, -8.6, 0), (21.33, -5.01, 0), (18.77, -5.01, Z), (18.81, -7.05, Z)), (1, (21.33, 5.16, 0), (21.33, 7.18, 0), (18.79, 7.18, Z), (18.77, 5.16, Z))):
        k.fine = .3; face(k, [a, b, c, d], (1, 0, .4)); k.fine = 1.; F, q, H = wall(a, b, c, d, (1, 0, .4)); armour(k, F, cut(q, 1, .75, 3.5), h=.16, mat="extra", bolts=.08); armour(k, F, cut(q, 1, 3.5, H - .1), h=.16, mat="extra", bolts=.08); plinth(k, a, b, (1, 0, 0), h=.72, t=.12)
        i0 = b if s < 0 else a; y = i0[1]; k.fine = .3; face(k, [i0, (XF, y, 0), (XF, y, Z)], (0, -s, 0)); k.fine = 1.; I = Frame((XF, y, 0), (1, 0, 0), UP, (0, -s, 0)); armour(k, I, [(.05, .1), (2.4, .1), (.10, Z - .5)], h=.10, mat="extra")
        for p, q_, o in ((b, c, (1, 1, .3)), (a, d, (1, -1, .3))): edge_beam(k, V(p) + V((.05, 0, 0)), V(q_) + V((.05, 0, 0)), .17, "gun", out=o, cap0=False, cap1=False)
        if s < 0: vents(k, F, -.9, .9, 1.3, 2.9, n=5, h=.26)
    # ---- the roof: heavy beams, one calm field, two round intakes, a duct to the furnace
    k.fine = .3; face(k, [(8.4, -7.05, Z), (18.79, -7.05, Z), (18.79, 7.18, Z), (8.4, 7.18, Z)], UP); face(k, [(-.75, -7.05, Z), (8.4, -7.05, Z), (8.4, -5.5, Z), (-.75, -5.5, Z)], UP); k.fine = 1.; R = ebene(0, 0, Z)
    for x0, x1, y0, y1, m, b in ((10.4, 16.6, -3.2, 3.0, "red", 0), (10.4, 13.5, -6.9, -3.6, "extra", .08), (13.5, 16.6, -6.9, -3.6, "extra", .08), (10.4, 13.5, 3.4, 7.1, "extra", .08), (13.5, 16.6, 3.4, 7.1, "extra", .08), (17.0, 18.65, -6.9, 0, "extra", .08), (17.0, 18.65, 0, 7.1, "extra", .08), (9.0, 10.0, -5.6, 7.1, "gun", 0), (-.7, 8.8, -6.95, -5.95, "gun", .07)): armour(k, R, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h=.14, mat=m, bolts=b, bolt_in=.3)
    for a, b in (((10.2, -6.95, Z + .1), (10.2, 7.1, Z + .1)), ((16.8, -6.95, Z + .1), (16.8, 7.1, Z + .1)), ((10.2, -3.4, Z + .1), (16.8, -3.4, Z + .1)), ((10.2, 3.2, Z + .1), (16.8, 3.2, Z + .1))): edge_beam(k, a, b, .20, "gun", out=UP, h=.16)
    edge_beam(k, (18.77, -7.1, Z), (18.77, 7.15, Z), .20, "gun", out=(1, 0, 1)); edge_beam(k, (-.75, -7.05, Z), (18.8, -7.05, Z), .20, "gun", out=(0, -1, 1))
    porthole(k, R, 15.0, 5.25, 1.15, bars=6, h=.26, mat="gun", on=.14); porthole(k, R, 15.0, -5.25, 1.15, bars=6, h=.26, mat="gun", on=.14)
    for y in (1.125 - 5.1, 1.125 + 5.1): pipe(k, [(7.6, y, Z + 1.0), (11.9, y, Z + 1.0), (11.9, y, Z + .05)], .40, "gun", n=10, bend=.55, rings=((0, .75), (1, .5)), cap=(False, False))

    # the end behind, beside the furnace
    q = [(-3.26, -8.6, 0), (-3.26, -6.9, 0), (-.75, -5.2, Z), (-.75, -7.05, Z)]; k.fine = .3; face(k, q, (-1, 0, .4)); k.fine = 1.; F, p, H = wall(*q, (-1, 0, .4)); armour(k, F, cut(p, 1, .75, 3.4), h=.15, mat="extra"); armour(k, F, cut(p, 1, 3.4, H - .1), h=.15, mat="extra"); plinth(k, q[0], q[1], (-1, 0, 0), h=.72, t=.2)


haupt("smelter-1-hall-hand", "bau-smelter-1/halle", build, boden=("halle",))
