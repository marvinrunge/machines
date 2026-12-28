"""Boss 2, the bee: the big curled body (hood with grille above, striped abdomen drawn to a stinger), the block between the big engines with its blades, the head. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-boss")
from gemein import *
P2 = ((1, -.20), (1, .20), (.70, .90), (.30, 1.04), (0, .56), (0, -.56), (.30, -1.04), (.70, -.90)); BACK, SIDE = (7, 0, 1), ((2, 3), (5, 6))


def socket(k, s, x, z, r0, y0, y1):
    """a drum the engine's trunnion turns in"""
    r = lambda q, y: [V((x + r0 * q * math.cos(2 * math.pi * i / 16), s * y, z + r0 * q * math.sin(2 * math.pi * i / 16))) for i in range(16)]; d = y1 - y0
    k.loft([r(1.10, y0), r(1.0, y0 + d * .7), r(1.0, y1 - .08), r(.93, y1), r(.75, y1), r(.73, y1 - .10)], "gun", cap0=False, cap1=False, wh=.022); k.loft([r(.76, y1 - .12), r(.76, y1 - .07)], "hole", cap0=False, hide=range(16), wh=.004); k.loft([r(.99, y1 - .36), r(1.06, y1 - .34), r(1.06, y1 - .22), r(.99, y1 - .20)], "steel", cap0=False, cap1=False, low=False, wh=.014)


def stud(k, p, c, h=.085, r=.036): n = (p - c).normalized(); k.tube(p, p + n * h, r, "steel", n=6, r2=r * .88, low=False, wh=.006)


