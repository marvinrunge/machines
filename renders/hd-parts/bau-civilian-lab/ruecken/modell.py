"""Civilian Lab 1, sides and back of the rear block (node lac1e, a texture of its own): armour plates, side intakes with their lamps, three ventilators and two thick pipes behind."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
PR = [(.34, 0), (-.37, 3.59), (-2.40, 6.63), (-5.44, 8.66), (-9.03, 9.38)]; X, Y = -9.03, 7.8      # the block's side outline (x, z) from the front foot to the back


def clear(x, z):
    """no bolts under the ribs of the piece hinten"""
    return all(((x0 - x) * (z1 - z0) + (z - z0) * (x1 - x0)) / math.hypot(x1 - x0, z1 - z0) > 1.0 for (x0, z0), (x1, z1) in zip(PR, PR[1:]))


def build(k):
    k.group("ruecken", mirror=True)
    for s in (1, -1): face(k, [(X, s * Y, 0), *[(x, s * Y, z) for x, z in PR]], (0, s, 0))
    face(k, [(X, -Y, 0), (X, Y, 0), (X, Y, 9.38), (X, -Y, 9.38)], (-1, 0, 0))
    # ---- the sides
    for s in (1, -1):
        F = Frame((0, s * Y, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); o = [(X, 0), (.20, 0), (-.72, 3.45), (-2.72, 6.30), (-5.62, 8.22), (X, 8.90)]; courses(k, F, o, [[-3.2], [-5.35], []], [.72, 3.30, 5.55, 9.0], h=.20, bolts=.08, keep=clear)
        F2 = Frame((0, s * (Y + .15), 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(F2, -8.45, -5.75, 5.75, 7.95, .10, "gun", h0=-.02, cut=.25, wh=.04); vents(k, F2, -8.10, -6.10, 6.35, 7.60, n=6, h=.30, upright=True)
        for x in (-7.6, -7.1, -6.6): ring = lambda r, h: [F2(x + math.cos(math.pi * i / 6) * r, 6.0 + math.sin(math.pi * i / 6) * r, h) for i in range(12)]; k.loft([ring(.13, .05), ring(.13, .15), ring(.09, .17)], "lamp", cap0=False, wh=.01, low=False)
        plinth(k, (X, s * Y, 0), (.34, s * Y, 0), (0, s, 0), h=.74, t=.30, blocks=3)
        for x in (-4.55, -4.10): pipe(k, [(x, s * (Y + .42), .5), (x, s * (Y + .42), 4.35 + (x + 4.55) * .9), (x, s * (Y - .1), 4.35 + (x + 4.55) * .9)], .16, "gun", n=8, bend=.35, rings=((0, .25), (0, .75)), cap=(False, False))
    # ---- the back: plates, three ventilators, two thick pipes between them, the upper course calm
    F = Frame((X, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); courses(k, F, [(-Y, 0), (Y, 0), (Y, 9.25), (-Y, 9.25)], [[-4.9, 0, 4.9], [-2.05, 2.05], [-4.4, 4.4]], [.72, 3.05, 6.35, 9.25], h=.20, bolts=.085); plinth(k, (X, -Y, 0), (X, Y, 0), (-1, 0, 0), h=.74, t=.30, blocks=4)
    for y in (-4.55, 0, 4.55): porthole(k, F, y, 4.70, 1.0, bars=5, h=.32, mat="gun", n=20, on=.20)
    for s in (1, -1): pipe(k, [(X - .52, s * 2.28, 0), (X - .52, s * 2.28, 7.45), (X + .1, s * 2.28, 7.45)], .27, "gun", n=10, bend=.55, rings=((0, .14), (0, .5), (0, .84)), cap=(False, False)); bracket(k, (X - .52, s * 2.28, 2.6), (1, 0, 0), (0, 0, 1), r=.27); bracket(k, (X - .52, s * 2.28, 5.2), (1, 0, 0), (0, 0, 1), r=.27)


main("civilian-lab-1-back-hand", "bau-civilian-lab/ruecken", build)
