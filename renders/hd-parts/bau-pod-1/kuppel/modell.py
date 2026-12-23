"""Pod 1, one quarter of the dome (node podbod, four times): two courses of great bent plates, the lower one cut out round the corner's arch."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-pod-1"); from form import *


def build(k):
    k.group("viertel"); UP = (17.46, 19.0, 20.5, 22.0, 23.5, 25.1); MID = (7.26, 8.7, 10.0, 11.1, 12.0, 12.7, 13.3, 15.2, 17.34)
    for half in (0, 1):
        f = (lambda l, r: (l, r)) if half == 0 else (lambda l, r: (90 - r, 90 - l))
        tile(k, [(z, *f(g_(z), 45 - g_(z))) for z in UP], h=.16, bolts=[(f(a, a)[0], z) for a, z in ((2.4, 18.0), (42.6, 18.0), (4.2, 24.3), (40.8, 24.3), (22.5, 18.0))])
        edge = lambda z: 45 - max(arch(z, HALF), g_(z)); tile(k, [(z, *f(g_(z), edge(z))) for z in MID], h=.16, bolts=[(f(a, a)[0], z) for a, z in ((2.2, 7.9), (2.2, 16.8), (42.8, 16.8), (21.5, 7.9), (42.6, 13.9), (22.5, 16.8), (2.2, 12.3))])
        F = on(f(25, 25)[0], 15.1, .16); vents(k, F, -.85, .85, -.42, .42, n=3, h=.12, low=False)
    back(k, [(0, z) for z in (7.0, 10, 13, 16, 19, 22, 25.2)], .24); back(k, [(45, z) for z in (12.6, 15, 17.4, 20, 22.6, 25.2)], .24); back(k, [(a, 17.4) for a in range(0, 91, 9)], .24)


main("pod-1-dome-hand", "bau-pod-1/kuppel", build); quarters("bau-pod-1/kuppel", "viertel")