def body(k):
    k.group("body", mirror=True); w = 2.52
    R = [ring8(*q, P2) for q in (((2.66, 4.74), (.02, .02), w), ((.50, 5.55), (-.30, -.16), w * 1.03), ((-1.60, 6.62), (-.62, -.42), w * 1.02), ((-3.42, 4.98), (-1.00, -.80), w * 1.05), ((-4.72, 2.66), (-1.36, -1.12), w * 1.05), ((-5.48, .10), (-1.80, -1.70), w * .98), ((-5.44, -1.90), (-2.40, -2.70), w * .72), ((-4.98, -3.55), (-3.10, -3.75), w * .42), ((-4.03, -5.40), (-3.98, -5.36), .05))]
    k.loft(R, "black", cap1=False, wh=.03); A = (6, 7, 0, 1, 2); L = lambda i, f, up=0.: grow(at(R[i], R[i + 1], f), up)
    # hood, a black neck between two yellow chevrons, the saddle, the red girdle: each scale stands off at its lower end
    for i, f0, f1, u0, u1, mat, h in ((0, .10, .93, .02, .10, "red", .07), (0, .965, 1., .12, .13, "yellow", .08), (1, .06, .30, .0, .04, "gun", .05), (1, .34, .42, .04, .06, "yellow", .07), (1, .47, .97, .02, .12, "red", .07), (2, .02, .80, .0, .10, "red", .07), (2, .84, .97, .10, .13, "yellow", .08), (3, .03, .90, .0, .12, "red", .07)):
        wrap(k, L(i, f0, u0), L(i, f1, u1), A, h, mat, inset=.014, h0=-.12, wh=.026)
    # the abdomen: dark rings and yellow stripes behind, long red flanks, a red stinger with a steel point
    for i, S_ in ((4, ((.03, .24, "gun"), (.29, .46, "yellow"), (.51, .74, "gun"), (.79, .97, "yellow"))), (5, ((.03, .34, "gun"), (.40, .62, "yellow"), (.68, .97, "gun"))), (6, ((.04, .27, "yellow"), (.34, .66, "gun"), (.73, .97, "yellow")))):
        for f0, f1, mat in S_: wrap(k, L(i, f0, .10 * f0), L(i, f1, .10 * f1), BACK, .06 if mat == "gun" else .075, mat, inset=.006, h0=-.10, wh=.022)
        for q in SIDE: wrap(k, L(i, .03), L(i, .97), q, .065, "red", inset=.025, wh=.026)
    wrap(k, L(7, .05), L(7, .62), range(8), .055, "red", inset=.0, wh=.020); wrap(k, L(7, .66), L(7, .99), range(8), .03, "steel", inset=.0, wh=.012)
    # inside of the curl: dark plates with steel ribs
    for i in range(1, 7): wrap(k, L(i, .06), L(i, .94), (4,), .045, "gun", inset=.02, low=False, wh=.02)
    for i in (3, 4, 5): F, a, b, h = face(L(i, .1), L(i, .9), 4); [k.rect(F, -a * .7, a * .7, -h * .7 + j * h * .5, -h * .45 + j * h * .5, .048, "steel", h0=.03, low=False, wh=.014) for j in range(3)]
    for q in (3, 5):
        for i in (0, 1, 2, 3): wrap(k, L(i, .06), L(i, .94), (q,), .045, "gun", inset=.03, low=False, wh=.02)
    # the mouth: a red lip, deep behind it the dark field with upright bars
    c = sum(R[0], V()) / 8; n = (R[0][3] - R[0][6]).cross(R[0][0] - R[0][4]).normalized(); n = n if n.x > 0 else -n; I = lambda f, d: [c + (p - c) * f + n * d for p in R[0]]
    k.loft([I(1.035, -.16), I(1.045, .06), I(1.0, .13), I(.865, .13), I(.845, -.02)], "red", cap0=False, cap1=False, wh=.026); k.loft([I(.87, -.02), I(.87, .012)], "hole", cap0=False, hide=range(8), wh=.004)
    v = (R[0][0] + R[0][1] - R[0][4] - R[0][5]).normalized(); F = B.Frame(c, (0, 1, 0), v, n); q = [((p - c).y * .86, (p - c).dot(v) * .86) for p in R[0]]
    for i in range(9):
        y = -1.84 + i * .46; z = sorted(a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(q, q[1:] + q[:1]) if (a[0] - y) * (b[0] - y) < 0); k.plate(F, [(y - .085, z[0]), (y + .085, z[0]), (y + .085, z[-1]), (y - .085, z[-1])], .105, "steel", h0=-.02, taper=.025, wh=.020)
    for z in (.15, 1.25): k.rect(F, -2.0, 2.0, z - .05, z + .05, .060, "gun", h0=0, low=False, wh=.014)
    # the original's yellow bars on the hood, louvres and bolts in the flanks
    for s, sl in ((1, 1), (-1, 7)):
        F, a, b, h = face(L(1, .47, .02), L(1, .97, .12), sl); F = B.Frame(F.o, F.u, F.v, F.n)
        for i, f in enumerate((.60, .74)): r0, r1 = L(0, f, .06), L(0, f + .075, .067); j = 1 if s > 0 else 0; o = 2 if s > 0 else 7; m = V((0, 0, 0)); wrap_q = [r0[j], r0[j].lerp(r0[o], .58), r1[j].lerp(r1[o], .54), r1[j]]; k.mid = c + V((-2.4, 0, -1.2)); k.skin([wrap_q], .098, "yellow", inset=.0, h0=.04, low=False, wh=.012)
        for i, f0, f1 in ((2, .20, .66), (3, .22, .74)): F, a, b, h = face(L(i, f0, .03), L(i, f1, .09), 2 if s > 0 else 6); louvre(k, F, -a + .30, a - .30, -h + .10, h - .10, 3, .072, h=.044, w=.075)
        for i in (4, 5):
            F, a, b, h = face(L(i, .06), L(i, .94), 2 if s > 0 else 6); louvre(k, F, -a * .45, a * .45, -h * .55, -h * .10, 2, .066, h=.044, w=.06)
        for i, f, up in ((0, .16, .03), (0, .88, .09), (1, .52, .03), (1, .92, .11), (2, .10, .01), (2, .74, .09), (3, .10, .01), (3, .84, .11), (4, .10, 0), (4, .90, 0), (5, .10, 0), (5, .88, 0)):
            q_ = L(i, f, up); cc = sum(q_, V()) / 8; ns = q_[2 if s > 0 else 7]; e = q_[3 if s > 0 else 6]; stud(k, ns.lerp(e, .12) + V((0, s * .01, 0)), V((ns.x, ns.y - s, ns.z)))
        socket(k, s, -1.494, 4.416, .66, 1.95, 2.86)


