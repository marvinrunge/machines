"""Military Lab 1 (node lam1e), the copper hoses in the opening of a side (both sides, mirrored); a sheet of their own, half the size, because copper is this piece's own tone."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *


def build(k):
    k.group("schlauch"); F = Frame((0, 7.02, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); q = dict(mat="extra", sides=10, step=.30)
    hose(k, [F(.55, 8.75, -.1), F(.60, 8.25, .46), F(.45, 7.4, .60), F(-.15, 6.3, .62), F(-.70, 5.4, .60), F(-.75, 4.75, .42), F(-.72, 4.35, .0)], r=.42, clamps=(.10, .82), **q)
    hose(k, [F(-2.75, 6.15, -.05), F(-2.35, 6.10, .50), F(-1.55, 6.05, .92), F(-.5, 6.25, 1.28), F(.6, 6.42, 1.18), F(1.45, 6.15, .75), F(1.72, 5.45, .60), F(1.35, 4.85, .50), F(.75, 4.55, .10)], r=.36, clamps=(.10, .90), **q)
    for a0, a1, b in ((1.95, 3.15, 4.95), (-3.2, -1.7, 5.0)): pipe(k, [F(a0, 4.62, .30), F((a0 + a1) / 2, b, .34), F(a1, 4.62, .30)], .15, "gun", n=8, bend=.5, seg=2, cap=(False, False))


main("military-lab-1-hose-hand", "bau-military-lab1/schlauch", build)
