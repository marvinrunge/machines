"""Civilian Factory 3, the roof (node fac3e) in pieces that factory 5 uses again: the field of the pistons (feld, round the middle piston, the hoods' feet at +y), the frame of their shafts, a square of plain roof (platte), a dark floor under it all."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-3/dach"; R = Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), UP)      # all at height 0, set at the roof's own height


def build(k):
    A = lambda x0, x1, y0, y1, **kw: armour(k, R, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **{"h": .15, "bolts": .09, **kw})
    k.group("boden"); k.fine = .12; k.loft([[V((x, y, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (-.1, 0)], "black", cap0=False, hide=(0, 1, 2, 3), wh=0); k.fine = 1.
    # ---- the pistons' field: u from -15.3 to 10.2, v from -4.0 to 6.9
    k.group("feld", mirror=True); k.fine = .85; U = Frame((0, 0, 0), (0, 1, 0), (-1, 0, 0), UP)      # u lies along y here, so that the halves are mirrored
    B = lambda x0, x1, y0, y1, **kw: armour(k, U, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **{"h": .15, "bolts": .09, **kw}); B(-2.76, 2.76, 3.0, 6.9); B(-8.55, 8.55, -4.0, -2.9, h=.09, mat="black", bolts=0)
    for s in (1, -1): [B(*sorted((s * a, s * b)), c, d) for a, b, c, d in ((2.76, 8.55, 3.0, 6.9), (8.55, 10.2, 3.0, 6.9), (8.55, 10.2, -4.0, 3.0))]
    k.group("rand"); B(-15.25, -10.2, 3.0, 6.9); B(-15.25, -12.6, -4.0, 3.0); B(-12.6, -10.2, -4.0, 3.0, h=.09, mat="black", bolts=0)
    vents(k, Frame((0, 0, .09), (0, 1, 0), (-1, 0, 0), UP), -12.15, -10.65, -1.6, 2.4, n=7, h=.17)
    pipe(k, [U(-14.0, 2.2, 0), U(-14.0, 2.2, .50), U(-14.0, -3.1, .50), U(-10.8, -3.1, .50), U(-10.8, -3.1, 0)], .24, "gun", n=7, bend=.6, seg=2, cap=(False, False), rings=((1, .3), (1, .7), (2, .5)))
    # ---- the frame of the shafts: three pistons 5.55 m apart
    k.fine = 1.; k.group("rahmen", mirror=True); a, b = 8.22, 2.60; k.fine = .1; k.rect(R, -a, a, -b, b, .16, "hole", h0=.02, wh=.004); k.fine = 1.
    for s in (1, -1): k.rect(R, -a - .42, a + .42, *sorted((s * b, s * (b + .42))), .36, "gun", h0=0, wh=.05); k.rect(R, *sorted((s * a, s * (a + .42))), -b, b, .36, "gun", h0=0, wh=.05); [bolt(k, R, x, s * (b + .21), .09, .36) for x in (-8.4, -5.55, -2.76, 0, 2.76, 5.55, 8.4)]
    for x in (-2.77, 2.77): k.rect(R, x - .16, x + .16, -b, b, .34, "gun", h0=0, wh=.04)
    # ---- a square of plain roof, 7.5 by 9.1: a calm plate, three round lids beside it
    k.group("platte", mirror=True); k.fine = .85; A(-3.7, .9, -4.5, 4.5, h=.17); A(.9, 3.7, -4.5, 4.5, h=.09, mat="black", bolts=0); k.rect(R, -3.0, .2, -3.4, 3.4, .24, "red", h0=.1, wh=.04)
    for y in (-2.9, 0, 2.9):
        P = lambda q, z: [V((2.3 + math.cos(math.pi * i / 8) * q, y + math.sin(math.pi * i / 8) * q, z)) for i in range(16)]; k.loft([P(1.08, 0), P(1.08, .15), P(1.0, .21), P(.80, .21), P(.76, .14)], "gun", cap0=False, wh=.02, low=False); k.loft([P(.70, .05), P(.70, .16), P(.62, .21)], "red", cap0=False, wh=.03, low=False)
        for t in range(6): bolt(k, R, 2.3 + math.cos(t * math.pi / 3) * .89, y + math.sin(t * math.pi / 3) * .89, .06, .18)
    # ---- the piston blocks (nodes Box01..03) and the hoods over them
    k.fine = 1.
    k.group("kolben", mirror=True); kolben_seite(k, 2.52, -.10, 4.80); k.group("kopf", mirror=True); kolben_kopf(k, 2.52, 4.80); k.group("haube", mirror=True); haube(k, 0)


main("civilian-factory-3-roof-hand", D, build)
Z = 9.44
for a in (0, 90, 180, -90): stellen(D, "kolben", str(a), a)
for i, x in enumerate((-2.10, 3.35, 8.92)): stellen(D, "haube", str(i), 90, (x, -8.91, Z))
stellen(D, "boden", "b", 0, (.78, 1.63, Z), scale=(12.9, 14.7, 1)); [stellen(D, g, "p", -90, (3.33, -8.91, Z)) for g in ("feld", "rand")]; stellen(D, "rahmen", "p", 0, (3.27, -8.91, Z)); [stellen(D, "platte", str(i), 0, (9.88, y, Z)) for i, y in enumerate((2.70, 11.75))]