def ab(k):
    k.group("ab", mirror=True); m = lambda p, s: V((p[0], s * p[1], p[2])); A, B_, C, D, E, F_, G = (V(p) for p in ((2.05, .80, 1.10), (-.20, 1.92, 1.34), (.30, 2.10, -1.20), (1.80, 1.31, -1.10), (.10, 1.50, -2.05), (-1.80, 1.05, -1.40), (-2.0, 1.40, 1.36)))
    k.hull([m(p, s) for p in (A, B_, C, D, E, F_, G) for s in (1, -1)], "black", wh=.03, fold=0); mid = k.mid.copy(); l = lambda p, q, f: p.lerp(q, f)
    cr = lambda f0, f1, h, mat, **kw: k.skin([[m(l(A, B_, f0), 1), m(l(A, B_, f1), 1), m(l(A, B_, f1), -1), m(l(A, B_, f0), -1)]] + [[m(p, s) for p in (l(A, B_, f0), l(A, B_, f1), l(l(A, B_, f1), l(D, C, f1), .42), l(l(A, B_, f0), l(D, C, f0), .42))] for s in (1, -1)], h, mat, inset=.014, wh=.024, **kw)
    cr(.0, .46, .07, "red"); cr(.49, .60, .085, "yellow"); cr(.63, 1., .07, "red")      # saddles over the back, folded down on both flanks
    for s in (1, -1):
        k.mid = mid; Q = lambda f, g: m(l(l(A, B_, f), l(D, C, f), g), s)
        k.skin([[Q(.02, .47), Q(.98, .47), Q(.98, .62), Q(.02, .62)]], .06, "gun", inset=0, wh=.018); k.skin([[Q(.02, .66), Q(.98, .66), Q(.98, .78), Q(.02, .78)]], .07, "yellow", inset=0, wh=.018); k.skin([[Q(.02, .82), Q(.98, .82), Q(.98, .98), Q(.02, .98)]], .06, "gun", inset=0, wh=.018)
        k.panel([m(p, s) for p in (C, D, E)], "gun", inset=.05, h=.05, wh=.018); k.panel([m(p, s) for p in (C, E, F_)], "gun", inset=.05, h=.05, wh=.018)
        socket(k, s, -.960, -.126, .98, 1.0, 2.42)
        wing(k, .42, (1.02, .85), (1.62, .70), (3.72, 4.10), (2.84, 4.98), s, th=.11)
        n = V((.44, s * .10, .90)).normalized(); F = B.Frame((.42, s * 1.34, 1.23), (1, 0, 0), (0, 1, -.12), n); k.plate(F, [(-.36, -.42), (.36, -.42), (.36, .42), (-.36, .42)], .20, "gun", h0=-.10, taper=.08, wh=.03); k.bolts(F, [(x, y) for x in (-.24, .24) for y in (-.28, .28)], r=.036, h=.225)
    k.mid = mid; k.panel([m(A, 1), m(D, 1), m(D, -1), m(A, -1)], "gun", inset=.05, h=.05, out=(1, 0, 0), wh=.02); F = B.Frame((A + m(A, -1) + D + m(D, -1)) / 4, (0, 1, 0), V((A.x - D.x, 0, A.z - D.z)).normalized(), (1, 0, 0)); louvre(k, F, -.52, .52, .34, .86, 4, .052, h=.045, w=.06)
    k.mid = mid; k.panel([m(E, 1), m(F_, 1), m(F_, -1), m(E, -1)], "gun", inset=.06, h=.05, wh=.02)


def head(k):
    k.group("head", mirror=True); skull(k, (.02, 0, 1.91), (1.32, 0, .30), (1.26, 0, -1.10), (-.85, 2.36, .42), (-1.42, 1.72, -.10), (-1.36, 1.10, -.92), (.98, .66, -1.42), (1.20, .98, -.96), mark=True)


def build(k): body(k); ab(k); head(k)


k = B.Kit("administrator-2-boss-hand", W + "hand-boss/rumpf2/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(sys.argv[sys.argv.index("--") + 1]), ext=.075, dist=.16, ao=.42, edge=.040)      # a wider cage than main(): the scales stand off
