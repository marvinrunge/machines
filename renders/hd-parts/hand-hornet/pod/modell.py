"""The gun pod both Hornets carry left and right: a square armoured box with warning stripes and a hollow square mouth; its origin is the weapon's node, .577 below its middle; +y the outside. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-hornet")
from hornet import *


def build(k):
    k.group("pod"); C = .577; k.mid = V((0, 0, C)); q = lambda x, a, c=.24: octa(x, C, a, a, c=c)
    R = [q(-.98, .34), q(-.80, .50), q(.18, .50), q(.30, .45), q(.62, .45), q(.70, .43)]; k.loft(R, "black", cap1=False, wh=.018, fold=0)
    for i, f0, f1, h, mat, w in ((1, .03, .80, .045, "red", .016), (1, .84, .97, .040, "gun", .012), (3, .08, .92, .045, "stripe", .010), (0, .15, .92, .040, "gun", .012)): wrap(k, at(R[i], R[i + 1], f0), at(R[i], R[i + 1], f1), range(8), h, mat, inset=0, low=False, wh=w)
    k.loft([q(.62, .46), q(.68, .50), q(1.06, .50), q(1.12, .46), q(1.12, .37), q(1.08, .34), q(.76, .32)], "steel", cap0=False, cap1=False, wh=.014, fold=0); k.loft([q(.72, .33), q(.78, .33)], "hole", cap0=False, hide=range(8), wh=.002)
    F = B.Frame((.78, 0, C), Y, Z, X); hoop(k, F, 0, 0, .17, .25, .045, "steel", n=16, low=False, wh=.010); k.bolts(F, [(a, b) for a in (-.24, .24) for b in (-.24, .24)], r=.024, h=.04)
    for i in (2, 6): F, *_ = face(R[1], R[2], i); louvre(k, B.Frame(F.o + X * -.12, Y, X, F.n), -.24, .24, -.20, .18, 4, .045, h=.043, w=.04)
    for i in (0, 2): F, *_ = face(q(.72, .50), q(1.04, .50), i); k.rect(F, -.22, .22, -.05, .05, .030, "hole", h0=0, low=False, wh=.004)
    p = V((-.32, .49, C)); k.tube(p, p + Y * .15, .24, "yellow", n=8, r2=.22, cap0=False, wh=.014); F = B.Frame(p + Y * .15, X, Z, Y); disc(k, F, 0, 0, .14, .03, "steel", n=12, low=False, wh=.010); k.rect(F, -.11, .11, -.02, .02, .036, "hole", h0=.02, low=False, wh=.002)
    F = B.Frame((-.98, 0, C), Y, Z, -X); hoop(k, F, 0, 0, .13, .21, .05, "steel", n=16, low=False, wh=.010); disc(k, F, 0, 0, .12, .012, "hole", n=12, low=False, wh=.002)
    F, *_ = face(R[1], R[2], 0); k.bolts(F, [(a, b) for a in (-.24, .24) for b in (-.32, .20)], r=.026, h=.062)


go("boss-3-pod-hand", "pod", build, edge=.022, ao=.25)
