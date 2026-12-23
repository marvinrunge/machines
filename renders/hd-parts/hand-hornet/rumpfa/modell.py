"""The other Hornet after the drawing hornet-a: a long straight boom with an open steel cage at its end, a broad head with the bee's mark, two gilded lances, a chin with the sting. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-hornet")
from hornet import *
AB, TL, GUN = V((-2.30, 0, .26)), V((-3.70, 0, .43)), V((1.10, 0, -2.10)); zc = lambda x: .10 - (x + 1.0) * .122


def boom(k, st, o, looks):
    """rings of the boom at (x, half width, half height), seen from the node o; looks: per piece (from, to, sides, paint)"""
    R = [octa(x - o.x, zc(x) - o.z, a, b) for x, a, b in st]; k.loft(R, "black", cap0=False, wh=.02, fold=0)
    for i, f0, f1, sides, mat in looks: wrap(k, at(R[i], R[i + 1], f0), at(R[i], R[i + 1], f1), sides, .048, mat, inset=.010, wh=.016)
    return R


def body(k):
    k.group("body", mirror=True)
    shell(k, [((-1.75, .86), (-1.50, 1.42, -.32)), ((-1.05, 1.14), (-.75, 1.90, -.12)), ((-.10, 1.36), (.30, 2.10, .04)), ((1.32, .92), (1.72, 1.66, -.12))], [(-1.3, 0, -.6), (-.8, 0, -.6), (0, 0, -.3), (.80, 0, -.1)])
    for s in (1, -1): window(k, s, 1.60, [(.80, -.44), (1.40, -.44), (1.40, -.02), (.80, .36)], glow=False)
    sockets(k)
    R = boom(k, ((-.9, 1.02, .80), (-1.75, 1.02, .82), (-2.22, .98, .78), (-2.36, .86, .68)), V((0, 0, 0)), ((0, .45, .96, (7, 0, 1), "red"), (0, .45, .96, (3, 4, 5), "red"), (0, .30, .96, (6,), "gun"), (1, .06, .95, (7, 0, 1), "red"), (1, .06, .95, (3, 4, 5), "red"), (1, .06, .95, (6,), "gun"), (1, .06, .95, (2,), "gun")))
    F, w0, w1, h = face(R[1], R[2], 2); louvre(k, F, -.42, .42, -h + .09, h - .09, 4, .046, h=.045)
    # the chest runs down into the chin, whose face holds the sting
    Q = [rings_box(*q) for q in ((.10, 1.05, -1.3, 1.55), (-.62, 1.0, -1.25, 1.30), (-1.30, .92, -1.10, .92))]; k.loft(Q, "black", cap0=False, cap1=False, wh=.018, fold=0)
    for i, f0, f1, mat in ((0, .30, .94, "gun"), (1, .08, .46, "yellow"), (1, .56, .96, "gun")): wrap(k, at(Q[i], Q[i + 1], f0), at(Q[i], Q[i + 1], f1), range(8), .045, mat, inset=0, low=False, wh=.014)
    K = [octa(x, z, a, b, c=.24) for x, z, a, b in ((-1.45, -1.80, .62, .50), (-1.05, -2.0, .98, .78), (.72, -2.05, .98, .80), (1.00, -2.08, .82, .72))]; k.loft(K, "black", wh=.022, fold=0)
    for i, f0, f1, sides, mat in ((0, .08, .92, (7, 0, 1), "gun"), (0, .08, .92, (3, 4, 5), "gun"), (0, .08, .92, (2, 6), "red"), (1, .03, .97, (5, 6, 7), "red"), (2, .05, .95, range(8), "gun")): wrap(k, at(K[i], K[i + 1], f0), at(K[i], K[i + 1], f1), sides, .048, mat, inset=.010, wh=.016)
    T.slats(k, B.Frame((-1.45, 0, -1.80), -Y, Z, -X), -.34, .34, -.24, .24, 4, h=.05, low=False, frame="steel", w=.06)
    collar(k, GUN.x, GUN.z, back=.35)
    for s in (1, -1):
        g = same if s > 0 else m
        # the seat of a gun pod on the chin's side, closed without one
        F = B.Frame(V((-.10, s * .98, -2.0)), X, Z, g(Y)); k.rect(F, -.55, .55, -.42, .42, .055, "gun", h0=-.02, cut=.10, wh=.014); k.rect(F, -.38, .38, -.27, .27, .085, "steel", h0=.0, cut=.08, low=False, wh=.010); k.bolts(F, [(a, b) for a in (-.46, .46) for b in (-.33, .33)], r=.035, h=.085)
        p = [(-.42, 1.02, 1.02), (-.52, 1.72, 2.05), (-1.95, 1.75, 1.95), (-1.98, .84, .72)]; ribbed(k, [g(V(q)) for q in p], .120, .158, 26); tube_end(k, g(V(p[0])), g(V(p[1]) - V(p[0])), r=.18); tube_end(k, g(V(p[3])), g(V(p[2]) - V(p[3])), r=.18)


def ab(k):
    k.group("ab", mirror=True); s_ = "stripe"
    R = boom(k, ((-2.28, .84, .66), (-2.40, .98, .80), (-2.95, .98, .82), (-3.62, .92, .76), (-3.76, .78, .62)), AB, ((1, .04, .94, (0,), s_), (1, .04, .94, (4,), s_), (1, .04, .94, (1, 2, 3), "red"), (1, .04, .94, (5, 6, 7), "gun"), (2, .04, .96, (0, 1), "red"), (2, .04, .96, (3, 4), "red"), (2, .04, .96, (2,), "gun"), (2, .04, .96, (5, 6, 7), "gun")))
    F, w0, w1, h = face(R[1], R[2], 2); k.plate(F, [(-.40, -.20), (.40, -.20), (.40, .20), (-.40, .20)], .090, "steel", h0=.0, taper=.02, low=False, wh=.014); k.bolts(F, [(a, b) for a in (-.31, .31) for b in (-.12, .12)], r=.034, h=.112)
    F, *_ = face(R[2], R[3], 2); k.rect(F, -.42, .42, -.22, .22, .078, "steel", h0=.0, cut=.06, low=False, wh=.010); k.rect(F, -.34, .34, -.15, .15, .095, "red", h0=.0, cut=.05, low=False, wh=.010); k.bolts(F, [(a, b) for a in (-.38, .38) for b in (-.18, .18)], r=.022, h=.095)
    for i in (1, 3): F, w0, w1, h = face(R[2], R[3], i); louvre(k, F, -.16, .16, -h + .16, h - .16, 4, .048, h=.043, w=.04)


def tail(k):
    k.group("tail", mirror=True); O = TL
    R = boom(k, ((-3.66, .76, .60), (-3.80, .92, .76), (-4.55, .86, .71), (-6.15, .58, .49), (-6.35, .44, .37)), O, ((1, .04, .92, (0, 1), "stripe"), (1, .04, .92, (3, 4), "stripe"), (1, .04, .92, (2,), "red"), (1, .04, .92, (5, 6, 7), "gun"), (2, .03, .97, (0, 1, 2, 3, 4), "red"), (2, .03, .97, (5, 6, 7), "gun"), (3, .10, .90, range(8), "gun")))
    # the cage: a steel frame on four bars, open all round, a glowing core inside
    q = lambda x, a, b: octa(x - O.x, zc(x) - O.z, a, b, c=.26); k.loft([q(-7.36, .30, .26), q(-7.40, .33, .29), q(-7.56, .31, .27), q(-7.58, .22, .18), q(-7.36, .21, .17)], "steel", cap0=False, cap1=False, wh=.010)
    a, b = q(-6.28, .38, .32), q(-7.44, .29, .25); u = lambda r: [(r[1] + r[2]) / 2, (r[3] + r[4]) / 2, (r[5] + r[6]) / 2, (r[7] + r[0]) / 2]
    for p, e in zip(u(a), u(b)):
        t = V((0, p.y, p.z - (zc(-6.28) - O.z))).normalized(); w = t.cross(X); f = lambda c, h: [c + w * h * i + t * h * .6 * j for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; k.loft([f(p, .10), f(e, .07)], "steel", cap0=False, cap1=False, wh=.010)
    k.loft([q(-6.30, .20, .18), q(-6.50, .22, .20), q(-7.10, .13, .12), q(-7.30, .03, .03)], "lamp", cap0=False, wh=.006)


def head(k):
    k.group("head", mirror=True); neck(k); kopf(k, (1.18, 0, .86), (2.72, 0, .14), (3.40, 0, -1.59), (1.16, 1.68, -.06), (.62, 1.32, -.34), (.52, .86, -1.02), (2.97, .60, -1.91), (3.10, 1.02, -1.36), mark=True)
    for s in (1, -1): spike(k, (2.55, s * .80, -1.50), (5.75, s * 1.02, -2.75), r=.15, foot=.34)


def build(k): body(k); head(k); ab(k); tail(k)


go("administrator-3-boss-variant-hand", "rumpfa", build)
