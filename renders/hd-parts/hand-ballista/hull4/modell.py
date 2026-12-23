"""Ballista 4: the crouching beast: shoulders, head with muzzle, the walls over the tracks, the keel between them; and a track's skirt. Hip space. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-ballista")
from bk import *
MID = V((1, 0, 4)); PT = dict(TR=(-2.04, 3, 6), TF=(5.01, 3, 6), CR=(.02, 1, 8), CF=(2.02, 1, 8), HU=(6.31, .78, 4.6), HD=(6.11, .90, 2.17), W1=(3.03, 3.1, 2.17), W2=(2.04, 3.1, .13), W3=(-3.68, 3.1, .13), W4=(-3.03, 3.1, 2.70), W5=(-2.39, 3.1, 5.28), BR=(-2.02, 3.57, 1.82), BF=(1.64, 3.57, 1.82), K1=(3.03, .9, 2.17))


def inset(P, d):
    """a convex outline (counter-clockwise or not) drawn in by d"""
    n = len(P); c = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n); L = []
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]; l = math.hypot(x1 - x0, y1 - y0); a, b = -(y1 - y0) / l, (x1 - x0) / l; q = a * x0 + b * y0
        if a * c[0] + b * c[1] < q: a, b, q = -a, -b, -q
        L.append((a, b, q + d))
    o = []
    for i in range(n): (a, b, q), (e, f, r) = L[i - 1], L[i]; D = a * f - b * e; o.append(((q * f - b * r) / D, (a * r - q * e) / D))
    return o


def schild(k, cols, rows, bulge=.52, h=.15, gap=.06, **kw):
    """the plate over the nose: from the crown's front edge over the widest line down to the yellow brow. Rows across, each from edge to edge; along the middle it stands out by bulge more than at its rim (h over the body)"""
    A, C, E = (V((PT[n][0], 0, PT[n][2])) for n in ("CF", "TF", "HU")); a, b, c = PT["CF"][1], PT["TF"][1], PT["HU"][1]; l, m = (C - A).length, (E - C).length; u, w = (C - A) / l, (E - C) / m; r = 1.25; t0, t1 = .07, l + m - .02
    def mid(t):      # the body's line seen from the side, its fold drawn round over r to either side
        d = t - l
        if abs(d) >= r: return C + (u if d < 0 else w) * d, (u if d < 0 else w)
        q = (d + r) / (2 * r); return (C - u * r).lerp(C, q).lerp(C.lerp(C + w * r, q), q), u.lerp(w, q).normalized()
    def half(t):      # half its width: straight edges like the original's, the corner a little blunt
        y = min(a + (b - a) * t / l, c + (b - c) * (l + m - t) / m); return min(y - gap * 1.25, b - .20)
    ts = sorted({*(t0 + (t1 - t0) * i / rows for i in range(rows + 1) if all(abs(t0 + (t1 - t0) * i / rows - x) > .5 * (t1 - t0) / rows for x in (l - .22, l + .10))), l - .22, l + .10}); R = len(ts); n = cols + 1; top, low = [], []
    for t in ts:
        o, d = mid(t); N = V((-d.z, 0, d.x)); N = N if N.z > 0 else -N; g = max(0., math.sin(math.pi * (t - t0) / (t1 - t0))) ** .85
        for j in range(n):
            y = 2 * j / cols - 1; top.append(o + N * (h + bulge * g * (1 - abs(y) ** 2.3)) + V((0, y * half(t), 0)))
        P = C + (u if t < l else w) * (t - l); low += [P + V((0, (2 * j / cols - 1) * half(t), 0)) - N * .02 for j in range(n)]
    K = len(top); q = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(R - 1) for j in range(cols)]; rim = [*range(n), *(i * n + cols for i in range(1, R)), *(((R - 1) * n + j) for j in range(cols - 1, -1, -1)), *(i * n for i in range(R - 2, 0, -1))]; edge = {frozenset(e) for e in zip(rim, rim[1:] + rim[:1])}
    k.solid(top + low, q + [tuple(reversed([i + K for i in f])) for f in q] + [(e, f, f + K, e + K) for e, f in zip(rim, rim[1:] + rim[:1])], "red", hide=range(len(q), 2 * len(q)), soft=lambda i, j: (i < K) == (j < K) and frozenset((i, j)) not in edge, fold=0, **kw)


