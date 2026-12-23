"""The launcher of the Ballista 4: two tubes side by side, ribbed red housing, four striped fins behind. Both halves alike, so left and right are one piece. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-ballista")
from bk import *


def build(k):
    k.stripe = ((1, 1, 1), .36); k.group("gun", mirror=True); a, b, c = rect4(-1.98, 1.39, 1.02, 2.42), rect4(.86, 1.99, .72, 2.71), rect4(.94, 1.90, .81, 2.62); m = 1.715
    housing(k, [(-2.10, 1.33, .63), (-1.98, 1.39, .70), (.86, 1.99, .995), (.94, 1.90, .905)], (.95, -.95), m, .55, 1.15); mid = V((-.4, 0, m)); k.mid = mid
    for s in (1, -1): mouth(k, .94, .95, s * .95, m, .905, .85, .61, 1.15)      # 1.15: LAUNCH_OFFSET of MULTI_LAUNCHER2, the plane of the original's muzzle
    wrap(k, at(a, b, .09), at(a, b, .82), (1, 2, 3), .06, "red", inset=.006, wh=.024); wrap(k, at(a, b, .09), at(a, b, .82), (0,), .045, "gun", inset=.03, wh=.018)
    wrap(k, at(a, b, .005), at(a, b, .065), range(4), .05, "steel", inset=0, wh=.014); wrap(k, at(a, b, .855), at(a, b, .985), range(4), .08, "stripe", inset=0, wh=.018)
    F = Face(a[3], a[2], b[2], b[3], mid)
    for s in (1, -1): f = F.F(.5 + s * .23, .44, .054); T.slats(k, f, -.52, .52, -.72, .72, 6, h=.085, mat="steel", frame="black", w=.055)
    f = F.F(.5, .44, .054); k.rect(f, -.10, .10, -.95, 1.0, .03, "yellow", h0=-.01, wh=.010)
    for i, j in ((1, 2), (0, 3)):
        G = Face(a[i], b[i], b[j], a[j], mid); f = G.F(.38, .5, .054); T.slats(k, B.Frame(f.o, f.v, f.u, f.n), -.45, .45, -.66, .60, 6, h=.085, mat="steel", frame="black", w=.055)
        f = G.F(.72, .70, .06); hoop(k, f, 0, 0, .115, .20, .034, "steel", n=16, wh=.010); disc(k, f, 0, 0, .075, .03, "yellow", n=12, low=False, wh=.008)
        f = G.F(.5, .5, .06); k.bolts(f, [(-1.20, -.56), (-1.20, .56), (.80, -.72), (.80, .74)], r=.032, h=.024)
    F = B.Frame((-2.10, 0, m), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); T.slats(k, F, -1.16, 1.16, -.46, .46, 6, h=.08, mat="gun", frame="steel", w=.08)
    for q in (((-2.06, -1.30, 2.33), (-2.06, 1.30, 2.33), (-2.89, .66, 2.80), (-2.89, -.66, 2.80)), ((-2.06, 1.30, 1.11), (-2.06, -1.30, 1.11), (-2.89, -.66, .64), (-2.89, .66, .64)), ((-2.06, 1.31, 2.33), (-2.06, 1.31, 1.11), (-2.99, 1.81, 1.41), (-2.99, 1.81, 2.03)), ((-2.06, -1.31, 1.11), (-2.06, -1.31, 2.33), (-2.99, -1.81, 2.03), (-2.99, -1.81, 1.41))): T.hazard(k, *q, th=.08)
    top = [V(p) for p in ((.74, .34, .98), (.50, .72, .98), (-.55, .72, .98), (-.85, .34, .98), (-.85, -.34, .98), (-.55, -.72, .98), (.50, -.72, .98), (.74, -.34, .98))]; k.loft([eight(.40, .20), eight(.40, .62), top], "gun", cap0=False, cap1=False, wh=.03)
    k.tube((0, 0, .50), (0, 0, .72), .54, "steel", n=16, cap0=False, wh=.02)


run("aggressor-4-ballista-launcher-hand", "mult2", build, ext=.07, dist=.16, ao=.32, edge=.032)
