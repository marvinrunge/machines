"""Civilian Factory 3, front wall with the gate (node fac3e; built round the gate's middle, y = .63; its far ends stand in the corner chimney)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-3/vorn"; X0, X1, H0, H1, Z = 16.31, 13.70, 16.66, 13.72, 9.44; CY = .63


def build(k):
    k.group("front", mirror=True); k.stripe = ((.001, 1, 1), .74); F, h0, h1, H = wall_frame((X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z), (1, 0, .3)); a0 = 4.62; fx = lambda z: X0 + (X1 - X0) * z / Z
    for s in (1, -1):
        leib(k, [(fx(0), s * 4.35, 0), (X0, s * H0, 0), (X1, s * H1, Z), (X1, s * 4.35, Z)], (1, 0, .3)); halle(k, F, a0, h0, h1, H, s, [7.45, 12.6], 1.75, (3.0, 3.9, 5.65), 2.15, sand_cuts=(7.4, 11.0), top_cuts=(10.0,), low_cuts=(10.1,)); fuss(k, F, *sorted((s * a0, s * h0)))
        leib(k, [(fx(5.48), s * 3.22, 5.48), (fx(4.32), s * 4.42, 4.32), (fx(5.48), s * 4.42, 5.48)], (1, 0, .3)); G = Frame(F(0, 0, .22), F.u, F.v, F.n); vents(k, G, *sorted((s * 11.6, s * 13.9)), .95, 2.55, n=5, h=.17); doppelrohr(k, F, s * 9.2, 1.0, 2.4)
    leib(k, [(fx(5.4), -4.4, 5.4), (fx(5.4), 4.4, 5.4), (X1, 4.4, Z), (X1, -4.4, Z)], (1, 0, .3)); armour(k, F, [(-4.57, 5.95), (4.57, 5.95), (4.57, H - .06), (-4.57, H - .06)], h=.19, bolts=.085, bolt_in=.36)
    q = [(-1.3, 5.95), (1.3, 5.95), (2.2, 7.1), (2.2, H - .5), (1.8, H - .14), (-1.8, H - .14), (-2.2, H - .5), (-2.2, 7.1)]; k.plate(F, q, .38, "red", wh=.05); k.rect(F, -1., 1., 7.75, 8.35, .43, "gun", h0=.35, cut=.08, wh=.025, low=False); k.rect(F, -.8, .8, 7.92, 8.18, .455, "lamp", h0=.38, wh=.012, low=False)
    tor(k, 16.45, half=3.50, w=1.0, back=13.9)
    edge_beam(k, (X1, -H1, Z + .04), (X1, H1, Z + .04), .24, "gun")


main("civilian-factory-3-front-hand", D, build)
halb(D, "front", "v", 0, (0, CY, 0))
