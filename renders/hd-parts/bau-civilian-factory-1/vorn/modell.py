"""Civilian Factory 1, front (node fac1e): wall with the gate, clasps over their channels, the pistons' shaft and hoods on the roof, and the piston block (nodes Box01..03)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-1/vorn"; X0, X1, H0, H1, Z = 15.25, 12.95, 13.48, 11.015, 7.96; ROWS = (2.55, 3.30, 4.80); CY = .345      # wall: foot, head, half widths, height; its middle in the building


def build(k):
    k.group("front", mirror=True); k.stripe = ((.001, 1, 1), .74); F, h0, h1, H = wall_frame((X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z), (1, 0, .3)); a0 = 4.40; fx = lambda z: X0 + (X1 - X0) * z / Z
    for s in (1, -1):
        leib(k, [(fx(0), s * 4.1, 0), (X0, s * H0, 0), (X1, s * H1, Z), (X1, s * 4.1, Z)], (1, 0, .3)); halle(k, F, a0, h0, h1, H, s, [8.35], 1.85, ROWS, 2.65, sand_cuts=(6.75, 9.95), top_cuts=(6.0, ), low_cuts=(7.3,)); fuss(k, F, *sorted((s * a0, s * h0)))
        leib(k, [(fx(5.3), s * 3.2, 5.3), (fx(4.36), s * 4.2, 4.36), (fx(5.3), s * 4.2, 5.3)], (1, 0, .3)); G = Frame(F(0, 0, .22), F.u, F.v, F.n); vents(k, G, *sorted((s * 10.45, s * 12.25)), .90, 2.15, n=4, h=.17); doppelrohr(k, F, s * 8.35, .95, 2.02)
    leib(k, [(fx(5.2), -4.2, 5.2), (fx(5.2), 4.2, 5.2), (X1, 4.2, Z), (X1, -4.2, Z)], (1, 0, .3)); armour(k, F, [(-4.35, 5.72), (4.35, 5.72), (4.35, H - .06), (-4.35, H - .06)], h=.19, bolts=.085, bolt_in=.36)
    q = [(-1.0, 5.72), (1.0, 5.72), (1.7, 6.5), (1.7, H - .4), (1.35, H - .14), (-1.35, H - .14), (-1.7, H - .4), (-1.7, 6.5)]; k.plate(F, q, .38, "red", wh=.05); k.rect(F, -.8, .8, 6.95, 7.45, .43, "gun", h0=.35, cut=.08, wh=.025, low=False); k.rect(F, -.62, .62, 7.09, 7.31, .455, "lamp", h0=.38, wh=.012, low=False)
    tor(k, 15.42, half=3.55, back=12.95)
    # ---- on the roof: one long frame round the three shafts, in the building's own space
    k.group("schacht"); T = Frame((6.79, -5.78, Z), (1, 0, 0), (0, 1, 0), UP); a, b = 4.84, 1.57; k.rect(T, -a - .02, a + .02, -b - .02, b + .02, .16, "hole", h0=.02, wh=.004)
    for s in (1, -1): k.rect(T, -a - .3, a + .3, *sorted((s * b, s * (b + .3))), .34, "gun", h0=0, wh=.04); k.rect(T, *sorted((s * a, s * (a + .3))), -b, b, .34, "gun", h0=0, wh=.04); [bolt(k, T, x, s * (b + .15), .075, .34) for x in (-4.95, -1.65, 1.65, 4.95)]
    for x in (5.16 - 6.79, 8.44 - 6.79): k.rect(T, x - .09, x + .09, -b, b, .32, "gun", h0=0, wh=.03)
    # ---- a hood over a piston, x and y from the piston's middle
    k.group("haube"); L = lambda pts, w, m, **kw: k.loft([[V((x, y, z)) for y, z in pts] for x in (-w, w)], m, wh=.06, **kw); y0, y1, z0, z1 = -2.46, -1.86, 11.34, 12.01
    L([(y0, Z), (y1, Z), (y1, 10.35), (y0, 10.35)], .76, "extra", hide=(0, 2)); L([(y0 - .06, 9.55), (y1 + .06, 9.55), (y1 + .06, 9.85), (y0 - .06, 9.85)], .82, "gun"); L([(y0 - .10, Z), (y1 + .10, Z), (y1 + .10, 8.45), (y0 - .10, 8.45)], .86, "gun", hide=(0,))
    L([(y0, 10.43), (y1, 10.43), (y1, z0), (-1.05, z0), (-1.05, z1), (y0 + .45, z1), (y0, z1 - .45)], .76, "extra"); L([(-1.05, z0 - .04), (-.72, z0 - .04), (-.72, z1 + .06), (-1.05, z1 + .06)], .82, "gun"); L([(-.72, z0), (.42, z0), (.42, z1), (-.72, z1)], .76, "extra"); L([(.48, z0), (1.28, z0), (1.28, z1 - .16), (1.12, z1), (.48, z1)], .76, "red")
    E = Frame((0, 1.28, 11.62), (1, 0, 0), UP, (0, 1, 0)); k.rect(E, -.5, .5, -.13, .11, .03, "lamp", h0=-.02, wh=.012, low=False); S = Frame((0, y0, 9.0), (1, 0, 0), UP, (0, -1, 0)); [bolt(k, S, x, z, .07, 0) for x in (-.5, .5) for z in (-.15, 1.05, 1.75)]
    k.group("kolben", mirror=True); kolben(k, 1.5, -.06, 2.86)


main("civilian-factory-1-front-hand", D, build)
halb(D, "front", "v", 0, (0, CY, 0))
for i, x in enumerate((3.504, 6.818, 10.063)): stellen(D, "haube", str(i), 0, (x, -5.781, 0))
