"""Commander 4 by hand: the red wedge of a hip, the chest whose two halves wear two colours (as the original), the tall head with its yellow comb. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander")
from kitc import *
m = lambda p, s: V((p[0], s * p[1], p[2])); bk = lambda p: V((-p[0], p[1], p[2]))


def hip(k):
    k.group("hip", mirror=True); q = lambda x, y, z, c=.0: [V(p) for p in ((x, -y + c, z), (x, y - c, z), (x - c, y, z), (-x + c, y, z), (-x, y - c, z), (-x, -y + c, z), (-x + c, -y, z), (x - c, -y, z))]
    lo, mi, hi = q(.13, .16, -.86, .05), q(.55, .80, -.12, .10), q(.55, .80, -.01, .10); k.loft([lo, mi, hi], "black", wh=.022); k.mid = V((0, 0, -.2))
    wrap(k, mi, hi, range(8), .035, "gun", inset=0, wh=.012)
    a, b = at(lo, mi, .30), at(lo, mi, .95)
    for s in ((7, 0, 1), (3, 4, 5)): wrap(k, a, b, s, .055, "red", inset=.018, wh=.020)
    for s in (2, 6): wrap(k, a, b, (s,), .050, "red", inset=.018, wh=.020)
    for s in (0, 4):      # the original's dark octagon on the wedge, its red heart
        F, w0, w1, h = face(a, b, s); o = lambda r, f=1.: [(r * math.cos(math.pi / 8 + i * math.pi / 4) * 1.25, .06 + r * f * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
        k.plate(F, o(.200), .080, "gun", h0=.02, wh=.012); k.plate(F, o(.125), .100, "red", h0=.02, low=False, wh=.010); k.bolts(F, [(t * (w1 - .09), h - .08) for t in (1, -1)], r=.020, h=.070)
    wrap(k, at(lo, mi, .03), at(lo, mi, .24), range(8), .035, "gun", inset=0, wh=.012); k.tube((0, 0, -.03), (0, 0, .015), .53, "steel", n=20, cap0=False, wh=.010); Up = B.Frame((0, 0, -.01), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in (1, -1): k.plate(Up, [(x, s * y) for x, y in ((-.47, .50), (.47, .50), (.49, .69), (.42, .765), (-.42, .765), (-.49, .69))], .035, "red", wh=.014); k.bolts(Up, [(t * .36, s * .70) for t in (1, -1)], r=.020, h=.05)


def body(k):
    k.group("body"); FT, FB, BT, BB = V((.71, .54, 1.21)), V((.65, .54, .06)), V((-.77, .54, 1.21)), V((-.65, .54, .06)); a, b = V((.28, 1.02, .95)), V((-.40, 1.02, .95)); d, c = ons(FT, FB, a, 1.02, .36), ons(BT, BB, b, 1.02, .36)
    h = [FT, FB, BT, BB, a, b, c, d]; H = [(0, 1, 7, 4), (2, 3, 6, 5), (0, 4, 5, 2), (1, 3, 6, 7), (4, 5, 6, 7)]
    k.solid(h + [m(p, -1) for p in h], H + [tuple(i + 8 for i in reversed(f)) for f in H] + [(0, 1, 9, 8), (2, 3, 11, 10), (0, 2, 10, 8), (1, 3, 11, 9)], "black", wl=.02, wh=.028); mid = V((0, 0, .65)); k.mid = mid
    for E, U, S0, S1 in ((FT, FB, a, d), (BT, BB, b, c)):
        o = (1 if E.x > 0 else -1, 0, 0); F = plane(E, U, m(E, -1), o); J = lambda z: U.lerp(E, (z - U.z) / (E.z - U.z))
        for s in (1, -1):
            one, two = ("yellow", "red") if s > 0 else ("red", "yellow"); f = lambda l: [F(s * y, z) for y, z in l]; P = lambda l: [(s * y, z) for y, z in l]
            # one great plate per half: from the nose over the cheek, folded round the corner to the shoulder; below it runs out beside the dark mouth
            k.skin([f([(.065, .94), (.065, .60), (.19, .53), (.32, .36), (.41, .10)]) + [m(J(.10), s), m(J(.94), s)], [m(J(.10), s), m(S1, s), m(S0, s), m(J(.94), s)]], .050, one, inset=.012, wh=.018)
            grate(k, F, s * .302, .755, .226, .60)
            C = plane(E, U, S0, o); g = lambda l: [(s * y, z) for y, z in l]; C = C if s > 0 else plane(m(E, -1), m(U, -1), m(S0, -1), o)
            # one flame, folded over the corner like the plate: its root under the eye, its tip high on the shoulder
            u, v = (.54, .565), (.54, .295); fl = M.curve([u, (.42, .50), (.19, .605), (.32, .385), v, (.54, .43)], 8)[:17]; ck = M.curve([v, (.94, .24), (.985, .70), (.92, .62), (.88, .60), (.90, .70), (.80, .90), (.70, .62), u, (.54, .43)], 8)[:33]
            k.skin([[F(s * y, z) for y, z in fl], [C(s * y, z) for y, z in ck]], .064, two, inset=0, low=False, wh=.004, fold=0, out=(o[0], s * .8, 0))
            k.bolts(C, g([(.60, .16), (.62, .87)]), r=.020, h=.070); k.bolts(F, g([(.47, .15), (.12, .88), (.48, .89)]), r=.020, h=.070)
            # the collar: a steel ladder on either side of the red middle
            deep(k, F, *sorted((s * .16, s * .43)), 1.030, 1.150, 3, h=.070, w=.028, upright=True, bars=True, field="lamp"); k.rect(F, *sorted((s * .470, s * .525)), .985, 1.19, .060, one, wh=.012)
            # the mouth's dark jaw
            k.plate(F, P([(.12, .47), (.17, .47), (.28, .32), (.35, .10), (.12, .10)]), .030, "gun", wh=.010)
        k.mid = mid; k.rect(F, -.095, .095, .985, 1.19, .065, "red", wh=.014)
        # the spine in the mouth: steel ribs above, red ones below
        k.plate(F, [(-.105, .50), (.105, .50), (.105, .09), (-.105, .09)], .045, "black", wh=.012)
        for i in range(5): w = .070 + .010 * min(i, 3); k.rect(F, -w, w, .438 - i * .080, .494 - i * .080, .105, "steel" if i < 2 else "red", h0=0, taper=.012, wh=.010)
        k.rect(F, -.030, .030, .62, .90, .045, "gun", wh=.010); T.lamp(k, F, -.018, .018, .70, .82, h=.070, frame=None)
    for s in (1, -1):
        one = "yellow" if s > 0 else "red"; k.mid = mid
        k.skin([[m(p, s) for p in (FT, a, b, BT)]], .055, one, inset=.020, wh=.020)
        G = B.Frame((-.05, s * .78, 1.08), (1, 0, 0), V((0, s * .48, -.26)).normalized(), (0, s, 2)); k.rect(G, -.30, .30, .06, .17, .075, "gun", cut=.03, h0=.02, wh=.010); [k.rect(G, -.25 + i * .105, -.19 + i * .105, .085, .145, .100, "steel", low=False, wh=.008) for i in range(5)]; k.bolts(G, [(-.45, .20), (.36, .20), (.55, -.17)], r=.020, h=.075)
        k.panel([m(p, s) for p in (FB, BB, c, d)], "gun", inset=.03, h=.03, wh=.014)
        # the socket every weapon is held by
        k.tube((-.05, s * 1.00, .66), (-.05, s * 1.10, .66), .27, "gun", n=16, cap0=False, wh=.014); k.tube((-.05, s * 1.06, .66), (-.05, s * 1.34, .66), .19, "steel", n=14, cap0=False, wh=.014)
        # the antenna, a blade in the half's colour, and its shoe
        k.hull([m(p, s) for p in ((-.22, .60, 1.10), (.12, .60, 1.10), (.12, .84, 1.00), (-.22, .84, 1.00), (-.15, .70, 1.25), (.05, .70, 1.25), (.05, .79, 1.25), (-.15, .79, 1.25))], "gun", wh=.016)
        thorn(k, [m(p, s) for p in ((-.05, .72, 1.12), (.03, .87, 1.80), (-.76, 1.09, 3.24), (-.23, .82, 1.72))], (.075, .070, .010, .070), one)
    k.mid = mid
    # the column on the hip
    A, C_ = ring(.44, -.29), ring(.44, .10); k.loft([A, C_], "black", cap1=False, wh=.018); wrap(k, ring(.44, -.29), ring(.44, -.23), range(8), .045, "steel", inset=0, wh=.010); D0, D1 = ring(.44, -.20), ring(.44, .02)
    for i in range(8):
        F, w0, w1, h = face(D0, D1, i)
        if i % 2: k.rect(F, -.09, .09, -h, h, .035, "red" if i in (1, 3, 5, 7) else "gun", wh=.010)
        else: deep(k, F, -.11, .11, -h + .03, h - .03, 4, h=.045, w=.025, low=False)


def head(k):
    k.group("head", mirror=True); A, B_, C, P, T_ = V((.62, .22, -.05)), V((.36, .50, -.05)), V((.56, .30, 1.08)), V((0, .84, .88)), V((0, .27, 1.45)); mid = V((0, 0, .6)); X = V((0, 0, 1.52))
    half = [w(m(p, s)) for p in (A, B_, C) for s in (1, -1) for w in (lambda v: V(v), bk)] + [m(P, 1), m(P, -1), m(T_, 1), m(T_, -1), X, V((.57, 0, 1.12)), V((-.57, 0, 1.12))]; k.hull(half, "black", mid=mid, wl=.012, wh=.022)
    f1, f2 = .40, .40; D, E = C.lerp(P, f1), T_.lerp(P, f2); O = V((.57, 0, 1.12)); O_ = bk(O)
    # the comb: one yellow band from the brow over the crown to the neck
    band_ = []
    for w in (lambda v: V(v), bk): band_ += [[w(A), w(C), w(O), w(m(C, -1)), w(m(A, -1))], [w(O), w(C), T_, X], [w(O), w(m(C, -1)), m(T_, -1), X]]
    k.skin(band_, .060, "yellow", inset=.010, wh=.020, fold=0)
    for s in (1, -1):
        # beside it one large red plate a side, folded over the crown from front to back; the flank dark
        red = []; dark = []
        for w in (lambda v: V(v), bk): red += [[w(m(A, s)), w(m(B_, s)), w(m(C, s))], [w(m(B_, s)), w(m(D, s)), w(m(C, s))], [w(m(C, s)), w(m(D, s)), m(E, s), m(T_, s)]]; dark += [[w(m(B_, s)), w(m(D, s)), m(P, s)], [w(m(D, s)), m(E, s), m(P, s)]]
        k.skin(red, .050, "red", inset=.018, wh=.018, fold=0); k.skin(dark + [[m(B_, s), m(bk(B_), s), m(P, s)]], .035, "black", inset=.022, wh=.018, fold=0)
        # the original's steel teeth, standing out of the flank
        N = B.Frame(m((0, .50, -.05), s), (1, 0, 0), m((0, .34, .93), s).normalized(), (0, s, 0))
        k.plate(N, [(-.21, .26), (.21, .26), (.10, .80), (-.10, .80)], .055, "gun", h0=.0, wh=.012)
        for i in range(3): w = .185 - i * .036; z = .32 + i * .160; k.plate(N, [(-w, z), (w, z), (w - .026, z + .120), (-w + .026, z + .120)], .190 - i * .015, "steel", h0=.02, taper=.034, wh=.012)
        k.bolts(N, [(t * .24, .10) for t in (1, -1)], r=.022, h=.060)
        for w in (1, -1):
            c = (A + B_ + C) / 3; F = B.Frame((w * c.x, s * c.y, .0), V((w * (B_ - A).x, s * (B_ - A).y, 0)).normalized(), (0, 0, 1), (w, s, 0)); k.bolts(F, [(0, .07)], r=.022, h=.075)
    for w in (1, -1):
        F = plane((w * A.x, A.y, A.z), (w * A.x, -A.y, A.z), (w * C.x, C.y, C.z), (w, 0, 0)); k.bolts(F, [(s * y, z) for s in (1, -1) for y, z in ((.16, .04), (.22, 1.00))], r=.022, h=.080)
        if w < 0: k.rect(F, -.095, .095, .12, .62, .075, "gun", cut=.03, h0=.02, wh=.012); [k.rect(F, -.070, .070, .16 + i * .09, .205 + i * .09, .105, "steel", low=False, wh=.008) for i in range(5)]
    k.mid = mid; k.loft([ring(.40, -.09), ring(.40, -.03)], "gun", cap1=False, wh=.012)


def build(k): k.stripe = ((1, 1, 1), .20); hip(k); body(k); head(k)


main("administrator-4-commander-hand", FAMILY + "rumpf4", build, edge=.030, ao=.30, ext=.05, dist=.11)