def build(k):
    k.stripe = ((1, 1, 1), .46); k.group("hull", mirror=True); both = lambda *n: [V((PT[i][0], s * PT[i][1], PT[i][2])) for i in n for s in (1, -1)]
    k.hull(both("TR", "TF", "CR", "CF", "W5", "W1"), "black", wh=.05, fold=0); k.hull(both("TF", "CF", "HU", "HD", "K1"), "black", wh=.05, fold=0); k.hull([(x, s * .9, z) for s in (1, -1) for x, z in ((-3.69, .13), (2.04, .13), (3.03, 2.17), (-2.40, 5.27))], "black", wh=.05, fold=0)
    for s in (1, -1):
        p = {n: V((x, s * y, z)) for n, (x, y, z) in PT.items()}; q = lambda x, y, z: V((x, s * y, z)); k.hull([p[n] for n in ("TR", "TF", "W1", "W2", "W3", "W4", "W5", "BR", "BF")], "black", wh=.05, fold=0); k.mid = MID
        U = Face(p["BR"], p["BF"], p["TF"], p["TR"], MID); S = Face(p["TR"], p["TF"], p["CF"], p["CR"], MID); Fr = Face(p["BF"], p["W2"], p["W1"], p["TF"], MID); Lo = Face(p["W3"], p["W2"], p["BF"], p["BR"], MID); top = lambda u, y: q(.02 + 2 * u, y, 8)
        # the shoulders: dark plates over slope and back and on the rear flank, one large red one on the front flank; the flank's front edge stays dark
        c = .47; k.skin([U.poly((0, .47), (c, .47), (c, 1), (0, 1)), S.poly((0, 0), (c, 0), (c, 1), (0, 1)), [top(0, 1), top(c, 1), top(c, .34), top(0, .34)]], .085, "gun", inset=.035, wh=.035)
        k.skin([U.poly((c, .40), (1, .40), (1, 1), (c, 1))], .085, "red", inset=.035, wh=.035); k.skin([S.poly((c, 0), (1, 0), (1, 1), (c, 1)), [top(c, 1), top(1, 1), top(1, .34), top(c, .34)]], .085, "red", inset=.035, wh=.035)
        k.skin([Fr.poly((.06, .42), (.92, .42), (.92, .90), (.06, .90))], .06, "gun", inset=.02, wh=.025); [k.bolts(Fr.F(u, v, .06), [(0, 0)], r=.05, h=.05) for u, v in ((.22, .50), (.76, .50), (.5, .80))]
        # below them: yellow louvres behind, the yellow sweep in front, folded round the edge
        f = U.F(.235, .235); T.slats(k, f, -.80, .80, -.72, .66, 3, h=.17, mat="lamp", frame="black", w=.10)
        k.skin([U.poly((c, .03), (1, .03), (1, .37), (c + .10, .37)), Fr.poly((0, .03), (.86, .03), (.86, .37), (0, .37))], .080, "yellow", inset=.035, wh=.03)
        k.panel([p[n] for n in ("W4", "W5", "BR", "W3")], "gun", inset=.10, h=.07, bolts=.045, bolt_in=.14, out=(-.36, s * .93, 0), wh=.03)
        # the ring the launcher turns on
        g = B.Frame(q(0, 1.93, 7.07), (1, 0, 0), V((0, -s, 1)).normalized(), (0, s, 1)); hoop(k, g, 0, 0, .58, .76, .15, "steel", n=20, wh=.03); disc(k, g, 0, 0, .60, .11, "gun", n=20, wh=.01)
        k.bolts(U.F(.5, .5, .085), [(-2.15, 1.80), (-.42, 1.80), (.62, 1.80), (.25, -.98)], r=.055, h=.05)
        # the wall below: red ends and lintel, a striped sill, three bays with yellow posts, machinery in them
        F = Lo.F(.5, .5); ab = lambda v: ((v - F.o).dot(F.u), (v - F.o).dot(F.v)); H = 1.78; e = lambda b, sd: ab(Lo(0 if sd < 0 else 1, .5 + b / H))[0]      # the wall's ends at height b
        lo, hi, w = -.52, .56, 1.72
        k.rect(F, -w - .02, w + .02, lo - .04, hi + .04, .02, "hole", h0=-.03, wh=.004)
        for sd in (1, -1): k.plate(F, [(sd * w, lo - .02), (e(lo, sd) - sd * .05, lo - .02), (e(.82, sd) - sd * .05, .82), (sd * w, .82)], .10, "red", wh=.03)
        k.rect(F, -w + .03, w - .03, hi, .82, .10, "red", wh=.03)
        k.plate(F, [(e(-.85, -1) + .05, -.85), (e(-.85, 1) - .05, -.85), (e(lo, 1) - .05, lo - .05), (e(lo, -1) + .05, lo - .05)], .12, "stripe", wh=.03)
        for x in (-.60, .60): k.rect(F, x - .10, x + .10, lo - .02, hi + .02, .13, "yellow", wh=.025)
        for x in (-1.20, 1.20): T.slats(k, F, x - .46, x + .46, lo + .03, hi - .03, 4, h=.09, mat="steel")
        hoop(k, F, 0, .02, .27, .44, .10, "steel", n=20, wh=.02); disc(k, F, 0, .02, .17, .12, "red", n=16, wh=.02); k.bolts(F, [(.355 * math.cos(i * math.pi / 4), .02 + .355 * math.sin(i * math.pi / 4)) for i in range(8)], r=.035, h=.125)
        k.bolts(F, [(sd * x, z) for sd in (1, -1) for x, z in ((1.86, .70), (1.86, -.40), (1.05, .69), (.35, .69))], r=.048, h=.135)
        # muzzle: red cheeks folded round its edges, the yellow brow over them; louvres under the jaw and over the track
        w4 = lambda z: .78 + .12 * (4.6 - z) / 2.43; x4 = lambda z: 6.31 - .20 * (4.6 - z) / 2.43; m = lambda y, z: q(x4(z), y, z); J = Face(p["HD"], p["TF"], p["TF"], p["HU"], MID); jv = lambda z: (z - 2.17) / 2.43
        a, b = 2.23, 3.98; k.skin([[m(.40, a), m(w4(a), a), m(w4(b), b), m(.40, b)], J.poly((0, jv(a)), (.80, jv(a)), (.80, jv(b)), (0, jv(b)))], .080, "red", inset=.03, wh=.03)
        G = B.Frame(m(0, 2.17), (0, 1, 0), (.0823, 0, 1), (1, 0, 0)); T.lamp(k, G, *sorted((s * .53, s * .73)), .30, .42, h=.13, w=.035)
        Q = Face(p["K1"], p["HD"], p["TF"], p["TF"], MID); T.slats(k, Q.F(.5, .235), -.86, .86, -.62, .60, 5, h=.15, mat="steel", frame="gun", w=.09); k.panel(Q.poly((.02, .43), (.98, .43), (.98, .93), (.02, .93)), "red", inset=.05, h=.07, wh=.03)
        O = Face(p["K1"], p["W1"], p["TF"], p["TF"], MID); f = O.F(.42, .24); T.slats(k, B.Frame(f.o, V((0, 1, 0)), V((.46, 0, .89)), f.n), -.55, .55, -.62, .62, 5, h=.15, mat="steel", frame="gun", w=.08)
        # behind: red shoulders beside the grille, lamps below
        k.panel([q(-2.04, .62, 6), p["TR"], p["CR"], q(.02, .62, 8)], "red", inset=.045, h=.085, bolts=.05, bolt_in=.16, wh=.035)
        E = B.Frame(q(-2.21, 0, 5.64), (0, 1, 0), (.437, 0, .9), (-1, 0, .4)); k.rect(E, *sorted((s * .95, s * 2.95)), -.28, .30, .07, "gun", cut=.06, wh=.02); T.lamp(k, E, *sorted((s * 2.15, s * 2.65)), -.09, .10, h=.13, w=.05)
        N = B.Frame((-3.045, 0, 2.70), (0, 1, 0), (.2435, 0, .97), (-1, 0, .25)); k.rect(N, *sorted((s * .52, s * .86)), -2.5, 2.45, .07, "red", wh=.025); k.bolts(N, [(s * .69, z) for z in (-2.3, -.8, .7, 2.25)], r=.045, h=.09)
        M_ = V((-1.0, 0, 7.0))
    # the yellow brow over the muzzle, from cheek to cheek
    a, b = 4.05, 4.52; j = {s: Face(*[V((PT[n][0], s * PT[n][1], PT[n][2])) for n in ("HD", "TF", "TF", "HU")], MID) for s in (1, -1)}; k.mid = MID
    k.skin([j[-1].poly((0, jv(a)), (.62, jv(a)), (.62, jv(b)), (0, jv(b))), [V((x4(a), -w4(a), a)), V((x4(a), w4(a), a)), V((x4(b), w4(b), b)), V((x4(b), -w4(b), b))], j[1].poly((0, jv(a)), (.62, jv(a)), (.62, jv(b)), (0, jv(b)))], .13, "yellow", inset=.02, wh=.03)
    # the head: one great plate in the main colour, bulging both ways like the original's (user 2026-12-23: "eine große curved gelbe platte vorne"); its upper middle stays calm for the emblem
    schild(k, 28, 48, low=False, wh=.04)      # here for its shade on the body only; the plate itself is a group of its own (below), unmirrored: mirrored stains look like a face on it
    # the crown; the grille behind; the keel with its vent and chevrons
    k.rect(B.Frame((1.02, 0, 8), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.29, .29, -.96, .96, .05, "gun", wh=.02)
    g = B.Frame((-1.01, 0, 7.0), (0, 1, 0), V((2.06, 0, 2)).normalized(), (-1, 0, 1)); T.slats(k, g, -.44, .44, -1.15, 1.10, 8, h=.13, mat="steel", frame="gun", w=.10)
    T.slats(k, N, -.40, .40, -2.35, -.55, 6, h=.12, mat="steel", frame="gun", w=.07); chevron(k, N, 0, 1.35, .40, .20, .07, up=1, n=3, gap=.14)
    k.group("nose"); schild(k, 12, 14, high=False); schild(k, 28, 48, low=False, wh=.04)
    # a track's skirt, both faces alike and drawn in, so that the belt shows all round it
    k.group("skirt", mirror=True); G0 = [(-1.53, 2.12), (4.68, -1.63), (4.16, -2.29), (-2.16, -2.29), (-2.58, -1.02)]; r = lambda d, y: [V((x, y, z)) for x, z in inset(G0, d)]
    for s in (1, -1):
        k.loft([r(.24, s * .60), r(.24, s * .98), r(.31, s * 1.06)], "black", cap0=False, wh=.025); F = B.Frame((0, s * 1.06, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); y = lambda x: 2.12 - .6039 * (x + 1.53)      # the slope's height
        k.plate(F, [(x, z) for x, z in ((2.55, -1.90), (3.88, -1.90), (3.98, -1.78), (3.86, y(3.86) - .50), (2.55, y(2.55) - .50))], .07, "red", taper=.02, wh=.025); k.plate(F, [(1.20, -1.90), (2.43, -1.90), (2.43, y(2.43) - .50), (1.20, y(1.20) - .50)], .07, "yellow", taper=.02, wh=.025)
        for i in range(3): k.rect(F, 2.85 + i * .21, 2.96 + i * .21, -1.78, -1.45 - i * .02, .10, "steel", wh=.012, low=False)
        k.bolts(F, [(2.66, -1.80), (2.66, y(2.66) - .64), (3.72, -1.81), (1.33, -1.78), (2.31, -1.78), (2.31, -.90)], r=.04, h=.10)


run("aggressor-4-ballista-front-hand", "hull4", build, ext=.10, dist=.22, ao=.42, edge=.045)
