"""Civilian Lab 3, the stepped middle with the screen (node lac3e). The green field under the grating stays the original's part (scrn1), the game scrolls it while the lab works."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-lab-3/kern"


def build(k):
    # ---- the middle: dark block, red slab, the housing of the screen. x and y from (0, -.13)
    k.group("kern", mirror=True); box = lambda x, y, z0, z1, m, w=.10, i=1.3: k.loft([[V((a, b, z)) for a, b in ((-x + d, -y + d), (x - d, -y + d), (x - d, y - d), (-x + d, y - d))] for z, d in ((z0, 0), (z1 - w, 0), (z1, w), (z1, i))], m, cap0=False, cap1=False, wh=.03)
    box(6.2, 7.97, 7.6, 10.92, "gun"); box(5.42, 6.91, 10.9, 12.05, "red"); box(4.35, 5.57, 12.0, 13.25, "gun", .06); T = Frame((0, 0, 10.92), (1, 0, 0), (0, 1, 0), UP)
    for s in (1, -1):
        for e in (1, -1): bolt(k, T, e * 5.8, s * 7.4, .11, 0); bolt(k, T, e * 5.0, s * 6.3, .10, 1.13); bolt(k, T, e * 5.0, 0, .10, 1.13) if s > 0 else 0
        P = Frame((0, s * 5.57, 0), (1, 0, 0), UP, (0, s, 0)); [(vents(k, P, *sorted((e * 1.3, e * 2.9)), 12.42, 12.92, n=3, h=.09, low=False), k.rect(P, *sorted((e * 3.35, e * 3.75)), 12.45, 12.9, .08, "lamp", h0=0, wh=.02, low=False)) for e in (1, -1)]
        for x, o in ((4.35, 1), (-4.35, -1)): P = Frame((x, 0, 0), (0, 1, 0), UP, (o, 0, 0)); vents(k, P, *sorted((s * 1.7, s * 3.6)), 12.42, 12.92, n=3, h=.09, low=False); k.rect(P, *sorted((s * 4.1, s * 4.55)), 12.45, 12.9, .08, "lamp", h0=0, wh=.02, low=False)
        P = Frame((0, s * 7.97, 0), (1, 0, 0), UP, (0, s, 0)); armour(k, P, [(-6.0, 9.95), (6.0, 9.95), (6.0, 10.78), (-6.0, 10.78)], h=.10, mat="black", gap=.02)
    xs, ys = 4.35, 5.57; r = lambda d, z: [V((-xs + d, -ys + d * 1.27, z)), V((xs - d, -ys + d * 1.27, z)), V((xs - d, ys - d * 1.27, z)), V((-xs + d, ys - d * 1.27, z))]; k.loft([r(-.02, 13.2), r(-.02, 13.36), r(.86, 14.14), r(1.02, 14.17), r(1.08, 14.12), r(1.08, 13.60)], "red", cap0=False, cap1=False, wh=.04)
    S = Frame((0, 0, 13.62), (1, 0, 0), (0, 1, 0), UP); a1, b1 = xs - 1.06, ys - 1.35; n = 9; p = 2 * a1 / n; [k.rect(S, -a1 + p * i - .062, -a1 + p * i + .062, -b1, b1, .13, "black", h0=.045, wh=.018) for i in range(1, n)]
    for i, l in enumerate([(.35, 1.3, 2.2, 3.4), (.8, 1.55, 2.9), (.0, .95, 2.45, 3.6), (.55, 1.9, 3.1), (1.25, 1.75, 2.6), (.4, 1.05, 2.1, 3.5), (.0, 1.5, 2.3, 3.0), (.7, 1.95, 3.3), (.3, 1.4, 2.7)]):
        for y in l: [k.rect(S, -a1 + p * i + .05, -a1 + p * (i + 1) - .05, s * y - .062, s * y + .062, .12, "black", h0=.045, wh=.018, hide=range(4)) for s in (1, -1) if y or s > 0]


main("civilian-lab-3-core-hand", D, build); stellen(D, "kern", "k", 0, (0, -.13, 0))
