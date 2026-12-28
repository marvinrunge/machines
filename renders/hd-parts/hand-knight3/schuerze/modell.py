"""The Knight 3's track skirt by hand, both faces alike: the original's flat pyramid, drawn in so that the belt stands out all round. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knight3")
from kit3 import *
OUT = [(-.38, 1.07), (1.67, -.80), (1.41, -1.12), (-1.39, -1.12), (-1.67, -.50)]; CX, CZ = -.33, -.13      # sides: 0 front slope, 1 nose, 2 below, 3 tail, 4 rear slope


def inset(d):
    """the outline (clockwise) drawn in by d on every side"""
    o = []
    for i, (x, z) in enumerate(OUT):
        a, b, c = V((*OUT[i - 1], 0)), V((x, z, 0)), V((*OUT[(i + 1) % 5], 0)); e, f = (b - a).normalized(), (c - b).normalized(); n, m = V((e.y, -e.x, 0)), V((f.y, -f.x, 0)); w = n + m; w /= w.dot(n); o.append(b + w * d)
    return o


def build(k):
    k.group("skirt", mirror=True)
    for s in (1, -1):
        R = lambda d, y: [V((p.x, s * y, p.y)) for p in inset(d)]; A0 = R(.115, .655); g = lambda p: .50 / math.hypot(p.x - CX, p.z - CZ); I = [V((CX + (p.x - CX) * g(p), s * .775, CZ + (p.z - CZ) * g(p))) for p in A0]
        k.loft([R(.085, .46), R(.085, .615), A0, I], "black", cap0=False, wh=.022); k.mid = V((CX, 0, CZ)); q = lambda i, u, v: A0[i % 5].lerp(A0[(i + 1) % 5], u).lerp(I[i % 5].lerp(I[(i + 1) % 5], u), v)
        f = lambda i, u0, u1, v0=.10, v1=.90: [q(i, u0, v0), q(i, u1, v0), q(i, u1, v1), q(i, u0, v1)]; kw = dict(out=(0, s, 0), inset=.012, wh=.016); bar = dict(out=(0, s, 0), inset=0, wh=.010)
        k.skin([f(4, .60, 1), f(0, 0, .27)], .045, "yellow", **kw); k.skin([f(0, .30, 1), f(1, 0, 1)], .050, "red", **kw); k.skin([f(3, 0, 1), f(4, 0, .30)], .050, "red", **kw)
        for i in range(3): u = .325 + i * .088; k.skin([f(4, u, u + .062)], .045, "yellow", **bar)
        # below: a dark trough with the original's teeth
        k.skin([f(2, .035, .965, .10, .84)], .035, "gun", **bar); k.skin([f(2, .075, .925, .20, .74)], .040, "hole", low=False, **bar)
        for i in range(10): u = .092 + i * .083; k.skin([f(2, u, u + .046, .23, .71)], .060, "lamp", h0=.02, low=False, **bar)
        # the hub
        F = B.Frame((CX, s * .775, CZ), (1, 0, 0), (0, 0, 1), (0, s, 0)); hoop(k, F, 0, 0, .35, .435, .055, "gun", n=20, wh=.012); disc(k, F, 0, 0, .345, .030, "yellow", n=20, wh=.010); hoop(k, F, 0, 0, .16, .225, .065, "gun", n=16, wh=.010); disc(k, F, 0, 0, .155, .045, "black", n=12, wh=.008, low=False); disc(k, F, 0, 0, .075, .085, "steel", n=8, wh=.012)
        k.bolts(F, [(.285 * math.cos(t * math.pi / 3 + .5), .285 * math.sin(t * math.pi / 3 + .5)) for t in range(6)], r=.022, h=.045)
        for i, u, v in ((0, .37, .24), (0, .90, .24), (0, .42, .78), (1, .5, .30), (3, .5, .30), (4, .22, .26), (4, .72, .28), (0, .10, .55)): k.bolts(B.Frame(q(i, u, v), (1, 0, 0), (0, 0, 1), (0, s, 0)), [(0, 0)], r=.024, h=.068)


main("knight-skirt-hand", FAMILY + "schuerze", build, edge=.028, ao=.28, ext=.05, dist=.11)
