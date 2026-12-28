"""Smelter 1, the long red block with its grey aprons (one half, mirrored) and the hall's other long wall with three buttresses (likewise)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
X0, L = 9.03, 12.27


def build(k):
    k.stripe = ((1, 1, 1), 1.0); k.group("block", mirror=True)      # x = the node's y, y along the building
    P = [(7.18, 0), (11.05, 0), (11.05, 6.08), (10.47, 7.43), (7.78, 7.43), (7.18, 6.08)]
    k.fine = .3; k.loft([[P3(x, y, z) for x, z in P] for y in (-L, L)], "black", hide=(0,), wh=.03); k.fine = 1.
    F = Frame((11.05, 0, 0), (0, 1, 0), UP, (1, 0, 0)); S = Frame((11.05, 0, 6.08), (0, 1, 0), V((-.58, 0, 1.35)).normalized(), (1.35, 0, .58)); T = ebene(0, 0, 7.43); I = Frame((7.18, 0, 6.08), (0, 1, 0), V((.6, 0, 1.35)).normalized(), (-1.35, 0, .6))
    for s in (1, -1):
        r = lambda a, b: sorted((s * a, s * b))
        for a, b in ((0, 6.2), (6.2, L)): u, v = r(a, b); armour(k, F, [(u, 3.0), (v, 3.0), (v, 6.02), (u, 6.02)], h=.13, bolts=.08, bolt_in=.3); armour(k, S, [(u, .04), (v, .04), (v, 1.42), (u, 1.42)], h=.12); armour(k, T, [(7.8, u), (10.45, u), (10.45, v), (7.8, v)], h=.10, bolts=.08, bolt_in=.32); armour(k, I, [(u, .04), (v, .04), (v, 1.42), (u, 1.42)], h=.10)
        for i in range(3):      # the aprons: tall grey plates, each with a slanted head
            a, b = .05 + i * 4.08, .05 + (i + 1) * 4.08; q = [(a, .55), (b, .55), (b, 3.55), (b - 1.5, 4.55), (a, 4.55)]; armour(k, F, [(s * x, y) for x, y in q], h=.30, mat="extra", gap=.11, bolts=.09, bolt_in=.42); k.rect(F, *r(a + .75, a + 1.05), 1.1, 3.6, .36, "gun", h0=.2, cut=.1, wh=.03, low=False)
        lamp_strip(k, F, *r(2.6, 3.9), 5.2, 5.5, h=.21); vents(k, F, *r(7.4, 10.6), 4.95, 5.75, n=3, h=.22, on=.12)
        E_ = Frame((0, s * L, 0), (1, 0, 0), UP, (0, s, 0)); Q = [(7.2, .6), (11.0, .6), (11.0, 6.05), (10.44, 7.38), (7.8, 7.38), (7.2, 6.05)]; armour(k, E_, cut(Q, 1, .6, 3.3), h=.14, mat="extra", bolts=.08); armour(k, E_, cut(Q, 1, 3.3, 7.38), h=.14, bolts=.08); plinth(k, (7.18, s * L, 0), (11.05, s * L, 0), (0, s, 0), h=.6, t=.2); vents(k, E_, 8.2, 10.1, 4.2, 5.7, n=5, h=.25)
    plinth(k, (11.05, -L, 0), (11.05, L, 0), (1, 0, 0), h=.6, t=.34)
    # ---- the other long wall, x = minus the node's y
    k.group("wand", mirror=True); n = V((6.08, 0, 1.55)).normalized(); W_ = Frame((8.6, 0, 0), (0, 1, 0), V((-1.55, 0, 6.08)).normalized(), n); H = 6.27; Q = [(-12.295, 0), (12.295, 0), (9.78, H), (-9.78, H)]; k.fine = .3; face(k, [W_(*p) for p in Q], n); k.fine = 1.
    fr = lambda b: 12.295 - 2.515 * b / H
    for s in (1, -1):
        q = [(8.7, .75), (fr(.75), .75), (fr(H - .1), H - .1), (8.7, H - .1)]; q2 = [(2.05, .75), (4.65, .75), (4.65, H - .1), (2.05, H - .1)]
        for q_ in (q, q2): Q_ = [(s * x, y) for x, y in q_]; armour(k, W_, cut(Q_, 1, .75, 3.4), h=.15, mat="extra", bolts=.08); armour(k, W_, cut(Q_, 1, 3.4, H - .1), h=.15, mat="extra", bolts=.08)
        vents(k, W_, *sorted((s * 2.6, s * 4.1)), 3.9, 5.4, n=5, h=.25); edge_beam(k, W_(s * 12.295, 0), W_(s * 9.78, H), .17, "gun", out=(1, s, .3), cap0=False, cap1=False)
        plinth(k, (8.6, s * 2.0, 0), (8.6, s * 4.7, 0), (1, 0, 0), h=.72, t=.2, ends=(False, False)); plinth(k, (8.6, s * 8.66, 0), (8.6, s * 12.3, 0), (1, 0, 0), h=.72, t=.2, ends=(False, True))
    for c in (0, 6.68, -6.68):      # the buttresses
        w = 1.9; B_ = [(8.2, 0), (11.7, 0), (11.7, 1.26), (7.05, 5.98), (6.6, 5.98)]; k.fine = .8; k.loft([[P3(x, c + y, z) for x, z in B_] for y in (-w, w)], "red", hide=(0, 3, 4), wh=.06); k.fine = 1.
        A = Frame((11.7, c, 0), (0, 1, 0), UP, (1, 0, 0)); k.rect(A, -w + .05, w - .05, .12, 1.10, .12, "stripe", h0=-.03, wh=.03); m = V((4.72, 0, 4.65)).normalized(); D = Frame((11.7, c, 1.26), (0, 1, 0), V((-4.65, 0, 4.72)).normalized(), m); h = 6.63
        for a in (-w + .22, w - .22): k.rect(D, a - .26, a + .26, .02, h - .1, .20, "gun", h0=-.05, wh=.05)
        armour(k, D, [(-w + .5, .05), (w - .5, .05), (w - .5, 3.3), (-w + .5, 3.3)], h=.12, bolts=.08); armour(k, D, [(-w + .5, 3.3), (w - .5, 3.3), (w - .5, h - .1), (-w + .5, h - .1)], h=.12, bolts=.08); vents(k, D, -.75, .75, 1.0, 2.5, n=5, h=.22, low=False, on=.11)


haupt("smelter-1-block-hand", "bau-smelter-1/block", build, boden=("block", "wand"), dreh={"block": ([[0, -1, 0], [1, 0, 0], [0, 0, 1]], (X0, 0, 0)), "wand": ([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], (X0, 0, 0))})
