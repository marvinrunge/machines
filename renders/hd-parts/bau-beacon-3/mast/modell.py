"""Beacon 3, what stands still (node Hip): six-sided foot, neck, round mast (the original turns a flat picture there, a "spinner"), funnel under the dish."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *


def build(k):
    k.group("mast", mirror=True); z1 = 3.27; S = trunk(k, 6, 4.12, 0, 2.90, z1); edges(k, 6, 4.12, .02, 2.90, z1, .12, "gun")
    for i, (F, q, H) in enumerate(S):
        courses(k, F, q, [[], [(-.7,), (), (.6,), (-.5,), (), (.7,)][i]], [.02, .62, H - .02], h=.14, mat=["gun", "red"], gap=.045, bolts=.08, bolt_in=.28)
        if i in (0, 2, 4): lamp_strip(k, Frame(F(0, 0, .12), F.u, F.v, F.n), -.55, .55, .22, .40, h=.06, low=False, w=.09)
    k.loft([ring(6, 2.86, z1 - .08), ring(6, 3.06, z1 - .02), ring(6, 3.02, z1 + .12), ring(6, 2.2, z1 + .20)], "gun", cap0=False, cap1=False, wh=.05)
    S = trunk(k, 6, 2.22, z1, 1.55, 5.10, body="gun")
    for i, (F, q, H) in enumerate(S): armour(k, F, cut(q, 1, .30, H - .28), h=.12, mat="red" if i % 2 else "steel", gap=.10, bolts=.065, bolt_in=.22)
    for i in (0, 2, 4): a = math.radians(60 * i + 30); d = V((math.cos(a), math.sin(a), 0)); k.tube(d * 1.45 + V((0, 0, 4.35)), d * 2.10 + V((0, 0, 4.35)), .30, "steel", n=10, cap0=False, wh=.05)
    # the mast: red shells in three parts round, three dark collars, a pipe up its back
    r = 1.20; k.loft([ring(16, r, 4.9), ring(16, r, 18.4)], "black", cap0=False, cap1=False, wh=0); bands = ((7.7, 9.15), (10.35, 11.45), (14.5, 16.3)); z = [5.12, *[v for b in bands for v in b], 18.22]
    for i in range(0, 8, 2):
        a = (60, 0, 60, 0)[i // 2]
        for j in range(3): shell(k, r - .03, r + .11, a + j * 120 + 1.2, a + (j + 1) * 120 - 1.2, z[i] + .04, z[i + 1] - .04, "red", seg=5); [bolt(k, on(r + .11, a + j * 120 + s * 11 + (0 if s > 0 else 120), v), 0, 0, .07, 0) for s in (1, -1) for v in (z[i] + .32, z[i + 1] - .32)]
    for b0, b1 in bands:
        k.loft([ring(16, r, b0), ring(16, r + .25, b0), ring(16, r + .30, b0 + .06), ring(16, r + .30, b1 - .06), ring(16, r + .25, b1), ring(16, r, b1)], "extra", cap0=False, cap1=False, wh=.04)
        for a in range(0, 360, 45): [bolt(k, on(r + .30, a + 11, v), 0, 0, .07, 0) for v in (b0 + .28, b1 - .28)]
        for v in (b0, b1): k.loft([ring(24, r + .1, v - .07), ring(24, r + .36, v - .07), ring(24, r + .36, v + .07), ring(24, r + .1, v + .07)], "gun", cap0=False, cap1=False, low=False, wh=.03)
    for a in (0, 120, 240): F = on(r + .30, a, 15.4); lamp_strip(k, F, -.28, .28, -.09, .09, h=.05, low=False, w=.08)
    x = r + .52; pipe(k, [(-1.55, 0, 3.9), (-x - .15, 0, 4.9), (-x, 0, 6.0), (-x, 0, 17.6), (-1.5, 0, 18.9)], .15, "gun", n=8, bend=.7, seg=2, cap=(False, False), wh=0)
    for v in (6.6, 12.9, 17.2): bracket(k, (-x, 0, v), (1, 0, 0), (0, 0, 1), .16)
    # the funnel
    k.loft([ring(6, 1.50, 18.15), ring(6, 1.66, 18.29), ring(6, 2.24, 19.40), ring(6, 2.34, 19.46), ring(6, 2.34, 19.66), ring(6, 2.0, 19.72)], "gun", cap0=False, wh=.05)
    for F, q, H in trunk(k, 6, 1.70, 18.42, 2.18, 19.34, body=None): armour(k, F, q, h=.10, mat="steel", gap=.09, bolts=.055, bolt_in=.18)


def on(r, a, z): a = math.radians(a); return Frame((r * math.cos(a), r * math.sin(a), z), (-math.sin(a), math.cos(a), 0), (0, 0, 1), (math.cos(a), math.sin(a), 0))


def shell(k, r0, r1, a0, a1, z0, z1, mat, seg=5):
    """a plate bent round the mast"""
    p = [(r, a0 + (a1 - a0) * i / seg) for r in (r1, r0) for i in (range(seg + 1) if r == r1 else range(seg, -1, -1))]; n = seg + 1
    k.loft([[V((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)) for r, a in p] for z in (z0, z1)], mat, wh=.035, hide=range(n, 2 * n - 1), soft=lambda i, j: abs(i - j) == 2 * n, fold=0)


main("beacon-3-mast-hand", "bau-beacon-3/mast", build)
