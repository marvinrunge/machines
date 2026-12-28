"""Military Lab 3 (node ml1e), a quarter of the block across the bunker: dark metal top, red walls, warning stripes, a duct with slats down to the ground."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-lab3"); from masse import *


def build(k):
    k.stripe = ((1, .001, .001), .74); k.group("block"); k.mid = P(0, 6, 3); zr = lambda y: ZB * (YF - y) / (YF - YB) if y > YB else ZB      # the bunker's roof under it
    T = Frame((0, 0, BZ), (1, 0, 0), (0, 1, 0), (0, 0, 1)); face(k, [P(0, 0, BZ), P(BX, 0, BZ), P(BX, B0, BZ), P(0, B0, BZ)], (0, 0, 1)); r = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    armour(k, T, r(0, 2.75, .0, 3.1), h=.16, mat="black", bolts=.085); armour(k, T, r(2.75, BX - .12, .0, 5.0), h=.16, mat="gun", bolts=.085); armour(k, T, r(0, 2.75, 3.1, 7.3), h=.16, mat="gun", bolts=.085); armour(k, T, r(2.75, BX - .12, 5.0, B0 - .05), h=.16, mat="black", bolts=.085); armour(k, T, r(0, 2.75, 7.3, B0 - .05), h=.16, mat="black", bolts=.085)
    vents(k, T, .35, 2.35, 3.8, 6.6, n=7, h=.36); C = lambda z, d: [T(x, y, z) for x, y in ((3.15 + d, .9 + d), (4.55 - d, .9 + d), (4.55 - d, 2.9 - d), (3.15 + d, 2.9 - d))]; k.loft([C(.1, 0), C(.52, 0), C(.66, .14)], "red", cap0=False, wh=.045); U = Frame(T(3.85, 1.9, .66), (1, 0, 0), (0, 1, 0), (0, 0, 1)); lamp_strip(k, U, -.38, .38, -.62, .62, h=.07, low=False, frame="gun")
    # the slope: a great calm plate with a field of slats, stripes at its lower edge
    F, q, H = wall(P(0, B1, B2), P(BX, B1, B2), P(BX, B0, BZ), P(0, B0, BZ), (0, .6, .8)); d = 1 if F.u.x > 0 else -1; X = lambda x: d * (x - BX / 2); o = lambda x0, x1, b0, b1: [(X(x0), b0), (X(x1), b0), (X(x1), b1), (X(x0), b1)]
    face(k, [P(0, B1, B2), P(BX, B1, B2), P(BX, B0, BZ), P(0, B0, BZ)], (0, .6, .8)); armour(k, F, o(0, BX - .12, 1.25, H - .08), h=.17, mat="gun", bolts=.085); vents(k, F, *sorted((X(.02), X(3.3))), 2.3, 5.0, n=6, h=.38); k.rect(F, *sorted((X(0), X(BX - .10))), .14, 1.18, .17, "stripe", h0=-.03, wh=.03)
    edge_beam(k, P(0, B0, BZ + .06), P(BX, B0, BZ + .06), .17, "gun", out=(0, .4, 1), cap0=False, cap1=False); edge_beam(k, P(0, B1 + .02, B2 + .02), P(BX, B1 + .02, B2 + .02), .20, "gun", out=(0, 1, .5), cap0=False)
    # the end wall
    W0 = Frame(P(0, B1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); g = zr(B1); face(k, [W0(*p) for p in ((0, g - .3), (BX, g - .3), (BX, B2), (0, B2))], (0, 1, 0)); armour(k, W0, r(3.68, BX - .02, g - .1, B2 - .2), h=.16, bolts=.08); armour(k, W0, r(0, 1.75, g - .1, 1.95), h=.16, bolts=0); armour(k, W0, r(0, 1.75, 3.9, B2 - .2), h=.16, bolts=0); vents(k, W0, .02, 1.45, 2.15, 3.75, n=5, h=.30)
    # the long wall: three red plates that follow the roof, a beam along their upper edge
    S = Frame(P(BX, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); O = [(YB + .1, ZB - .05), (B1, g), (B1, B2), (B0, BZ), (YB + .1, BZ)]; face(k, [S(*p) for p in O], (1, 0, 0)); face(k, [S(*p) for p in ((0, ZB), (YB + .1, ZB), (YB + .1, BZ), (0, BZ))], (1, 0, 0))
    k.rect(S, .02, .74, ZB + .12, BZ - .12, .10, "red", h0=-.03); k.rect(S, 2.55, 4.18, ZB + .12, BZ - .12, .10, "red", h0=-.03); lamp_strip(k, S, 2.85, 3.85, 7.65, 7.95, h=.17, low=False)
    armour(k, S, [(YB + .05, ZB + .1), (9.0, zr(9.0) + .2), (9.0, BZ - .15), (YB + .05, BZ - .15)], h=.16, bolts=.08); armour(k, S, [(9.0, zr(9.0) + .2), (12.4, zr(12.4) + .2), (12.4, BZ - .78 * 1.7 - .15), (B0, BZ - .15), (9.0, BZ - .15)], h=.16, bolts=0); armour(k, S, [(12.4, zr(12.4) + .2), (B1 - .05, g + .1), (B1 - .05, B2 - .1), (12.4, BZ - .78 * 1.7 - .15)], h=.16, bolts=.08); [bolt(k, S, a, b, .08, .16) for a, b in ((9.4, 8.2), (10.6, 8.2), (12.0, 6.9), (12.0, 4.1), (9.4, 5.7))]
    vents(k, S, 9.75, 11.45, 5.45, 6.75, n=4, h=.34); edge_beam(k, P(BX + .02, 0, BZ + .04), P(BX + .02, B0, BZ + .04), .17, "gun", cap0=False, cap1=False); edge_beam(k, P(BX + .02, B0, BZ + .04), P(BX + .02, B1, B2 + .04), .17, "gun", out=(0, .6, .8), cap0=False, cap1=False)
    # the duct: a thick frame leaning on the end wall, slats in it
    x0, x1, yo = 1.80, 3.60, 18.05; F, q, H = wall(P(x0, yo, .06), P(x1, yo, .06), P(x1, B1 + .05, 4.42), P(x0, B1 + .05, 4.42), (0, .9, .4))
    for x in (x0 + .17, x1 - .17): k.loft([[P(x + e, y, z) for y, z in ((B1 - .1, 0.9), (yo - .45, 0.02), (yo + .12, .02), (yo + .12, .30), (B1 + .30, 4.62), (B1 - .1, 4.62))] for e in (-.17, .17)], "gun", wh=.05, hide=(0, 5))
    k.rect(F, -.76, .76, H - .45, H + .02, .20, "gun", h0=-.3, wh=.05); k.rect(F, -.76, .76, -.02, .35, .16, "gun", h0=-.3, wh=.05); face(k, [F(a, b, -.16) for a, b in ((-.75, 0), (.75, 0), (.75, H), (-.75, H))], (0, .9, .4), "hole")
    for i in range(8): b = .45 + (H - 1.0) * i / 8; k.loft([[F(a, b + y, h) for y, h in ((0, .02), (.12, .10), (.32, -.10), (.20, -.16))] for a in (-.76, .76)], "steel", cap0=False, cap1=False, wh=.02)


main("military-lab-3-block-hand", FO + "block", build)
viertel("block", "block")
