"""Civilian Factory 5, the gate and what stands over it (node fac5e01), the chimneys' mouths (nodes Chim1, Chim2)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-5/tor"; X0, X1, H0, H1, Z = 22.54, 19.45, 14.82, 10.76, 11.85; A0 = 4.62; CY = .15


def build(k):
    fx = lambda z: X0 + (X1 - X0) * z / Z; F, h0, h1, H = wall_frame((X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z), (1, 0, .3))
    # ---- the gate and what stands over it
    k.group("mitte", mirror=True); k.stripe = ((.001, 1, 1), .74); leib(k, [(fx(5.4), -4.4, 5.4), (fx(5.4), 4.4, 5.4), (X1, 4.4, Z), (X1, -4.4, Z)], (1, 0, .3)); [leib(k, [(fx(5.48), s * 3.22, 5.48), (fx(4.32), s * 4.42, 4.32), (fx(5.48), s * 4.42, 5.48)], (1, 0, .3)) for s in (1, -1)]; q = 4.57; armour(k, F, [(-q, 5.95), (q, 5.95), (q, 8.6), (-q, 8.6)], h=.19, bolts=.085, bolt_in=.36); armour(k, F, [(-q, 8.6), (q, 8.6), (q, H - .06), (-q, H - .06)], h=.19, bolts=.085, bolt_in=.36)
    k.plate(F, [(-1.6, 6.5), (1.6, 6.5), (2.7, 7.9), (2.7, H - .7), (2.2, H - .2), (-2.2, H - .2), (-2.7, H - .7), (-2.7, 7.9)], .38, "red", wh=.05); k.rect(F, -1.2, 1.2, 7.35, 8.05, .43, "gun", h0=.35, cut=.08, wh=.025, low=False); k.rect(F, -1., 1., 7.54, 7.86, .455, "lamp", h0=.38, wh=.012, low=False)
    tor(k, 22.62, half=3.50, w=1.0, back=20.2); edge_beam(k, (X1, -A0, Z + .04), (X1, A0, Z + .04), .26, "gun", cap0=False, cap1=False)
    k.group("mund1", mirror=True); mund(k, 4.79, 4.79, 34.55, inside=.82); k.group("mund2", mirror=True); mund(k, 2.62, 2.62, 28.11, inside=.42)


main("civilian-factory-5-gate-hand", D, build)
stellen(D, "mitte", "v", 0, (0, CY, 0)); stellen(D, "mund1", "g", 0, (-2.73, 7.585, 0)); [stellen(D, "mund2", str(i), 0, (x, -14.53, 0)) for i, x in enumerate((-4.57, 4.35, 13.355))]
