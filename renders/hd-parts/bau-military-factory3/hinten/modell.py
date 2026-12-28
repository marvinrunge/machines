"""Military Factory 3 (node fam3e): the straight back wall with its open gable and the pipes into the chimney."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory3"); from masse import *


def back(k):
    X, Z1 = 0., 6.75; P = lambda y, z: V((X, y, z)); n = (-1, 0, 0); F = Frame((X, 0, 0), (0, 1, 0), (0, 0, 1), n); e = lambda z: 18.72 - (18.72 - 16.41) * z / Z1; g = lambda y: 11.13 - 4.38 * y / 14.45
    for s in (1, -1): face(k, [P(0, 0), P(s * 18.72, 0), P(s * 16.41, Z1), P(0, Z1)], n); face(k, [P(0, Z1), P(s * 14.45, Z1), P(0, 11.13)], n)
    for s in (1, -1):
        o = lambda q: [(s * a, b) for a, b in q]
        for z0, z1, xs in ((.70, 3.35, (3.6, 8.3, 13.2)), (3.35, Z1 - .05, (3.6, 6.9, 11.4))):
            for a, b in zip(xs, (*xs[1:], None)): armour(k, F, o([(a, z0), (b or e(z0), z0), (b or e(z1), z1), (a, z1)]), h=.17, bolts=.08)
        plinth(k, (X, s * 4.6, 0), (X, s * 18.72, 0), n, h=.72, t=.26); y0, y1 = sorted((s * 8.9, s * 11.2)); vents(k, F, y0, y1, 1.15, 2.75, n=5, h=.30); y0, y1 = sorted((s * 14.0, s * 15.4)); lamp_strip(k, F, y0, y1, 5.55, 5.90, h=.27)
        # the open gable: dark, with upright ribs, a thick red rim above it
        armour(k, F, o([(3.0, Z1 + .12), (13.2, Z1 + .12), (3.0, g(3.0) - .35)]), h=.05, mat="black", gap=.02, wh=.02)
        edge_beam(k, P(s * 2.6, g(2.6) - .10) + V((-.10, 0, 0)), P(s * 14.45, g(14.45) + .02) + V((-.10, 0, 0)), .24, "red", out=(0, s * .3, 1)); edge_beam(k, P(s * 3.0, Z1 + .02) + V((-.12, 0, 0)), P(s * 16.41, Z1 + .02) + V((-.12, 0, 0)), .20, "gun")
        for y in (10.9, 9.6, 8.3): y0, y1 = sorted((s * y, s * (y + .35))); k.rect(F, y0, y1, Z1 + .15, g(y + .35) - .22, .15, "gun", h0=-.02, wh=.03, low=False)
        # two pipes out of the gable, down and into the chimney's side
        for d in (0., .95): pipe(k, [V((.2, s * (6.0 + d), 8.05 - d * .25)), V((-.95, s * (6.0 + d), 8.05 - d * .25)), V((-.95, s * (6.0 + d), 5.5 - d)), V((-1.6, s * 4.2, 4.5 - d))], .30, "gun", n=10, bend=.75, seg=3, rings=((1, .5), (2, .45)), cap=(False, False))


def build(k): k.stripe = ((.001, 1, 1), .62); k.group("hinten", mirror=True); back(k)


main("military-factory-3-back-hand", FO + "hinten", build)
turned(FO + "hinten", "hinten", "hinten0", 0, MITTE)
